from django.utils import timezone
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from apps.comun.api import EsAdministrador

from .horario_dsl.programa import ZONA, analizar
from .services import aplicar, datos_configuracion, reglas, vigente


class FuenteHorario(serializers.Serializer):
    fuente = serializers.CharField(allow_blank=True, trim_whitespace=False, max_length=100_000)


def interpretar(request, hoy):
    solicitud = FuenteHorario(data=request.data)
    solicitud.is_valid(raise_exception=True)
    fuente = solicitud.validated_data["fuente"]
    programa, errores = analizar(fuente, hoy)
    resultado = {
        "valido": programa is not None,
        "errores": errores,
        "advertencias": programa[4] if programa else [],
        "reglas": reglas(programa) if programa else None,
    }
    return fuente, programa, resultado


@extend_schema(request=FuenteHorario, responses={200: OpenApiTypes.OBJECT}, methods=["PUT"])
@extend_schema(responses={200: OpenApiTypes.OBJECT}, methods=["GET"])
@api_view(["GET", "PUT"])
@permission_classes([EsAdministrador])
def horario(request):
    if request.method == "GET":
        return Response(datos_configuracion(vigente()))
    ahora = timezone.now()
    fuente, programa, resultado = interpretar(request, ahora.astimezone(ZONA).date())
    if programa is None:
        return Response(resultado, status=400)
    return Response(aplicar(fuente, programa, request.user, ahora))


@extend_schema(request=FuenteHorario, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsAdministrador])
def validar_horario(request):
    return Response(interpretar(request, timezone.now().astimezone(ZONA).date())[2])


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([EsAdministrador])
def dashboard(request):
    from django.db.models import F, Sum

    from apps.citas.models import Cita
    from apps.inventario.models import Inventario
    from apps.pagos.models import Pago
    from apps.pedidos.models import Pedido

    hoy = timezone.localdate()
    ventas = Pago.objects.filter(estado="aprobado", fecha_pago__date=hoy).aggregate(total=Sum("monto"))["total"]
    return Response({
        "citas_hoy": Cita.objects.filter(fecha_inicio__date=hoy).exclude(estado="cancelada").count(),
        "pedidos_nuevos": Pedido.objects.filter(fecha_pedido__date=hoy).count(),
        "ventas_hoy": f"{ventas or 0:.2f}",
        "productos_stock_bajo": Inventario.objects.filter(
            cantidad_disponible__lte=F("cantidad_reservada") + F("stock_minimo")
        ).count(),
    })
