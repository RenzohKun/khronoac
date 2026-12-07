"""Subpaquete gestion.asignaturas: gestión del catálogo de asignaturas.

Qué hace:
    Reexporta GestorAsignaturas y EstadoGestionAsignatura, el enum con los
    estados que devuelven sus operaciones.

No contiene lógica, patrones de diseño ni conceptos de POO propios.
"""

from .GestorAsignaturas import EstadoGestionAsignatura, GestorAsignaturas

__all__ = ["EstadoGestionAsignatura", "GestorAsignaturas"]
