"""EntradaPlanificacion.py: adaptador de entrada de la planificación.

Qué hace:
    Recibe los registros en el formato externo (diccionarios que vienen de los
    formularios o del JSON) y los transforma en objetos de dominio (Docente,
    Asignatura, espacios y FranjaHoraria) agrupados en DatosPlanificacion, la
    estructura que entiende el planificador.

Cómo lo hace:
    adaptarDatosPlanificacion() construye docentes, espacios y asignaturas; si
    falta un campo o un valor no es válido, convierte el error en
    DatosPlanificacionInvalidos. crearDocente() genera las franjas disponibles
    del docente, ya sea con franjas específicas o con días y un rango de
    horas, recortadas al horario laboral. Las clases de datos usan
    @dataclass(frozen=True) para que no puedan modificarse.

Este archivo contiene la implementación de:
    - Patrón estructural Adapter: adapta los datos externos (diccionarios) a
      lo que espera el planificador. No es el Adapter clásico basado en una
      clase adaptadora, sino un módulo con funciones de conversión que cumple
      el mismo papel.
    - Uso del patrón Factory Method: los espacios se crean con crearEspacio().
    - Principios SOLID: SRP (la conversión de formato está separada del
      algoritmo) y DIP (el planificador no depende del formato de los
      formularios ni del JSON).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import time
from typing import Any

from khronoac.fabrica_espacios import crearEspacio
from khronoac.modelos.Asignatura import Asignatura
from khronoac.modelos.Docente import Docente
from khronoac.modelos.EspacioFisico import EspacioFisico
from khronoac.modelos.FranjaHoraria import FranjaHoraria
from .ErroresPlanificacion import DatosPlanificacionInvalidos


# -------- Adapter --------
@dataclass(frozen=True)
class AsignaturaPlanificacion:

    # Datos de asignatura que el algoritmo necesita para planificar.

    asignatura: Asignatura
    docenteCedula: str
    demandaEstimada: int
    docentesPorParalelo: dict[str, str] = field(default_factory=dict)
    nivel: str = ""


@dataclass(frozen=True)
class DatosPlanificacion:

    # Entrada normalizada que separa el algoritmo del formato de formularios y JSON.

    asignaturas: list[AsignaturaPlanificacion]
    docentes: dict[str, Docente]
    espacios: dict[str, EspacioFisico]


def adaptarDatosPlanificacion(
    registrosAsignaturas: list[dict[str, Any]],
    registrosDocentes: list[dict[str, Any]],
    registrosEspacios: list[dict[str, Any]],
    horaInicio: int,
    horaFin: int,
) -> DatosPlanificacion:

    # Convierte registros externos a entidades y datos usados por planificación.

    try:
        docentes = {
            registro["cedula"]: crearDocente(registro, horaInicio, horaFin)
            for registro in registrosDocentes
        }
        espacios = {
            registro["codigoAula"]: crearEspacio(registro)
            for registro in registrosEspacios
        }
        asignaturas = [
            AsignaturaPlanificacion(
                asignatura=Asignatura(
                    registro["nombreAsignatura"],
                    registro["horasRequeridas"],
                    registro["requiereLaboratorio"],
                ),
                docenteCedula=registro["docenteCedula"],
                demandaEstimada=int(registro["demandaEstimada"]),
                docentesPorParalelo=dict(registro.get("docentesPorParalelo") or {}),
                nivel=str(registro.get("nivel") or "").strip(),
            )
            for registro in registrosAsignaturas
        ]
    except (KeyError, TypeError, ValueError) as error:
        raise DatosPlanificacionInvalidos(
            f"Los datos de planificación no son válidos: {error}"
        ) from error
    return DatosPlanificacion(asignaturas, docentes, espacios)


def crearDocente(
    registro: dict[str, Any], horaInicio: int, horaFin: int
) -> Docente:

    # Crea el docente de dominio y sus franjas disponibles por día y hora.

    docente = Docente(
        registro["cedula"],
        registro["nombres"],
        registro["apellidos"],
        registro["correoElectronico"],
        registro["tituloAcademico"],
    )
    franjas_especificas = registro.get("franjasDisponibles") or []
    if franjas_especificas:
        for item in franjas_especificas:
            inicio = max(horaInicio, int(item["horaInicio"]))
            fin = min(horaFin, int(item["horaFin"]))
            if inicio < fin:
                docente.registrarDisponibilidad(
                    FranjaHoraria(item["dia"], time(inicio), time(fin))
                )
        return docente

    inicio_doc = registro.get("horaInicioDisponibilidad")
    fin_doc = registro.get("horaFinDisponibilidad")
    inicio_efectivo = max(horaInicio, int(inicio_doc)) if inicio_doc is not None else horaInicio
    fin_efectivo = min(horaFin, int(fin_doc)) if fin_doc is not None else horaFin

    for dia in registro["diasDisponibles"]:
        if inicio_efectivo < fin_efectivo:
            docente.registrarDisponibilidad(
                FranjaHoraria(dia, time(inicio_efectivo), time(fin_efectivo))
            )
    return docente
# ----- Fin del patrón Adapter ------------