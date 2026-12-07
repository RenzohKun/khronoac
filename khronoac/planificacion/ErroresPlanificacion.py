"""ErroresPlanificacion.py: excepciones propias de la planificación.

Qué hace:
    Define dos errores para distinguir dos problemas: que los datos o las
    condiciones no permiten planificar (DatosPlanificacionInvalidos) y que los
    datos son válidos pero no se encontró una distribución sin cruces
    (SinPlanificacionDisponible).

Cómo lo hace:
    Cada excepción es una clase que hereda de una excepción estándar de
    Python; main.py las captura por separado para mostrar mensajes distintos.

Este archivo contiene la implementación de:
    - Herencia: DatosPlanificacionInvalidos hereda de ValueError y
      SinPlanificacionDisponible de RuntimeError.
No implementa patrones de diseño ni clases abstractas.
"""

# Los datos o las condiciones no permiten planificar.
class DatosPlanificacionInvalidos(ValueError):
    # Indica que los datos no permiten crear una planificación válida.
    pass


# Los datos pareces válidos, pero el planificador no logra ubicar todas las
# clases sin cruces.
class SinPlanificacionDisponible(RuntimeError):
    # Indica que no se encontró una asignación que respete las restricciones.
    pass

# Se escriben como una clase que hereda de otra excepción porque en Python una
# excepción personalizada se define así.