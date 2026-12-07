"""Subpaquete aplicacion: servicio que coordina datos y horarios.

Qué hace:
    Reexporta ServicioKhronoac, crearServicioKhronoac() y los errores de
    solicitud para que main.py los importe desde khronoac.aplicacion.

Solo reexporta; el patrón Facade y la inyección de dependencias están en
ServicioKhronoac.py.
"""

from .ServicioKhronoac import (
    MotivoSolicitudHorarioInvalida,
    ServicioKhronoac,
    SolicitudHorarioInvalida,
    crearServicioKhronoac,
)

__all__ = [
    "MotivoSolicitudHorarioInvalida",
    "ServicioKhronoac",
    "SolicitudHorarioInvalida",
    "crearServicioKhronoac",
]
