"""Subpaquete planificacion: algoritmo y patrones que generan el horario.

Qué hace:
    Reexporta las clases públicas de la planificación: los builders y el
    director, el planificador, el resultado, los errores y el servicio que lo
    coordina todo.

Este archivo solo reexporta. En los módulos del subpaquete están los patrones
Builder (creacional), Adapter y Facade (estructurales) y Strategy y Observer
(de comportamiento); ver la cabecera de cada uno.
"""

from .HorarioBuilder import (
    HorarioAcademicoBuilder,
    HorarioBuilder,
    HorarioDirector,
    HorarioDocenteBuilder,
    HorarioExamenesBuilder,
    HorarioResultado,
)
from .ResultadoPlanificacion import ResultadoPlanificacion
from .PlanificadorHorario import PlanificadorHorario
from .ErroresPlanificacion import DatosPlanificacionInvalidos, SinPlanificacionDisponible
from .ServicioPlanificacionHorario import ServicioPlanificacionHorario

__all__ = [
    "DatosPlanificacionInvalidos",
    "HorarioAcademicoBuilder",
    "HorarioBuilder",
    "HorarioDirector",
    "HorarioDocenteBuilder",
    "HorarioExamenesBuilder",
    "HorarioResultado",
    "PlanificadorHorario",
    "ResultadoPlanificacion",
    "ServicioPlanificacionHorario",
    "SinPlanificacionDisponible",
]
