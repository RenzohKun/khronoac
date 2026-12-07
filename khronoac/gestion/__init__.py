"""Coordinadores de las operaciones de gestión del sistema.

Qué hace:
    Reexporta los gestores de docentes, asignaturas y espacios y los enums con
    los resultados de sus operaciones.

Solo reexporta; la inyección de dependencias y el principio SRP se aplican
dentro de cada gestor.
"""

from .docentes import EstadoGestionDocente, GestorDocentes
from .asignaturas import EstadoGestionAsignatura, GestorAsignaturas
from .espacios import EstadoGestionEspacio, GestorEspacios

__all__ = [
    "EstadoGestionDocente",
    "GestorDocentes",
    "EstadoGestionAsignatura",
    "GestorAsignaturas",
    "EstadoGestionEspacio",
    "GestorEspacios",
]
