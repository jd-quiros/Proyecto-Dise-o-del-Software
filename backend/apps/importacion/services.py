import csv
import hashlib
import io
import json
from decimal import Decimal, InvalidOperation

from django.db import connection, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.auditoria.models import Auditoria
from apps.catalogo.models import CategoriaProducto, Producto
from apps.comun.api import ErrorAPI
from apps.inventario.models import Inventario, MovimientoInventario

from .models import DetalleImportacion, ErrorImportacion, ImportacionProductos

COLUMNAS = {"sku", "nombre", "categoria", "precio", "stock", "umbral_minimo", "activo"}
MAX_BYTES = 2 * 1024 * 1024
MAX_ENTERO = 2_147_483_647


def extraer(archivo):
    if not archivo.name.lower().endswith(".csv") or archivo.size > MAX_BYTES:
        raise ErrorAPI(400, "validacion", "Suba un archivo CSV de hasta 2 MiB.")
    contenido = archivo.read(MAX_BYTES + 1)
    if len(contenido) > MAX_BYTES:
        raise ErrorAPI(400, "validacion", "El archivo CSV supera 2 MiB.")
    try:
        texto = contenido.decode("utf-8-sig")
        if "\x00" in texto:
            raise ValueError("El CSV contiene caracteres nulos.")
        encabezado = texto.splitlines()[0] if texto else ""
        separador = ";" if ";" in encabezado else ","
        lector = csv.DictReader(io.StringIO(texto, newline=""), delimiter=separador, strict=True)
        campos = [campo.strip().lower() for campo in lector.fieldnames or []]
        if len(campos) != len(COLUMNAS) or set(campos) != COLUMNAS:
            raise ValueError("Los encabezados del CSV no coinciden con el contrato.")
        lector.fieldnames = campos
        filas = []
        while True:
            numero = lector.line_num + 1
            fila = next(lector, None)
            if fila is None:
                break
            filas.append((numero, fila))
    except (ValueError, csv.Error) as error:
        raise ErrorAPI(400, "validacion", f"CSV inválido: {error}") from error
    return hashlib.sha256(contenido).hexdigest(), filas


def transformar(fila):
    if None in fila or any(valor is None for valor in fila.values()):
        return {}, {"fila": "La cantidad de campos no coincide con el encabezado."}
    datos = {clave: valor.strip() for clave, valor in fila.items()}
    datos["sku"] = datos["sku"].upper()
    errores = {}
    for campo in ("sku", "nombre", "categoria"):
        if not 1 <= len(datos[campo]) <= 255:
            errores[campo] = "Debe contener entre 1 y 255 caracteres."
    try:
        precio = Decimal(datos["precio"].replace(",", "."))
        if not precio.is_finite() or not 0 <= precio < Decimal("10000000000"):
            raise ValueError
        redondeado = precio.quantize(Decimal("0.01"))
        if redondeado != precio:
            raise ValueError
        datos["precio"] = str(redondeado)
    except (InvalidOperation, ValueError):
        errores["precio"] = "Use un precio no negativo con hasta dos decimales."
    for campo in ("stock", "umbral_minimo"):
        try:
            cantidad = int(datos[campo])
            if not 0 <= cantidad <= MAX_ENTERO:
                raise ValueError
            datos[campo] = cantidad
        except ValueError:
            errores[campo] = "Use un entero no negativo dentro del rango admitido."
    activo = datos["activo"].casefold()
    if activo in {"si", "sí", "true", "1"}:
        datos["activo"] = True
    elif activo in {"no", "false", "0"}:
        datos["activo"] = False
    else:
        errores["activo"] = "Use sí/no, true/false o 1/0."
    return datos, errores


def resumen(importacion):
    errores = []
    errores_guardados = ErrorImportacion.objects.filter(detalle__importacion=importacion).order_by(
        "detalle__numero_fila", "pk",
    ).values_list("detalle__numero_fila", "campo", "mensaje")
    for numero, campo, mensaje in errores_guardados:
        errores.append({"fila": numero, "campo": campo, "mensaje": mensaje})
    filas = importacion.detalle_importacion_importacion.all()
    return {
        "id": importacion.pk, "estado": importacion.estado, "filas_totales": importacion.total_registros,
        "validas": importacion.registros_validos, "rechazadas": importacion.registros_con_error,
        "crear": filas.filter(estado="crear").count(),
        "actualizar": filas.filter(estado="actualizar").count(), "errores": errores,
    }


def vista_previa(archivo, usuario):
    huella, filas = extraer(archivo)
    return guardar_vista_previa(archivo.name, huella, filas, usuario)


