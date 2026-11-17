from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.catalogo.models import CategoriaProducto, Producto
from apps.importacion.management.commands.importar_producto import leer_csv
from apps.inventario.models import Inventario

from .validaciones import validar_actualizacion


def _validar_campos(fila, campos, numero):
    vacios = [campo for campo in campos if not str(fila.get(campo) or "").strip()]
    vacios.extend(
        campo for campo, valor in fila.items()
        if campo not in campos and not str(valor or "").strip()
    )
    if vacios:
        raise ValueError(f"Fila {numero}: campos vacíos o faltantes: {', '.join(vacios)}.")


@transaction.atomic
def actualizar_stock(ruta_archivo):
    """Reemplaza la cantidad disponible de los SKU existentes desde un CSV."""
    productos = leer_csv(ruta_archivo)
    actualizados = []
    for numero, fila in enumerate(productos, start=2):
        _validar_campos(fila, ("sku", "cantidad_disponible"), numero)
        if not validar_actualizacion(fila):
            raise ValueError(f"Fila {numero}: el SKU {fila['sku']} no existe.")
        try:
            cantidad = int(fila["cantidad_disponible"].strip())
        except ValueError as error:
            raise ValueError(f"Fila {numero}: cantidad_disponible debe ser un entero.") from error
        if cantidad < 0:
            raise ValueError(f"Fila {numero}: cantidad_disponible no puede ser negativa.")

        producto = Producto.objects.select_for_update().get(sku__iexact=fila["sku"].strip())
        inventario, creado = Inventario.objects.select_for_update().get_or_create(
            producto=producto,
            defaults={
                "cantidad_disponible": cantidad,
                "cantidad_reservada": 0,
                "stock_minimo": 0,
                "version": 1,
                "ultima_actualizacion": timezone.now(),
            },
        )
        if not creado:
            inventario.cantidad_disponible = cantidad
            inventario.version += 1
            inventario.ultima_actualizacion = timezone.now()
            inventario.save(update_fields=["cantidad_disponible", "version", "ultima_actualizacion"])
        actualizados.append(inventario)
    return actualizados


@transaction.atomic
def agregar_nuevos_productos(ruta_archivo):
    """Crea productos desde el CSV validando campos y convirtiendo textos a mayúsculas."""
    filas = leer_csv(ruta_archivo)
    campos = ("sku", "nombre", "descripcion", "precio", "id_categoria_producto", "estado", "imagen_url")
    creados = []
    for numero, fila in enumerate(filas, start=2):
        _validar_campos(fila, campos, numero)
        datos = {
            campo: valor.strip() if campo == "imagen_url" else valor.strip().upper()
            for campo, valor in fila.items()
        }
        if validar_actualizacion(datos):
            raise ValueError(f"Fila {numero}: el SKU {datos['sku']} ya existe.")
        try:
            categoria_id = int(datos["id_categoria_producto"])
        except ValueError as error:
            raise ValueError(f"Fila {numero}: id_categoria_producto debe ser un entero.") from error
        if not CategoriaProducto.objects.filter(pk=categoria_id).exists():
            raise ValueError(f"Fila {numero}: la categoría {categoria_id} no existe.")
        try:
            precio = Decimal(datos["precio"])
        except InvalidOperation as error:
            raise ValueError(f"Fila {numero}: precio inválido.") from error
        if not precio.is_finite() or precio < 0:
            raise ValueError(f"Fila {numero}: precio debe ser un número finito no negativo.")

        producto = Producto(
            categoria_producto_id=categoria_id,
            sku=datos["sku"],
            nombre=datos["nombre"],
            descripcion=datos["descripcion"],
            precio=precio,
            estado=datos["estado"],
            imagen_url=datos["imagen_url"],
        )
        try:
            producto.full_clean()
        except ValidationError as error:
            raise ValueError(f"Fila {numero}: {error}") from error
        producto.save()
        creados.append(producto)
    return creados
