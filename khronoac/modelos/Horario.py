"""Horario.py: modelo de un horario académico.

Qué hace:
    Agrupa las franjas de un horario (con identificador, período y tipo),
    detecta si hay franjas que se cruzan y genera un texto con la malla
    horaria.

Cómo lo hace:
    Guarda una lista privada de objetos IFranjaHoraria. agregarFranja() solo
    acepta objetos que implementen esa interfaz y validarConflictos() compara
    cada par de franjas con verificarSolapamiento().

Este archivo contiene la implementación de:
    - Polimorfismo: trabaja con cualquier objeto que implemente IFranjaHoraria;
      verificarSolapamiento() se ejecuta en la clase concreta.
    - Principios SOLID: DIP (depende de la abstracción IFranjaHoraria y no de
      FranjaHoraria) y SRP (solo maneja las franjas del horario).
    - Es el producto que arma el patrón Builder (ver
      planificacion/HorarioBuilder.py).
"""

from typing import List

from khronoac.abstraccion.IFranjaHoraria import IFranjaHoraria


class Horario:
    def __init__(self, idHorario: str, periodoAcademico: str, tipoHorario: str) -> None:
        self.__idHorario = idHorario
        self.__periodoAcademico = periodoAcademico
        self.__tipoHorario = tipoHorario
        self.__franjasHorarias: List[IFranjaHoraria] = []

    @property
    def idHorario(self) -> str:
        return self.__idHorario

    @idHorario.setter
    def idHorario(self, valor: str) -> None:
        self.__idHorario = valor

    @property
    def periodoAcademico(self) -> str:
        return self.__periodoAcademico

    @periodoAcademico.setter
    def periodoAcademico(self, valor: str) -> None:
        self.__periodoAcademico = valor

    @property
    def tipoHorario(self) -> str:
        return self.__tipoHorario

    @tipoHorario.setter
    def tipoHorario(self, valor: str) -> None:
        self.__tipoHorario = valor

    @property
    def franjasHorarias(self) -> List[IFranjaHoraria]:
        return self.__franjasHorarias.copy()

    def agregarFranja(self, franja: IFranjaHoraria) -> None:
        if not isinstance(franja, IFranjaHoraria):
            raise TypeError("Solo se pueden agregar objetos que implementen IFranjaHoraria.")
        self.__franjasHorarias.append(franja)

    def validarConflictos(self) -> bool:
        """Devuelve True cuando hay al menos dos franjas que se solapan."""
        for indice, franja in enumerate(self.__franjasHorarias):
            if any(
                franja.verificarSolapamiento(otra)
                for otra in self.__franjasHorarias[indice + 1 :]
            ):
                return True
        return False

    def generarMallaHoraria(self) -> str:
        lineas = [
            f"--- Malla Horaria: {self.__idHorario} ({self.__periodoAcademico}) ---"
        ]
        for franja in self.__franjasHorarias:
            lineas.append(
                f"- {franja.diaSemana}: "
                f"{franja.horaInicio.strftime('%H:%M')} - "
                f"{franja.horaFin.strftime('%H:%M')}"
            )
        return "\n".join(lineas)

