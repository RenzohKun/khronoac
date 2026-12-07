"""Persona.py: clase base abstracta para las personas del sistema.

Qué hace:
    Reúne los datos comunes de cualquier persona (cédula, nombres, apellidos y
    correo electrónico) y obliga a cada tipo de persona a describirse y a
    informar su carga académica.

Cómo lo hace:
    Guarda los datos en atributos privados (doble guion bajo) expuestos con
    @property (encapsulamiento) y declara obtenerDatos() y
    obtenerCargaAcademica() como métodos abstractos.

Este archivo contiene la implementación de:
    - Clase abstracta: Persona hereda de ABC y no puede instanciarse.
    - Herencia: es la raíz de la jerarquía Persona -> Docente y
      Persona -> Estudiante -> AsistenteDocente.
    - Polimorfismo: obtenerDatos() y obtenerCargaAcademica() se redefinen en
      cada subclase y responden distinto según el objeto real.
    - Principios SOLID: OCP (se agregan nuevos tipos de persona sin modificar
      esta clase) y LSP (cualquier subclase puede usarse donde se espera una
      Persona).
"""

from abc import ABC, abstractmethod


class Persona(ABC):

    def __init__(self, cedula: str, nombres: str, apellidos: str, correoElectronico: str) -> None:
        self.__cedula = cedula
        self.__nombres = nombres
        self.__apellidos = apellidos
        self.__correoElectronico = correoElectronico

    @property
    def cedula(self) -> str:
        return self.__cedula

    @cedula.setter
    def cedula(self, valor: str) -> None:
        self.__cedula = valor

    @property
    def nombres(self) -> str:
        return self.__nombres

    @nombres.setter
    def nombres(self, valor: str) -> None:
        self.__nombres = valor

    @property
    def apellidos(self) -> str:
        return self.__apellidos

    @apellidos.setter
    def apellidos(self, valor: str) -> None:
        self.__apellidos = valor

    @property
    def correoElectronico(self) -> str:
        return self.__correoElectronico

    @correoElectronico.setter
    def correoElectronico(self, valor: str) -> None:
        self.__correoElectronico = valor

    @abstractmethod
    def obtenerDatos(self) -> str:
        pass

    @abstractmethod
    def obtenerCargaAcademica(self) -> str:
        pass
