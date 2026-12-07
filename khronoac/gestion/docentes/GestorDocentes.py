"""GestorDocentes.py: gestión del catálogo de docentes.

Qué hace:
    Agrega, edita, selecciona y elimina docentes; valida sus datos y su
    disponibilidad (días y horas, o franjas específicas), evita cédulas
    duplicadas y no permite borrar un docente que tiene asignaturas
    asignadas.

Cómo lo hace:
    Separa las reglas del catálogo (guardar(), eliminar(), obtener(),
    estaAsignado()), que devuelven un valor del enum EstadoGestionDocente, de
    la coordinación con el formulario (métodos ...DesdeInterfaz()), que leen
    la interfaz y muestran el aviso que corresponde a ese estado. Si la cédula
    de un docente cambia, la actualiza también en las asignaturas. Cada cambio
    invalida el último horario y se guarda con la persistencia.

Este archivo contiene la implementación de:
    - Inyección de dependencias por constructor: recibe los datos, la
      persistencia, la interfaz y los callbacks invalidar_plan y
      refrescar_listas en lugar de crearlos.
    - Herencia: EstadoGestionDocente hereda de str y Enum.
    - Principios SOLID: SRP (reglas del catálogo separadas de la
      presentación) y DIP (la interfaz se recibe como cualquier objeto con los
      métodos necesarios y las acciones como funciones, así que el gestor no
      depende de Tkinter).
"""

from __future__ import annotations

from enum import Enum
from typing import Any, Callable, Mapping

from khronoac.persistencia import KhronoacPersistenciaDatos


class EstadoGestionDocente(str, Enum):
    # Resultado de una operación del catálogo de docentes.

    GUARDADO = "guardado"
    ELIMINADO = "eliminado"
    DATOS_INCOMPLETOS = "datos_incompletos"
    DISPONIBILIDAD_REQUERIDA = "disponibilidad_requerida"
    HORARIO_INVALIDO = "horario_invalido"
    CEDULA_DUPLICADA = "cedula_duplicada"
    NO_ENCONTRADO = "no_encontrado"
    DOCENTE_ASIGNADO = "docente_asignado"


