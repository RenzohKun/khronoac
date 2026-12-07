"""FranjaHoraria.py: implementación concreta de una franja horaria.

Qué hace:
    Representa un bloque de tiempo (día, hora de inicio y hora de fin), valida
    que el inicio sea anterior al fin, detecta solapamientos con otras franjas
    y permite crear copias modificadas de sí misma.

Cómo lo hace:
    Implementa IFranjaHoraria con atributos privados y propiedades; los
    setters de horas revierten el cambio si la validación falla. clonar() hace
    una copia superficial con copy.copy() y le cambia el día o las horas.

Este archivo contiene la implementación de:
    - Patrón creacional Prototype: clonar() crea nuevas franjas copiando un
      objeto existente; PlanificadorHorario lo usa con un prototipo de bloque
      para generar las franjas candidatas.
    - Herencia: FranjaHoraria hereda de la clase abstracta IFranjaHoraria.
    - Polimorfismo: implementa los miembros abstractos (diaSemana,
      horaInicio, horaFin y verificarSolapamiento) que Horario usa a través de
      la interfaz.
    - Principios SOLID: DIP (cumple la abstracción de la que dependen otras
      clases) y LSP (puede usarse donde se espera una IFranjaHoraria).
"""

import copy
from datetime import time

from khronoac.abstraccion.IFranjaHoraria import IFranjaHoraria


class FranjaHoraria(IFranjaHoraria):
    def __init__(self, diaSemana: str, horaInicio: time, horaFin: time) -> None:
        self.__diaSemana = diaSemana
        self.__horaInicio = horaInicio
        self.__horaFin = horaFin
        self.validarHoras()

    @property
    def diaSemana(self) -> str:
        return self.__diaSemana

    @diaSemana.setter
    def diaSemana(self, valor: str) -> None:
        self.__diaSemana = valor

    @property
    def horaInicio(self) -> time:
        return self.__horaInicio

    @horaInicio.setter
    def horaInicio(self, valor: time) -> None:
        anterior = self.__horaInicio
        self.__horaInicio = valor
        try:
            self.validarHoras()
        except (TypeError, ValueError):
            self.__horaInicio = anterior
            raise

    @property
    def horaFin(self) -> time:
        return self.__horaFin

    @horaFin.setter
    def horaFin(self, valor: time) -> None:
        anterior = self.__horaFin
        self.__horaFin = valor
        try:
            self.validarHoras()
        except (TypeError, ValueError):
            self.__horaFin = anterior
            raise

    def validarHoras(self) -> None:
        if not isinstance(self.__horaInicio, time) or not isinstance(self.__horaFin, time):
            raise TypeError("Las horas deben ser objetos datetime.time.")
        if self.__horaInicio >= self.__horaFin:
            raise ValueError("La hora de inicio debe ser anterior a la hora de fin.")

    def verificarSolapamiento(self, otraFranja: IFranjaHoraria) -> bool:
        if self.__diaSemana.casefold() != otraFranja.diaSemana.casefold():
            return False
        return (
            self.__horaInicio < otraFranja.horaFin
            and otraFranja.horaInicio < self.__horaFin
        )

    def clonar(
        self,
        nuevoDia: str | None = None,
        nuevaHoraInicio: time | None = None,
        nuevaHoraFin: time | None = None,
    ) -> "FranjaHoraria":
        clon = copy.copy(self)

        if nuevoDia is not None:
            clon.diaSemana = nuevoDia
        if nuevaHoraInicio is not None:
            clon._FranjaHoraria__horaInicio = nuevaHoraInicio
        if nuevaHoraFin is not None:
            clon._FranjaHoraria__horaFin = nuevaHoraFin

        clon.validarHoras()

        return clon