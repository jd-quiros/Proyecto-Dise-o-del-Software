import csv

from django.core.management.base import BaseCommand, CommandError


def leer_csv(ruta_archivo):
    """Devuelve una lista de diccionarios, uno por cada fila del CSV."""
    with open(ruta_archivo, encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo, delimiter=";")
        if not lector.fieldnames:
            raise ValueError("El CSV está vacío o no tiene encabezados.")
        if any(not titulo.strip() for titulo in lector.fieldnames):
            raise ValueError("Los encabezados del CSV no pueden estar vacíos.")
        if len(set(lector.fieldnames)) != len(lector.fieldnames):
            raise ValueError("El CSV contiene encabezados duplicados.")

        filas = []
        for fila in lector:
            if None in fila or any(valor is None for valor in fila.values()):
                raise ValueError(
                    f"La fila que termina en la línea {lector.line_num} "
                    "no tiene la misma cantidad de campos que el encabezado."
                )
            filas.append(fila)

    return filas


class Command(BaseCommand):
    help = "Lee un CSV separado por punto y coma y devuelve un diccionario por fila."

    def add_arguments(self, parser):
        parser.add_argument("ruta_csv", help="Ruta del archivo CSV que se leerá.")

    def handle(self, *args, **options):
        try:
            filas = leer_csv(options["ruta_csv"])
        except (OSError, UnicodeError, csv.Error, ValueError) as error:
            raise CommandError(f"No se pudo leer el CSV: {error}") from error
        self.stdout.write(str(filas))
