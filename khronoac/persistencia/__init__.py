"""Subpaquete persistencia: lectura, escritura y exportación de datos.

Qué hace:
    Expone KhronoacPersistenciaDatos, la clase que carga y guarda los datos de
    la aplicación en archivos JSON y exporta los horarios.

Solo reexporta la clase; el patrón Singleton está implementado en datos.py.
"""

from .datos import KhronoacPersistenciaDatos

__all__ = ["KhronoacPersistenciaDatos"]
