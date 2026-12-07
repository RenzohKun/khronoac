"""IFranjaHoraria.py: interfaz abstracta de una franja horaria.

Qué hace:
    Define el contrato que debe cumplir cualquier franja horaria del sistema:
    tener un día, una hora de inicio y una hora de fin, y saber si se solapa
    con otra franja.

Cómo lo hace:
    Declara una clase que hereda de ABC con propiedades y un método marcados
    con @abstractmethod. No se puede instanciar directamente; las clases
    concretas (FranjaHoraria) están obligadas a implementar todo el contrato.

Este archivo contiene la implementación de:
    - Clase abstracta (interfaz): IFranjaHoraria, con ABC y @abstractmethod.
    - Herencia: IFranjaHoraria hereda de ABC y FranjaHoraria hereda de ella.
    - Polimorfismo: Horario guarda y compara franjas a través de este tipo,
      así que acepta cualquier implementación; verificarSolapamiento() se
      ejecuta en la clase concreta.
    - Principios SOLID: DIP (Horario depende de esta abstracción y no de
      FranjaHoraria) e ISP (la interfaz solo tiene lo que necesitan quienes
      la usan).
"""

from abc import ABC, abstractmethod
from datetime import time


class IFranjaHoraria(ABC):
    """Abstracción de una franja horaria.

    Principio DIP: los módulos de alto nivel (Horario) y los de bajo nivel
    (FranjaHoraria concreta) dependen de esta interfaz, no entre sí.
    """

    @property
    @abstractmethod
    def diaSemana(self) -> str:
        """Día de la semana al que pertenece la franja."""
        ...

    @property
    @abstractmethod
    def horaInicio(self) -> time:
        """Hora de inicio de la franja."""
        ...

    @property
    @abstractmethod
    def horaFin(self) -> time:
        """Hora de fin de la franja."""
        ...

    @abstractmethod
    def verificarSolapamiento(self, otraFranja: "IFranjaHoraria") -> bool:
        """Retorna True si esta franja se solapa con otraFranja."""
        ...

