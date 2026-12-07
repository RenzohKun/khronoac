"""AsistenteDocente.py: modelo de un estudiante que asiste a un docente.

Qué hace:
    Representa a un estudiante que además apoya a un docente durante cierta
    cantidad de horas.

Cómo lo hace:
    Extiende Estudiante (que a su vez extiende Persona), valida que las horas
    de asistencia no sean negativas y añade los atributos
    horasAsignadaAsistencia y docenteApoya.

Este archivo contiene la implementación de:
    - Herencia multinivel: Persona -> Estudiante -> AsistenteDocente.
    - Polimorfismo: sobrescribe obtenerCargaAcademica() para incluir las horas
      de asistencia; obtenerDatos() lo hereda de Estudiante.
    - Principios SOLID: OCP (extiende a Estudiante sin modificarlo) y LSP
      (puede usarse donde se espera un Estudiante o una Persona).
"""

from typing import List

from khronoac.modelos.Estudiante import Estudiante
from khronoac.modelos.Asignatura import Asignatura

class AsistenteDocente(Estudiante):
    def __init__(
        self,
        cedula: str,
        nombres: str,
        apellidos: str,
        correoElectronico: str,
        tipoEstudiante: str = "Asistente",
        horasAsignadaAsistencia: int = 0,
        docenteApoya: str = "",
        materiasInscritas: List[Asignatura] | None = None,
    ) -> None:
        super().__init__(
            cedula,
            nombres,
            apellidos,
            correoElectronico,
            tipoEstudiante,
            materiasInscritas,
        )
        if horasAsignadaAsistencia < 0:
            raise ValueError("Las horas de asistencia no pueden ser negativas.")
        self.__horasAsignadaAsistencia = horasAsignadaAsistencia
        self.__docenteApoya = docenteApoya

    @property
    def horasAsignadaAsistencia(self) -> int:
        return self.__horasAsignadaAsistencia

    @horasAsignadaAsistencia.setter
    def horasAsignadaAsistencia(self, valor: int) -> None:
        if valor < 0:
            raise ValueError("Las horas de asistencia no pueden ser negativas.")
        self.__horasAsignadaAsistencia = valor

    @property
    def docenteApoya(self) -> str:
        return self.__docenteApoya

    @docenteApoya.setter
    def docenteApoya(self, valor: str) -> None:
        self.__docenteApoya = valor

    def programarAsistencia(self) -> None:
        print(
            f"Asistencia programada con el docente {self.__docenteApoya} "
            f"por {self.__horasAsignadaAsistencia} horas."
        )

    def obtenerCargaAcademica(self) -> str:
        return (
            f"Asistencia a {self.__docenteApoya}: "
            f"{self.__horasAsignadaAsistencia} horas | "
            f"Materias cursando: {len(self.materiasInscritas)}"
        )