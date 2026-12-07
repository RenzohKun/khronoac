"""EstrategiaPlanificacion.py: estrategias para ordenar las franjas candidatas.

Qué hace:
    Define distintas formas de priorizar las combinaciones (día, hora,
    espacio) que el planificador prueba para cada clase: balanceada (reparte
    la carga entre los días), matutina (primero las horas más tempranas) y
    compacta (llena primero los primeros días de la semana).

Cómo lo hace:
    EstrategiaPlanificacion es una clase abstracta con un único método,
    ordenarCandidatos(). Cada estrategia concreta lo implementa con sorted() y
    una clave de ordenamiento distinta.

Este archivo contiene la implementación de:
    - Patrón de comportamiento Strategy: familia de algoritmos
      intercambiables; PlanificadorHorario recibe una estrategia y puede
      cambiarla en tiempo de ejecución con establecerEstrategia().
    - Clase abstracta: EstrategiaPlanificacion (ABC con @abstractmethod).
    - Herencia: EstrategiaBalanceada, EstrategiaMatutina y EstrategiaCompacta
      heredan de EstrategiaPlanificacion.
    - Polimorfismo: el planificador llama a ordenarCandidatos() sin saber qué
      estrategia concreta tiene.
    - Principios SOLID: OCP (una estrategia nueva es una clase nueva, sin
      modificar el planificador), LSP (cualquier estrategia sustituye a la
      base), ISP (interfaz de un solo método) y DIP (el planificador depende
      de la abstracción).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Mapping, Sequence


class EstrategiaPlanificacion(ABC):
    """Interfaz base del patrón Strategy para priorizar franjas candidatas."""

    @abstractmethod
    def ordenarCandidatos(
        self,
        candidatos: Sequence[tuple[str, int, str]],
        sesionesPorDia: Mapping[str, int],
        diasOrdenados: tuple[str, ...],
    ) -> list[tuple[str, int, str]]:
        """Ordena las combinaciones (dia, hora, codigoEspacio) según el criterio."""
        ...


class EstrategiaBalanceada(EstrategiaPlanificacion):
    """Distribuye equitativamente la carga académica a lo largo de la semana."""

    def ordenarCandidatos(
        self,
        candidatos: Sequence[tuple[str, int, str]],
        sesionesPorDia: Mapping[str, int],
        diasOrdenados: tuple[str, ...],
    ) -> list[tuple[str, int, str]]:
        return sorted(
            candidatos,
            key=lambda candidato: (
                sesionesPorDia.get(candidato[0], 0),
                diasOrdenados.index(candidato[0]),
                candidato[1],
                candidato[2],
            ),
        )


class EstrategiaMatutina(EstrategiaPlanificacion):
    """Prioriza los bloques horarios más tempranos antes que el balanceo por día."""

    def ordenarCandidatos(
        self,
        candidatos: Sequence[tuple[str, int, str]],
        sesionesPorDia: Mapping[str, int],
        diasOrdenados: tuple[str, ...],
    ) -> list[tuple[str, int, str]]:
        return sorted(
            candidatos,
            key=lambda candidato: (
                candidato[1],
                sesionesPorDia.get(candidato[0], 0),
                diasOrdenados.index(candidato[0]),
                candidato[2],
            ),
        )


class EstrategiaCompacta(EstrategiaPlanificacion):
    """Agrupa las sesiones en los primeros días disponibles de la semana."""

    def ordenarCandidatos(
        self,
        candidatos: Sequence[tuple[str, int, str]],
        sesionesPorDia: Mapping[str, int],
        diasOrdenados: tuple[str, ...],
    ) -> list[tuple[str, int, str]]:
        return sorted(
            candidatos,
            key=lambda candidato: (
                diasOrdenados.index(candidato[0]),
                candidato[1],
                candidato[2],
            ),
        )