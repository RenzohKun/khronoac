"""Subpaquete fabrica_espacios: creación de aulas y laboratorios.

Qué hace:
    Expone crearEspacio(), la función que el resto del sistema usa para crear
    espacios físicos a partir de un diccionario de datos.

Es la puerta de entrada al patrón creacional Factory Method implementado en
creadores.py; este archivo solo reexporta la función.
"""

from .creadores import crearEspacio

__all__ = ["crearEspacio"]
