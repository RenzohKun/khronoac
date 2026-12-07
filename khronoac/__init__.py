"""Paquete principal de Khronoac: planificador de horarios académicos.

Subpaquetes:
- abstraccion: interfaces abstractas (IFranjaHoraria).
- modelos: clases de dominio (Docente, Asignatura, EspacioFisico, ...).
- fabrica_espacios: fábrica de espacios físicos y laboratorios.
- persistencia: lectura/escritura de datos JSON y exportación.
- planificacion: algoritmo, estrategias, builder y observadores de horarios.
- gestion: gestores de docentes, asignaturas y espacios.
- aplicacion: servicio de aplicación que coordina datos y horarios.
- interfaz: ventana Tkinter.
"""
