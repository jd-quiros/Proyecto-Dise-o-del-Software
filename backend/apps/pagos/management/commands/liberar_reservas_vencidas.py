from django.core.management.base import BaseCommand
from apps.pagos.services import liberar_reservas_vencidas


class Command(BaseCommand):
    help = "Expira pagos de la pasarela simulada y libera sus reservas vencidas."

    def handle(self, *args, **options):
        total = liberar_reservas_vencidas()
        self.stdout.write(self.style.SUCCESS(f"Pagos expirados: {total}"))
