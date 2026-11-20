from datetime import date, datetime, time, timedelta
from unittest import TestCase

from apps.administracion.horario_dsl.programa import ZONA, analizar, compilar
from apps.citas.services import bloques_libres

HOY = date(2026, 11, 1)


class HorarioDSLTests(TestCase):
    def test_ejemplo_documentado(self):
        fuente = (
            'lunes a viernes 09:00-12:00, 13:00-18:00\n'
            'sabado 09:00-14:00\ndomingo cerrado\nferiado 2026-12-25 "Navidad"\n'
            'feriado 2026-12-31 a 2027-01-01 "Fin de año"\n'
            'bloqueo 2026-11-20 13:00-15:00 "Capacitación"\n'
            'bloqueo 2026-11-28 "Inventario"\nintervalo 15'
        )
        programa, errores = analizar(fuente, HOY)
        self.assertEqual(errores, [])
        franjas, bloqueos, intervalo = compilar(programa, HOY)
        self.assertEqual((len(franjas), len(bloqueos), intervalo), (11, 4, 15))
        self.assertEqual(bloqueos[1]["fecha_fin"].date(), date(2027, 1, 2))

    def test_reglas_y_posiciones(self):
        casos = [
            ("lunes 18:00-09:00", "S1", 1),
            ("lunes 09:00-13:00, 12:00-18:00", "S2", 1),
            ("lunes 09:00-12:00\nlunes a viernes 09:00-18:00", "S3", 2),
            ("feriado 2026-02-30", "S4", 1),
            ("martes 9:00-12:00", "inesperado", 1),
            ("feriado 2026-12-31 a 2026-12-01", "S5", 1),
            ("intervalo 7", "S6", 1),
            ("domingo cerrado", "S7", 1),
        ]
        for fuente, codigo, linea in casos:
            with self.subTest(fuente=fuente):
                programa, errores = analizar(fuente, HOY)
                self.assertIsNone(programa)
                self.assertEqual(errores[0]["linea"], linea)
                self.assertIn(codigo, errores[0]["mensaje"])

    def test_tildes_y_advertencias(self):
        programa, errores = analizar(
            'Sábado 09:00-14:00\nbloqueo 2026-10-31\nbloqueo 2026-11-02 "Cerrado # motivo"', HOY,
        )
        self.assertEqual(errores, [])
        self.assertEqual(len(programa[4]), 2)
        self.assertEqual(compilar(programa, HOY)[1], [])

    def test_duracion_e_intervalo_son_independientes(self):
        ahora = datetime.combine(HOY, time.min, ZONA)
        franjas = [(time(9), time(12))]
        bloques = bloques_libres(HOY, franjas, [], timedelta(minutes=45), timedelta(minutes=15), ahora)
        self.assertEqual(bloques[-1]["inicio"].time(), time(11, 15))
        intervalo = [(ahora.replace(hour=13), ahora.replace(hour=15))]
        bloques = bloques_libres(
            HOY, [(time(12), time(18))], intervalo, timedelta(hours=1), timedelta(minutes=15), ahora,
        )
        inicios = {b["inicio"].time() for b in bloques}
        self.assertNotIn(time(12, 30), inicios)
        self.assertNotIn(time(13), inicios)
        self.assertIn(time(15), inicios)
