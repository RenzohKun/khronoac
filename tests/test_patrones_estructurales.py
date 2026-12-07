"""test_patrones_estructurales.py: prueba del patrón Decorator.

Qué hace:
    Verifica que un Laboratorio se comporta como un EspacioFisico (delega
    reservas y disponibilidad en el espacio que envuelve) y que solo es apto
    para asignaturas que requieren laboratorio.

Cómo lo hace:
    Con unittest crea un Laboratorio, una FranjaHoraria y dos Asignatura, y
    comprueba los resultados con assertTrue, assertFalse, assertEqual y
    assertIsInstance.

Este archivo contiene pruebas sobre:
    - Patrón estructural Decorator (Laboratorio sobre EspacioFisico).
    - Herencia y polimorfismo: assertIsInstance confirma que un Laboratorio es
      un EspacioFisico, y esAptoParaAsignatura() responde según la clase real.
    - Herencia: la clase de prueba hereda de unittest.TestCase.
"""

import unittest
from datetime import time

from khronoac.modelos.Asignatura import Asignatura
from khronoac.modelos.EspacioFisico import EspacioFisico
from khronoac.modelos.FranjaHoraria import FranjaHoraria
from khronoac.modelos.Laboratorio import Laboratorio


class PatronesEstructuralesTests(unittest.TestCase):
    def test_laboratorio_decorates_and_delegates_space_behavior(self) -> None:
        laboratorio = Laboratorio("LAB-01", 30, "PC", "Computación")
        franja = FranjaHoraria("Lunes", time(8), time(9))

        self.assertIsInstance(laboratorio, EspacioFisico)
        self.assertTrue(
            laboratorio.esAptoParaAsignatura(Asignatura("Programación", 3, True))
        )
        self.assertFalse(
            laboratorio.esAptoParaAsignatura(Asignatura("Matemática", 3, False))
        )
        self.assertTrue(laboratorio.reservarFranja(franja))
        self.assertEqual([franja], laboratorio.franjasOcupadas)
        self.assertFalse(laboratorio.estaDisponible(franja))

if __name__ == "__main__":
    unittest.main()
