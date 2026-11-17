from apps.catalogo.models import Producto


def validar_actualizacion(producto):
    """Comprueba si el SKU de una fila existe, sin distinguir mayúsculas."""
    sku = str(producto.get("sku") or "").strip()
    return bool(sku) and Producto.objects.filter(sku__iexact=sku).exists()
