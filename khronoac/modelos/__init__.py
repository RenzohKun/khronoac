"""Paquete de modelos de dominio para Khronoac.

Qué hace:
    Convierte la carpeta 'modelos' en un paquete de Python y reexporta sus
    clases (Persona, Estudiante, Docente, ...) para poder importarlas de forma
    directa, por ejemplo: from khronoac.modelos import Docente.

Cómo lo hace:
    Importa cada clase desde su módulo y la declara en __all__.

Este archivo no implementa patrones de diseño ni conceptos de POO por sí
mismo; solo centraliza las exportaciones (cada módulo importado documenta los
suyos).
"""

from .Persona import Persona
from .Estudiante import Estudiante
from .Docente import Docente
from .AsistenteDocente import AsistenteDocente
from .Asignatura import Asignatura
from .EspacioFisico import EspacioFisico
from .Laboratorio import Laboratorio
from .FranjaHoraria import FranjaHoraria
from .Horario import Horario
from .Paralelo import Paralelo

__all__ = [
    "Persona",
    "Estudiante",
    "Docente",
    "AsistenteDocente",
    "Asignatura",
    "EspacioFisico",
    "Laboratorio",
    "FranjaHoraria",
    "Horario",
    "Paralelo",
]