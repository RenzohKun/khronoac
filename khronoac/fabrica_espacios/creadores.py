"""creadores.py: fábrica de espacios físicos (aulas y laboratorios).

Qué hace:
    Crea el objeto de espacio correcto (EspacioFisico o Laboratorio) a partir
    de un diccionario con los datos del formulario o del JSON, según su campo
    "tipo".

Cómo lo hace:
    CreadorEspacio define crear(), que llama al método abstracto
    factoryMethod(). Cada creador concreto (CreadorAula, CreadorLaboratorio)
    implementa factoryMethod() y decide qué clase instanciar. El diccionario
    CREADORES_ESPACIO relaciona cada tipo con su creador y crearEspacio() elige
    el adecuado; si el tipo no existe lanza ValueError.

Este archivo contiene la implementación de:
    - Patrón creacional Factory Method: CreadorEspacio con sus subclases
      CreadorAula y CreadorLaboratorio.
    - Patrón de comportamiento Template Method (en pequeño): crear() fija el
      paso común y deja el paso que varía, factoryMethod(), a las subclases.
    - Clase abstracta: CreadorEspacio (ABC con factoryMethod() abstracto).
    - Herencia: CreadorAula y CreadorLaboratorio heredan de CreadorEspacio.
    - Polimorfismo: crearEspacio() llama a creador.crear() sin saber qué
      creador concreto es; cada uno devuelve un tipo de espacio distinto.
    - Principios SOLID: OCP (un nuevo tipo de espacio se agrega con un nuevo
      creador registrado en CREADORES_ESPACIO, sin cambiar los existentes),
      SRP (crear espacios está separado de usarlos) y DIP (quien llama recibe
      un EspacioFisico y no depende de la clase concreta).
"""

from abc import ABC, abstractmethod
from typing import Any, Mapping

from khronoac.modelos.EspacioFisico import EspacioFisico
from khronoac.modelos.Laboratorio import Laboratorio


class CreadorEspacio(ABC):
    def crear(self, datos: Mapping[str, Any]) -> EspacioFisico:
        return self.factoryMethod(datos)

    @abstractmethod
    def factoryMethod(self, datos: Mapping[str, Any]) -> EspacioFisico:
        """Construye el tipo concreto de espacio."""


class CreadorAula(CreadorEspacio):
    def factoryMethod(self, datos: Mapping[str, Any]) -> EspacioFisico:
        return EspacioFisico(datos["codigoAula"], int(datos["capacidadMaxima"]))


class CreadorLaboratorio(CreadorEspacio):
    def factoryMethod(self, datos: Mapping[str, Any]) -> EspacioFisico:
        return Laboratorio(
            datos["codigoAula"],
            int(datos["capacidadMaxima"]),
            datos.get("equiposEspeciales", ""),
            datos.get("tipoLaboratorio", ""),
        )


CREADORES_ESPACIO: dict[str, CreadorEspacio] = {
    "Aula": CreadorAula(),
    "Laboratorio": CreadorLaboratorio(),
}


def crearEspacio(datos: Mapping[str, Any]) -> EspacioFisico:
    tipo = datos.get("tipo", "Aula")
    try:
        creador = CREADORES_ESPACIO[tipo]
    except KeyError as error:
        raise ValueError(f"Tipo de espacio no compatible: {tipo}") from error
    return creador.crear(datos)
