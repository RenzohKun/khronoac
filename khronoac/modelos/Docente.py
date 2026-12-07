"""Docente.py: modelo de un docente y su disponibilidad horaria.

Qué hace:
    Representa a un docente con su título académico y las franjas horarias en
    las que puede dar clases, y responde si está disponible en una franja dada.

Cómo lo hace:
    Extiende Persona y guarda una lista privada de FranjaHoraria. En
    verificarDisponibilidad() comprueba si la franja pedida cabe dentro de
    alguna de sus disponibilidades (mismo día y dentro del rango de horas).

Este archivo contiene la implementación de:
    - Herencia: Docente hereda de Persona.
    - Polimorfismo: sobrescribe obtenerDatos() y obtenerCargaAcademica(), los
      métodos abstractos de Persona.
    - Principios SOLID: LSP (puede sustituir a una Persona) y SRP (solo maneja
      los datos y la disponibilidad del docente).
"""

from typing import List

from khronoac.modelos.FranjaHoraria import FranjaHoraria
from khronoac.modelos.Persona import Persona


class Docente(Persona):
    def __init__(
        self,
        cedula: str,
        nombres: str,
        apellidos: str,
        correoElectronico: str,
        tituloAcademico: str = "",
        disponibilidad: List[FranjaHoraria] | None = None,
    ) -> None:
        super().__init__(cedula, nombres, apellidos, correoElectronico)
        self.__tituloAcademico = tituloAcademico
        self.__disponibilidad = list(disponibilidad or [])

    @property
    def tituloAcademico(self) -> str:
        return self.__tituloAcademico

    @tituloAcademico.setter
    def tituloAcademico(self, valor: str) -> None:
        self.__tituloAcademico = valor

    @property
    def disponibilidad(self) -> List[FranjaHoraria]:
        return self.__disponibilidad.copy()

    @disponibilidad.setter
    def disponibilidad(self, valor: List[FranjaHoraria]) -> None:
        self.__disponibilidad = list(valor)

    def registrarDisponibilidad(self, franja: FranjaHoraria) -> None:
        if not isinstance(franja, FranjaHoraria):
            raise TypeError("La disponibilidad debe ser una FranjaHoraria.")
        if franja not in self.__disponibilidad:
            self.__disponibilidad.append(franja)

    def verificarDisponibilidad(self, franja: FranjaHoraria) -> bool:
        """Indica si la franja solicitada está contenida en una disponibilidad."""
        for disponible in self.__disponibilidad:
            if (
                disponible.diaSemana.casefold() == franja.diaSemana.casefold()
                and disponible.horaInicio <= franja.horaInicio
                and franja.horaFin <= disponible.horaFin
            ):
                return True
        return False

    def obtenerDatos(self) -> str:
        return (
            f"Docente: {self.nombres} {self.apellidos} "
            f"- Título: {self.__tituloAcademico}"
        )

    def obtenerCargaAcademica(self) -> str:
        return f"Franjas disponibles: {len(self.__disponibilidad)}"
