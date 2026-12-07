"""GestorAsignaturas.py: gestión del catálogo de asignaturas.

Qué hace:
    Agrega, edita y elimina asignaturas; valida horas y demanda estimada (o la
    calcula sumando estudiantes regulares, repetidores y adelantados); evita
    nombres duplicados y permite asignar un docente distinto a cada paralelo.

Cómo lo hace:
    Las reglas (guardar(), eliminar(), asignarDocenteParalelo()) devuelven un
    valor de EstadoGestionAsignatura y los métodos ...DesdeInterfaz()
    traducen ese estado a avisos. Usa la clase de dominio Asignatura para
    normalizar los datos antes de guardarlos. Cada cambio invalida el horario
    y se persiste.

Este archivo contiene la implementación de:
    - Inyección de dependencias por constructor: recibe datos, persistencia,
      interfaz, los callbacks invalidarPlan y refrescarListas, y la función
      obtenerDocente para consultar docentes.
    - Herencia: EstadoGestionAsignatura hereda de str y Enum.
    - Principios SOLID: SRP (reglas separadas de la presentación) y DIP
      (depende de una función obtenerDocente y no de la clase GestorDocentes).
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Callable, Mapping

from khronoac.modelos.Asignatura import Asignatura
from khronoac.persistencia import KhronoacPersistenciaDatos


class EstadoGestionAsignatura(str, Enum):
    GUARDADO = "guardado"
    ELIMINADO = "eliminado"
    VALORES_INVALIDOS = "valores_invalidos"
    DATOS_INCOMPLETOS = "datos_incompletos"
    NOMBRE_DUPLICADO = "nombre_duplicado"
    NO_ENCONTRADO = "no_encontrado"


class GestorAsignaturas:
    """Separa las operaciones del catálogo de la coordinación de formularios."""

    def __init__(
        self,
        datos: dict[str, Any],
        persistencia: KhronoacPersistenciaDatos,
        obtenerDocente: Callable[[str], dict[str, Any] | None],
        interfaz: Any | None = None,
        invalidarPlan: Callable[[], None] | None = None,
        refrescarListas: Callable[[], None] | None = None,
    ) -> None:
        self._datos = datos
        self._persistencia = persistencia
        self._obtenerDocente = obtenerDocente
        self._interfaz = interfaz
        self._invalidarPlan = invalidarPlan or (lambda: None)
        self._refrescarListas = refrescarListas or (lambda: None)
        self._nombreEditando: str | None = None

    def guardarDesdeInterfaz(self) -> None:
        interfaz = self._interfazRequerida()
        formulario = interfaz.leerFormularioAsignatura()
        resultado = self.guardar(formulario, self._nombreEditando)

        if resultado is EstadoGestionAsignatura.VALORES_INVALIDOS:
            interfaz.mostrarAviso(
                "Revisa los valores",
                "Las horas semanales y la demanda deben ser enteros mayores que cero (y los desgloses ≥ 0).",
            )
            return
        if resultado is EstadoGestionAsignatura.DATOS_INCOMPLETOS:
            interfaz.mostrarAviso(
                "Datos incompletos",
                "Escribe el nombre y selecciona un docente registrado.",
            )
            return
        if resultado is EstadoGestionAsignatura.NOMBRE_DUPLICADO:
            interfaz.mostrarAviso(
                "Asignatura duplicada", "Ya existe otra asignatura con ese nombre."
            )
            return

        self.limpiarDesdeInterfaz()
        self._refrescarListas()

    def seleccionarDesdeInterfaz(self, nombre: str) -> None:
        asignatura = self.obtener(nombre)
        if asignatura is None:
            return
        self._nombreEditando = asignatura["nombreAsignatura"]
        docente = self._obtenerDocente(asignatura["docenteCedula"])
        self._interfazRequerida().cargarAsignatura(asignatura, docente)

    def limpiarDesdeInterfaz(self) -> None:
        self._nombreEditando = None
        self._interfazRequerida().limpiarAsignatura()

    def eliminarDesdeInterfaz(self) -> None:
        interfaz = self._interfazRequerida()
        nombre = interfaz.asignaturaSeleccionada()
        if nombre is None:
            return
        if not interfaz.confirmar(
            "Confirmar", "¿Eliminar la asignatura seleccionada?"
        ):
            return

        resultado = self.eliminar(nombre)
        if resultado is not EstadoGestionAsignatura.ELIMINADO:
            return

        self.limpiarDesdeInterfaz()
        self._refrescarListas()

    def _interfazRequerida(self) -> Any:
        if self._interfaz is None:
            raise RuntimeError(
                "Esta operación requiere una interfaz de Khronoac conectada."
            )
        return self._interfaz

    def obtener(self, nombre: str) -> dict[str, Any] | None:
        return next(
            (
                asignatura
                for asignatura in self._datos["asignaturas"]
                if asignatura["nombreAsignatura"] == nombre
            ),
            None,
        )

    @staticmethod
    def estimarDemanda(
        regulares: int, repetidores: int = 0, adelantados: int = 0
    ) -> int:
        if regulares < 0 or repetidores < 0 or adelantados < 0:
            raise ValueError("Los componentes de demanda no pueden ser negativos.")
        return regulares + repetidores + adelantados

    def guardar(
        self,
        datosAsignatura: Mapping[str, Any],
        nombreAnterior: str | None = None,
    ) -> EstadoGestionAsignatura:
        nombre = datosAsignatura["nombreAsignatura"].strip()

        try:
            horas = int(datosAsignatura["horasRequeridas"])
            tiene_desglose = any(
                str(datosAsignatura.get(k, "")).strip() != ""
                for k in ("estudiantesRegulares", "estudiantesRepetidores", "estudiantesAdelantados")
            )
            if tiene_desglose:
                regulares = int(str(datosAsignatura.get("estudiantesRegulares") or 0).strip())
                repetidores = int(str(datosAsignatura.get("estudiantesRepetidores") or 0).strip())
                adelantados = int(str(datosAsignatura.get("estudiantesAdelantados") or 0).strip())
                demanda = self.estimarDemanda(regulares, repetidores, adelantados)
            else:
                regulares = 0
                repetidores = 0
                adelantados = 0
                demanda = int(datosAsignatura["demandaEstimada"])

            if horas < 1 or demanda < 1:
                raise ValueError
        except (ValueError, TypeError):
            return EstadoGestionAsignatura.VALORES_INVALIDOS

        cedulaDocente = datosAsignatura["docenteCedula"]
        if not nombre or not cedulaDocente:
            return EstadoGestionAsignatura.DATOS_INCOMPLETOS

        docentesPorParalelo: dict[str, str] = {}
        rawPorParalelo = datosAsignatura.get("docentesPorParalelo") or {}
        if isinstance(rawPorParalelo, Mapping):
            for paralelo, cedula in rawPorParalelo.items():
                paraleloLimpio = str(paralelo).strip().upper()
                cedulaLimpia = str(cedula).strip()
                if paraleloLimpio and cedulaLimpia:
                    if self._obtenerDocente(cedulaLimpia) is None:
                        return EstadoGestionAsignatura.DATOS_INCOMPLETOS
                    docentesPorParalelo[paraleloLimpio] = cedulaLimpia

        asignatura = Asignatura(nombre, horas, datosAsignatura["requiereLaboratorio"])
        registro: dict[str, Any] = {
            "nombreAsignatura": asignatura.nombreAsignatura,
            "horasRequeridas": asignatura.obtenerHorasTotales(),
            "requiereLaboratorio": asignatura.requiereLaboratorio(),
            "demandaEstimada": demanda,
            "docenteCedula": cedulaDocente,
            "docentesPorParalelo": docentesPorParalelo,
        }
        if tiene_desglose:
            registro["estudiantesRegulares"] = regulares
            registro["estudiantesRepetidores"] = repetidores
            registro["estudiantesAdelantados"] = adelantados

        asignaturas = self._datos["asignaturas"]
        claveAnterior = nombreAnterior or nombre
        existente = self._indicePorNombre(asignaturas, claveAnterior)
        duplicada = any(
            item["nombreAsignatura"].casefold() == nombre.casefold()
            and item["nombreAsignatura"] != claveAnterior
            for item in asignaturas
        )
        if duplicada:
            return EstadoGestionAsignatura.NOMBRE_DUPLICADO

        if existente is None:
            asignaturas.append(registro)
        else:
            asignaturas[existente] = registro

        self._guardarCambios()
        return EstadoGestionAsignatura.GUARDADO

    def eliminar(self, nombre: str) -> EstadoGestionAsignatura:
        if self.obtener(nombre) is None:
            return EstadoGestionAsignatura.NO_ENCONTRADO

        self._datos["asignaturas"] = [
            asignatura for asignatura in self._datos["asignaturas"]
            if asignatura["nombreAsignatura"] != nombre
        ]
        self._guardarCambios()
        return EstadoGestionAsignatura.ELIMINADO

    def _guardarCambios(self) -> None:
        self._datos["ultimoHorario"] = None
        self._invalidarPlan()
        self._persistencia.guardarDatos(self._datos)

    @staticmethod
    def _indicePorNombre(
        asignaturas: list[dict[str, Any]], nombre: str
    ) -> int | None:
        return next(
            (
                indice
                for indice, asignatura in enumerate(asignaturas)
                if asignatura["nombreAsignatura"] == nombre
            ),
            None,
        )

    def asignarDocenteParalelo(
        self, nombreAsignatura: str, paralelo: str, cedulaDocente: str
    ) -> EstadoGestionAsignatura:
        asignatura = self.obtener(nombreAsignatura)
        if asignatura is None:
            return EstadoGestionAsignatura.NO_ENCONTRADO

        paraleloLimpio = paralelo.strip().upper()
        cedulaLimpia = cedulaDocente.strip()
        if not paraleloLimpio or not cedulaLimpia or self._obtenerDocente(cedulaLimpia) is None:
            return EstadoGestionAsignatura.DATOS_INCOMPLETOS

        porParalelo = dict(asignatura.get("docentesPorParalelo") or {})
        porParalelo[paraleloLimpio] = cedulaLimpia
        asignatura["docentesPorParalelo"] = porParalelo

        self._guardarCambios()
        return EstadoGestionAsignatura.GUARDADO

    def obtenerDocenteDeParalelo(self, asignatura: Mapping[str, Any], paralelo: str) -> str:
        porParalelo = asignatura.get("docentesPorParalelo") or {}
        paraleloLimpio = paralelo.strip().upper()
        return str(porParalelo.get(paraleloLimpio) or asignatura.get("docenteCedula", ""))