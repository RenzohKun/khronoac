"""ServicioKhronoac.py: servicio de aplicación (fachada) de Khronoac.

Qué hace:
    Coordina los casos de uso de datos y horarios entre la persistencia y la
    planificación: carga el estado compartido, valida las solicitudes, genera,
    consulta, invalida y exporta horarios, sin depender de la interfaz
    gráfica.

Cómo lo hace:
    Recibe la persistencia y el servicio de planificación ya creados. Antes de
    generar un horario comprueba que haya asignaturas, recursos y un mínimo
    válido; si algo falla lanza SolicitudHorarioInvalida con un motivo del
    enum MotivoSolicitudHorarioInvalida. Luego delega el cálculo al servicio
    de planificación, guarda el resultado y lo deja en memoria.
    crearServicioKhronoac() arma el servicio con sus dependencias.

Este archivo contiene la implementación de:
    - Patrón estructural Facade: ServicioKhronoac es la única puerta que usa
      el controlador para trabajar con persistencia y planificación.
    - Herencia: SolicitudHorarioInvalida hereda de ValueError y
      MotivoSolicitudHorarioInvalida de str y Enum (herencia múltiple).
    - Inyección de dependencias por constructor: ServicioKhronoac recibe
      persistencia y servicioPlanificacion; crearServicioKhronoac() es la
      función que crea e inyecta esas dependencias.
    - Uso del patrón Strategy: cambiarEstrategia() reenvía la estrategia
      elegida al servicio de planificación.
    - Principios SOLID: SRP (no conoce Tkinter ni formularios) y OCP (la
      estrategia se cambia sin modificar el servicio).
"""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import Any

from khronoac.persistencia import KhronoacPersistenciaDatos
from khronoac.planificacion import ServicioPlanificacionHorario
from khronoac.planificacion.EstrategiaPlanificacion import EstrategiaPlanificacion


class MotivoSolicitudHorarioInvalida(str, Enum):
    SIN_ASIGNATURAS = "sin_asignaturas"
    SIN_RECURSOS = "sin_recursos"
    MINIMO_INVALIDO = "minimo_invalido"


class SolicitudHorarioInvalida(ValueError):
    def __init__(self, motivo: MotivoSolicitudHorarioInvalida) -> None:
        self.motivo = motivo
        super().__init__(motivo.value)


# -------- Facade --------
class ServicioKhronoac:
    def __init__(
        self,
        persistencia: KhronoacPersistenciaDatos,
        servicioPlanificacion: ServicioPlanificacionHorario,
    ) -> None:
        self._persistencia = persistencia
        self._servicioPlanificacion = servicioPlanificacion
        self.datos = persistencia.cargarDatos()

    @property
    def persistencia(self) -> KhronoacPersistenciaDatos:
        return self._persistencia

    def invalidarHorario(self) -> None:
        # El gestor que llama este método persiste después el catálogo y el horario.
        self.datos["ultimoHorario"] = None

    def obtenerHorario(self) -> dict[str, Any] | None:
        return self.datos.get("ultimoHorario")

    def generarHorario(
        self,
        minimo: int,
        idHorario: str = "HOR-001",
        periodo: str = "Periodo actual",
    ) -> dict[str, Any]:
        if not self.datos["asignaturas"]:
            raise SolicitudHorarioInvalida(
                MotivoSolicitudHorarioInvalida.SIN_ASIGNATURAS
            )
        if not self.datos["espacios"] or not self.datos["docentes"]:
            raise SolicitudHorarioInvalida(
                MotivoSolicitudHorarioInvalida.SIN_RECURSOS
            )
        if minimo < 1:
            raise SolicitudHorarioInvalida(
                MotivoSolicitudHorarioInvalida.MINIMO_INVALIDO
            )

        resultado = self._servicioPlanificacion.generarHorarioAcademico(
            self.datos["asignaturas"],
            self.datos["docentes"],
            self.datos["espacios"],
            minimo,
            idHorario.strip() or "HOR-001",
            periodo.strip() or "Periodo actual",
        ).aDiccionario()
        datosActualizados = {**self.datos, "ultimoHorario": resultado}
        self._persistencia.guardarDatos(datosActualizados)
        self.datos["ultimoHorario"] = resultado
        return resultado

    def cambiarEstrategia(self, estrategia: EstrategiaPlanificacion) -> None:
        self._servicioPlanificacion.cambiarEstrategia(estrategia)

    def obtenerHistorialEventos(self) -> list[dict[str, Any]]:
        return self._servicioPlanificacion.historialEventos

    def construirHorarioDocente(self, cedulaDocente: str) -> dict[str, Any] | None:
        horario = self.obtenerHorario()
        if not horario:
            return None
        return self._servicioPlanificacion.construirHorarioDocente(
            horario, cedulaDocente
        )

    def construirHorarioAula(self, codigoAula: str) -> dict[str, Any] | None:
        horario = self.obtenerHorario()
        if not horario:
            return None
        return self._servicioPlanificacion.construirHorarioAula(
            horario, codigoAula
        )

    def exportarHorario(
        self,
        rutaDestino: Path | str | None = None,
        formato: str = "json",
        idHorario: str | None = None,
        periodo: str | None = None,
    ) -> Path | None:
        horario = self.obtenerHorario()
        if not horario or not horario.get("sesiones"):
            return None
        horarioExportar = dict(horario)
        if idHorario and idHorario.strip():
            horarioExportar["identificador"] = idHorario.strip()
        if periodo and periodo.strip():
            horarioExportar["periodo"] = periodo.strip()
        return self._persistencia.guardarHorarioExportado(
            horarioExportar, ruta_destino=rutaDestino, formato=formato
        )


def crearServicioKhronoac(
    directorioDatos: Path,
    dias: tuple[str, ...],
    horaInicio: int,
    horaFin: int,
) -> ServicioKhronoac:
    persistencia = KhronoacPersistenciaDatos(directorioDatos)
    servicioPlanificacion = ServicioPlanificacionHorario(dias, horaInicio, horaFin)
    return ServicioKhronoac(persistencia, servicioPlanificacion)
# ----- Fin del patrón Facade ------------