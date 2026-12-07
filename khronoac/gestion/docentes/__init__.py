"""Subpaquete gestion.docentes: gestión del catálogo de docentes.

Qué hace:
    Reexporta GestorDocentes y EstadoGestionDocente, el enum con los
    estados que devuelven sus operaciones.

No contiene lógica, patrones de diseño ni conceptos de POO propios.
"""

from .GestorDocentes import EstadoGestionDocente, GestorDocentes

__all__ = ["EstadoGestionDocente", "GestorDocentes"]
