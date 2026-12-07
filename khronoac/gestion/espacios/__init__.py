"""Subpaquete gestion.espacios: gestión del catálogo de aulas y laboratorios.

Qué hace:
    Reexporta GestorEspacios y EstadoGestionEspacio, el enum con los
    estados que devuelven sus operaciones.

No contiene lógica, patrones de diseño ni conceptos de POO propios.
"""

from .GestorEspacios import EstadoGestionEspacio, GestorEspacios

__all__ = ["EstadoGestionEspacio", "GestorEspacios"]
