"""ObservadorHorario.py: notificación de eventos de la planificación.

Qué hace:
    Permite que otros objetos se enteren automáticamente de lo que pasa en la
    planificación (por ejemplo, cuando cambia la estrategia o se genera un
    horario) y guarda un historial de esos eventos que la interfaz muestra.

Cómo lo hace:
    SujetoPlanificacion mantiene una lista privada de observadores con
    suscribir(), desuscribir() y notificar(); al notificar, llama a
    actualizar() en cada observador. HistorialEventosHorario es un observador
    concreto que registra cada evento con su fecha y hora.

Este archivo contiene la implementación de:
    - Patrón de comportamiento Observer: ObservadorHorario (observador),
      SujetoPlanificacion (sujeto) e HistorialEventosHorario (observador
      concreto).
    - Clase abstracta: ObservadorHorario (ABC con actualizar() abstracto).
    - Herencia: HistorialEventosHorario hereda de ObservadorHorario.
    - Polimorfismo: notificar() llama a actualizar() en cada observador sin
      conocer su clase concreta.
    - Inyección de dependencias: los observadores se entregan al sujeto con
      suscribir() en vez de que el sujeto los cree.
    - Principios SOLID: OCP (se agregan observadores sin modificar el sujeto),
      ISP (interfaz de un solo método) y DIP (el sujeto depende de la
      abstracción ObservadorHorario).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any


class ObservadorHorario(ABC):
    """Interfaz del patrón Observer para suscriptores de eventos de planificación."""

    @abstractmethod
    def actualizar(self, evento: str, detalle: dict[str, Any]) -> None:
        """Recibe notificaciones cuando ocurre un cambio en la planificación."""
        ...


class SujetoPlanificacion:
    """Gestiona la suscripción y notificación de observadores de planificación."""

    def __init__(self) -> None:
        self.__observadores: list[ObservadorHorario] = []

    def suscribir(self, observador: ObservadorHorario) -> None:
        if not isinstance(observador, ObservadorHorario):
            raise TypeError("El observador debe implementar ObservadorHorario.")
        if observador not in self.__observadores:
            self.__observadores.append(observador)

    def desuscribir(self, observador: ObservadorHorario) -> None:
        if observador in self.__observadores:
            self.__observadores.remove(observador)

    def notificar(self, evento: str, detalle: dict[str, Any] | None = None) -> None:
        carga = dict(detalle or {})
        for observador in list(self.__observadores):
            observador.actualizar(evento, carga)


class HistorialEventosHorario(ObservadorHorario):
    """Observador concreto que registra los eventos ocurridos durante la planificación."""

    def __init__(self) -> None:
        self.__registros: list[dict[str, Any]] = []

    @property
    def registros(self) -> list[dict[str, Any]]:
        return list(self.__registros)

    def actualizar(self, evento: str, detalle: dict[str, Any]) -> None:
        self.__registros.append({
            "marcaTiempo": datetime.now().isoformat(timespec="seconds"),
            "evento": evento,
            "detalle": dict(detalle),
        })

    def limpiarHistorial(self) -> None:
        self.__registros.clear()