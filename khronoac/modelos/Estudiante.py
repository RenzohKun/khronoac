"""Estudiante.py: modelo de un estudiante.

Qué hace:
    Representa a un estudiante con su tipo y la lista de asignaturas que tiene
    inscritas.

Cómo lo hace:
    Extiende Persona llamando a super().__init__() para los datos comunes y
    agrega sus propios atributos privados. Las propiedades devuelven copias de
    las listas para que no se modifiquen desde fuera (encapsulamiento).

Este archivo contiene la implementación de:
    - Herencia: Estudiante hereda de Persona y a su vez es la clase padre de
      AsistenteDocente.
    - Polimorfismo: sobrescribe obtenerDatos() y obtenerCargaAcademica(), los
      métodos abstractos de Persona.
    - Principios SOLID: LSP (puede sustituir a una Persona) y SRP (solo maneja
      los datos del estudiante).
"""

from typing import List

from khronoac.modelos.Persona import Persona
from khronoac.modelos.Asignatura import Asignatura


class Estudiante(Persona):
    def __init__(
        self,
        cedula: str,
        nombres: str,
        apellidos: str,
        correoElectronico: str,
        tipoEstudiante: str = "",
        materiasInscritas: List[Asignatura] | None = None,
    ) -> None:
        super().__init__(cedula, nombres, apellidos, correoElectronico)
        self.__tipoEstudiante = tipoEstudiante
        self.__materiasInscritas = list(materiasInscritas or [])

    @property
    def tipoEstudiante(self) -> str:
        return self.__tipoEstudiante

    @tipoEstudiante.setter
    def tipoEstudiante(self, valor: str) -> None:
        self.__tipoEstudiante = valor

    @property
    def materiasInscritas(self) -> List[Asignatura]:
        # Se entrega una copia para que la lista interna no pueda alterarse desde fuera.
        return self.__materiasInscritas.copy()

    @materiasInscritas.setter
    def materiasInscritas(self, valor: List[Asignatura]) -> None:
        self.__materiasInscritas = list(valor)

    def obtenerTipoEstudiante(self) -> str:
        return self.__tipoEstudiante

    def obtenerMateriasInscritas(self) -> List[Asignatura]:
        return self.materiasInscritas

    def obtenerDatos(self) -> str:
        return (
            f"{self.nombres} {self.apellidos} ({self.cedula}) "
            f"- Tipo: {self.__tipoEstudiante}"
        )

    def obtenerCargaAcademica(self) -> str:
        return f"Materias inscritas: {len(self.__materiasInscritas)}"