@transaction.atomic
def guardar_vista_previa(nombre, huella, filas, usuario):
    ahora = timezone.now()
    importacion, nueva = ImportacionProductos.objects.get_or_create(
        hash_archivo=huella,
        defaults={
            "usuario": usuario, "nombre_archivo": nombre, "archivo_referencia": "",
            "total_registros": len(filas), "registros_validos": 0, "registros_con_error": 0,
            "registros_duplicados": 0, "estado": "vista_previa", "fecha_inicio": ahora, "fecha_fin": ahora,
        },
    )
    if not nueva:
        return resumen(importacion), False
    detalles = []
    errores_por_fila = {}
    vistos = set()
    for numero, fila in filas:
        datos, errores = transformar(fila)
        sku = datos.get("sku")
        if not errores:
            if sku in vistos:
                errores["sku"] = "SKU duplicado dentro del archivo."
                importacion.registros_duplicados += 1
            vistos.add(sku)
        if errores:
            importacion.registros_con_error += 1
            estado = "rechazada"
            errores_por_fila[numero] = errores
        else:
            importacion.registros_validos += 1
            estado = "actualizar" if Producto.objects.filter(sku__iexact=sku).exists() else "crear"
        detalles.append(DetalleImportacion(
            importacion=importacion, numero_fila=numero, datos_originales=json.dumps(fila, ensure_ascii=False),
            datos_procesados=json.dumps(datos, ensure_ascii=False), estado=estado,
            mensaje_error=" ".join(errores.values()),
        ))
    DetalleImportacion.objects.bulk_create(detalles)
    errores_guardados = []
    for detalle in detalles:
        for campo, mensaje in errores_por_fila.get(detalle.numero_fila, {}).items():
            errores_guardados.append(ErrorImportacion(detalle=detalle, campo=campo, mensaje=mensaje))
    ErrorImportacion.objects.bulk_create(errores_guardados)
    importacion.save(update_fields=["registros_validos", "registros_con_error", "registros_duplicados"])
    return resumen(importacion), True


def aplicar_fila(importacion, fila, usuario, ahora):
    datos = json.loads(fila.datos_procesados)
    categoria = CategoriaProducto.objects.filter(nombre__iexact=datos["categoria"]).order_by("pk").first()
    if categoria is None:
        categoria = CategoriaProducto.objects.create(nombre=datos["categoria"], descripcion="", estado="activo")
    producto = Producto.objects.select_for_update().filter(sku__iexact=datos["sku"]).first()
    creado = producto is None
    if creado:
        producto = Producto(sku=datos["sku"], descripcion="", imagen_url="")
    producto.categoria_producto = categoria
    producto.nombre = datos["nombre"]
    producto.precio = Decimal(datos["precio"])
    producto.estado = "activo" if datos["activo"] else "inactivo"
    producto.save()
    inventario, nuevo_inventario = Inventario.objects.select_for_update().get_or_create(
        producto=producto, defaults={
            "cantidad_disponible": 0, "cantidad_reservada": 0, "stock_minimo": 0,
            "version": 1, "ultima_actualizacion": ahora,
        },
    )
    if datos["stock"] < inventario.cantidad_reservada:
        raise ErrorAPI(409, "stock_insuficiente", f"El stock de {datos['sku']} es inferior a las unidades reservadas.")
    delta = datos["stock"] - inventario.cantidad_disponible
    if delta or inventario.stock_minimo != datos["umbral_minimo"]:
        inventario.cantidad_disponible = datos["stock"]
        inventario.stock_minimo = datos["umbral_minimo"]
        inventario.version += int(not nuevo_inventario)
        inventario.ultima_actualizacion = ahora
        inventario.save()
    if delta:
        MovimientoInventario.objects.create(
            inventario=inventario, usuario=usuario, importacion=importacion, tipo="importacion",
            cantidad_delta=delta, motivo=f"Importación CSV, fila {fila.numero_fila}", fecha=ahora,
            clave_operacion=f"importacion:{importacion.pk}:{fila.numero_fila}",
        )
    fila.estado = "crear" if creado else "actualizar"
    fila.save(update_fields=["estado"])


@transaction.atomic
def confirmar(importacion_id, usuario):
    # Serializa confirmaciones de distintos archivos que comparten SKU o categorías.
    with connection.cursor() as cursor:
        cursor.execute("SELECT pg_advisory_xact_lock(%s)", [728451903])
    importacion = get_object_or_404(ImportacionProductos.objects.select_for_update(), pk=importacion_id)
    if importacion.estado != "vista_previa":
        raise ErrorAPI(409, "transicion_invalida", "La importación ya fue confirmada.")
    ahora = timezone.now()
    for fila in importacion.detalle_importacion_importacion.exclude(estado="rechazada").order_by("numero_fila"):
        aplicar_fila(importacion, fila, usuario, ahora)
    importacion.estado = "aplicada"
    importacion.fecha_fin = ahora
    importacion.save(update_fields=["estado", "fecha_fin"])
    resultado = resumen(importacion)
    Auditoria.objects.create(
        usuario=usuario, entidad="importacion_productos", accion="confirmar",
        identificador_registro=str(importacion.pk), fecha=ahora,
        datos_anteriores='{"estado":"vista_previa"}',
        datos_nuevos=json.dumps({clave: valor for clave, valor in resultado.items() if clave != "errores"}),
    )
    return resultado
