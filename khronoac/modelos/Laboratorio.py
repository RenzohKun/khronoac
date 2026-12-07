"""Laboratorio.py: decorador concreto que convierte un espacio en laboratorio.

Qué hace:
    Representa un laboratorio: un espacio físico con equipos especiales y un
    tipo de laboratorio, que solo es apto para asignaturas que requieren
    laboratorio.

Cómo lo hace:
    Crea internamente un EspacioFisico con el código y la capacidad, lo pasa a
    EspacioDecorador (que delega reservas, aforo y disponibilidad) y redefine
    esAptoParaAsignatura().

Este archivo contiene la implementación de:
    - Patrón estructural Decorator: decorador concreto de EspacioFisico.
    - Herencia multinivel: Laboratorio -> EspacioDecorador -> EspacioFisico.
    - Polimorfismo: sobrescribe esAptoParaAsignatura(); un aula devuelve True
      si la asignatura NO requiere laboratorio y un Laboratorio solo si lo
      requiere.
    - Principios SOLID: OCP (añade comportamiento sin modificar EspacioFisico)
      y LSP (se puede usar en cualquier lugar donde se espera un
      EspacioFisico).
"""

from khronoac.modelos.Asignatura import Asignatura
from khronoac.modelos.EspacioFisico import EspacioDecorador, EspacioFisico


# -------- Decorator: laboratorio concreto --------
class Laboratorio(EspacioDecorador):
    def __init__(
        self,
        codigoAula: str,
        capacidadMaxima: int,
        equiposEspeciales: str,
        tipoLaboratorio: str,
    ) -> None:
        super().__init__(EspacioFisico(codigoAula, capacidadMaxima))
        self.__equiposEspeciales = equiposEspeciales
        self.__tipoLaboratorio = tipoLaboratorio

    @property
    def equiposEspeciales(self) -> str:
        return self.__equiposEspeciales

    @equiposEspeciales.setter
    def equiposEspeciales(self, valor: str) -> None:
        self.__equiposEspeciales = valor

    @property
    def tipoLaboratorio(self) -> str:
        return self.__tipoLaboratorio

    @tipoLaboratorio.setter
    def tipoLaboratorio(self, valor: str) -> None:
        self.__tipoLaboratorio = valor

    def esAptoParaAsignatura(self, asignatura: Asignatura) -> bool:
        """Sobrescribe el contrato del padre (LSP): Apto únicamente si la asignatura requiere laboratorio."""
        if not isinstance(asignatura, Asignatura):
            raise TypeError("Se esperaba un objeto Asignatura.")
        return asignatura.requiereLaboratorio()
# ----- Fin del patrón Decorator ------------