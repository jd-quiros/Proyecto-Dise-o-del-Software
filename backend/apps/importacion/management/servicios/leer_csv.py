import csv

def leer_csv(ruta_archivo):
    """Devuelve un diccionario con una lista de valores por cada columna."""
    with open(ruta_archivo, encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo, delimiter=";")
        if not lector.fieldnames:
            raise ValueError("El CSV está vacío o no tiene encabezados.")
        if any(not titulo.strip() for titulo in lector.fieldnames):
            raise ValueError("Los encabezados del CSV no pueden estar vacíos.")
        if len(set(lector.fieldnames)) != len(lector.fieldnames):
            raise ValueError("El CSV contiene encabezados duplicados.")

        columnas = {titulo: [] for titulo in lector.fieldnames}
        for fila in lector:
            if None in fila or any(valor is None for valor in fila.values()):
                raise ValueError(
                    f"La fila que termina en la línea {lector.line_num} "
                    "no tiene la misma cantidad de campos que el encabezado."
                )
            for titulo, valor in fila.items():
                columnas[titulo].append(valor)

    return columnas
