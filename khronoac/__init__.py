"""Paquete principal de Khronoac: planificador de horarios académicos.

Qué hace:
    Marca la carpeta khronoac/ como paquete de Python y describe sus
    subpaquetes. No ejecuta código.

Subpaquetes:
- abstraccion: interfaces abstractas (IFranjaHoraria).
- modelos: clases de dominio (Docente, Asignatura, EspacioFisico, ...).
- fabrica_espacios: fábrica de espacios físicos y laboratorios.
- persistencia: lectura/escritura de datos JSON y exportación.
- planificacion: algoritmo, estrategias, builder y observadores de horarios.
- gestion: gestores de docentes, asignaturas y espacios.
- aplicacion: servicio de aplicación que coordina datos y horarios.
- interfaz: ventana Tkinter.

Este archivo no implementa patrones de diseño ni conceptos de POO; solo
organiza el código por capas (separación de responsabilidades).
"""