class GestorDocentes:
    # Coordina altas, ediciones y bajas del catálogo persistido de docentes.

    def __init__(
        self,
        datos: dict[str, Any],
        persistencia: KhronoacPersistenciaDatos,
        interfaz: Any | None = None,
        invalidar_plan: Callable[[], None] | None = None,
        refrescar_listas: Callable[[], None] | None = None,
    ) -> None:
        self._datos = datos
        self._persistencia = persistencia
        self._interfaz = interfaz
        self._invalidar_plan = invalidar_plan or (lambda: None)
        self._refrescar_listas = refrescar_listas or (lambda: None)
        self._cedula_editando: str | None = None

    def guardarDesdeInterfaz(self) -> None:
        interfaz = self._interfazRequerida()
        formulario = interfaz.leerFormularioDocente()
        resultado = self.guardar(formulario, self._cedula_editando)

        if resultado is EstadoGestionDocente.DATOS_INCOMPLETOS:
            interfaz.mostrarAviso(
                "Datos incompletos",
                "Cédula, nombres y apellidos son obligatorios.",
            )
            return
        if resultado is EstadoGestionDocente.DISPONIBILIDAD_REQUERIDA:
            interfaz.mostrarAviso(
                "Disponibilidad requerida",
                "Selecciona al menos un día disponible.",
            )
            return
        if resultado is EstadoGestionDocente.HORARIO_INVALIDO:
            interfaz.mostrarAviso(
                "Horario inválido",
                "La hora de inicio de disponibilidad debe ser menor que la hora de fin.",
            )
            return
        if resultado is EstadoGestionDocente.CEDULA_DUPLICADA:
            interfaz.mostrarAviso(
                "Identificador duplicado",
                "Ya existe otro docente con esa cédula.",
            )
            return
        if resultado is EstadoGestionDocente.NO_ENCONTRADO:
            interfaz.mostrarError(
                "Error",
                "No se encontró el docente que intentas editar.",
            )
            return

        self._invalidar_plan()
        self.limpiarDesdeInterfaz()
        self._refrescar_listas()
        interfaz.mostrarInformacion("Éxito", "Docente guardado correctamente.")

    def seleccionarDesdeInterfaz(self, cedula: str) -> None:
        docente = self.obtener(cedula)
        if docente is None:
            return
        self._cedula_editando = docente["cedula"]
        self._interfazRequerida().cargarDocente(docente)

    def limpiarDesdeInterfaz(self) -> None:
        self._cedula_editando = None
        self._interfazRequerida().limpiarDocente()

    def eliminarDesdeInterfaz(self) -> None:
        interfaz = self._interfazRequerida()
        cedula = interfaz.docenteSeleccionado()
        if cedula is None:
            return

        if self.estaAsignado(cedula):
            interfaz.mostrarAviso(
                "Docente asignado",
                "Reasigna o elimina las asignaturas de este docente antes de eliminarlo.",
            )
            return

        if not interfaz.confirmar(
            "Confirmar", "¿Eliminar el docente seleccionado?"
        ):
            return

        resultado = self.eliminar(cedula)
        if resultado is EstadoGestionDocente.DOCENTE_ASIGNADO:
            interfaz.mostrarAviso(
                "Docente asignado",
                "Reasigna o elimina las asignaturas de este docente antes de eliminarlo.",
            )
            return
        if resultado is EstadoGestionDocente.ELIMINADO:
            return

        self._invalidar_plan()
        self.limpiarDesdeInterfaz()
        self._refrescar_listas()

    def _interfazRequerida(self) -> Any:
        if self._interfaz is None:
            raise RuntimeError(
                "Esta operación requiere una interfaz de Khronoac conectada."
            )
        return self._interfaz

    def obtener(self, cedula: str) -> dict[str, Any] | None:
        return next(
            (
                docente
                for docente in self._datos["docentes"]
                if docente["cedula"] == cedula
            ),
            None,
        )

    def estaAsignado(self, cedula: str) -> bool:
        return any(
            asignatura["docenteCedula"] == cedula
            or cedula in (asignatura.get("docentesPorParalelo") or {}).values()
            for asignatura in self._datos["asignaturas"]
        )

    def guardar(
        self,
        formulario: Mapping[str, Any],
        cedula_anterior: str | None = None,
    ) -> EstadoGestionDocente:
        cedula = formulario["cedula"].strip()
        nombres = formulario["nombres"].strip()
        apellidos = formulario["apellidos"].strip()

        if not all((cedula, nombres, apellidos)):
            return EstadoGestionDocente.DATOS_INCOMPLETOS

        dias = list(formulario.get("diasDisponibles") or [])
        franjas_raw = formulario.get("franjasDisponibles") or []
        if not dias and not franjas_raw:
            return EstadoGestionDocente.DISPONIBILIDAD_REQUERIDA

        hora_inicio_raw = formulario.get("horaInicioDisponibilidad")
        hora_fin_raw = formulario.get("horaFinDisponibilidad")
        hora_inicio: int | None = None
        hora_fin: int | None = None

        if hora_inicio_raw is not None or hora_fin_raw is not None:
            try:
                hora_inicio = int(hora_inicio_raw) if hora_inicio_raw not in (None, "") else 7
                hora_fin = int(hora_fin_raw) if hora_fin_raw not in (None, "") else 20
            except (TypeError, ValueError):
                return EstadoGestionDocente.HORARIO_INVALIDO
            if not (0 <= hora_inicio < hora_fin <= 24):
                return EstadoGestionDocente.HORARIO_INVALIDO

        franjas_limpias: list[dict[str, Any]] = []
        for item in franjas_raw:
            try:
                dia_item = str(item["dia"]).strip()
                ini_item = int(item["horaInicio"])
                fin_item = int(item["horaFin"])
            except (KeyError, TypeError, ValueError):
                return EstadoGestionDocente.HORARIO_INVALIDO
            if not dia_item or not (0 <= ini_item < fin_item <= 24):
                return EstadoGestionDocente.HORARIO_INVALIDO
            franjas_limpias.append({
                "dia": dia_item,
                "horaInicio": ini_item,
                "horaFin": fin_item,
            })

        if franjas_limpias and not dias:
            dias = list(dict.fromkeys(item["dia"] for item in franjas_limpias))

        docentes = self._datos["docentes"]
        indice_anterior = self._indicePorCedula(docentes, cedula_anterior)
        if cedula_anterior is not None and indice_anterior is None:
            return EstadoGestionDocente.NO_ENCONTRADO

        indice_nuevo = self._indicePorCedula(docentes, cedula)
        if indice_nuevo is not None and cedula != cedula_anterior:
            return EstadoGestionDocente.CEDULA_DUPLICADA

        docente: dict[str, Any] = {
            "cedula": cedula,
            "nombres": nombres,
            "apellidos": apellidos,
            "correoElectronico": formulario["correoElectronico"].strip(),
            "tituloAcademico": formulario["tituloAcademico"].strip(),
            "diasDisponibles": dias,
        }
        if hora_inicio is not None and hora_fin is not None:
            docente["horaInicioDisponibilidad"] = hora_inicio
            docente["horaFinDisponibilidad"] = hora_fin
        if franjas_limpias:
            docente["franjasDisponibles"] = franjas_limpias

        if cedula_anterior is None:
            docentes.append(docente)
        else:
            docentes[indice_anterior] = docente
            if cedula != cedula_anterior:
                for asignatura in self._datos["asignaturas"]:
                    if asignatura["docenteCedula"] == cedula_anterior:
                        asignatura["docenteCedula"] = cedula
                    por_paralelo = asignatura.get("docentesPorParalelo")
                    if isinstance(por_paralelo, dict):
                        for par, ced in list(por_paralelo.items()):
                            if ced == cedula_anterior:
                                por_paralelo[par] = cedula

        self._guardarCambios()
        return EstadoGestionDocente.GUARDADO

    def eliminar(self, cedula: str) -> EstadoGestionDocente:
        if self.estaAsignado(cedula):
            return EstadoGestionDocente.DOCENTE_ASIGNADO

        indice = self._indicePorCedula(self._datos["docentes"], cedula)
        if indice is None:
            return EstadoGestionDocente.NO_ENCONTRADO

        del self._datos["docentes"][indice]
        self._guardarCambios()
        return EstadoGestionDocente.ELIMINADO

    def _guardarCambios(self) -> None:
        self._datos["ultimoHorario"] = None
        self._persistencia.guardarDatos(self._datos)

    @staticmethod
    def _indicePorCedula(
        docentes: list[dict[str, Any]], cedula: str | None
    ) -> int | None:
        if cedula is None:
            return None
        return next(
            (
                indice
                for indice, docente in enumerate(docentes)
                if docente["cedula"] == cedula
            ),
            None,
        )