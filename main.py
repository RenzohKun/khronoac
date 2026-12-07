"""main.py: punto de entrada y controlador principal de Khronoac.

Qué hace:
    Arranca la aplicación de escritorio. Configura la ventana Tk, crea el
    servicio de aplicación y los gestores de docentes, asignaturas y espacios,
    y los conecta con la interfaz gráfica.

Cómo lo hace:
    KhronoacApp hereda de tk.Tk y actúa como controlador: crea y conecta todas
    las piezas, registra en un diccionario de "acciones" los métodos que la
    interfaz llama al pulsar botones y traduce los resultados o errores de los
    servicios (validación, cálculo, consulta y exportación de horarios) en
    mensajes para el usuario. No guarda archivos ni calcula horarios: delega
    esas tareas al servicio de aplicación.

Este archivo contiene la implementación de:
    - Patrón de comportamiento Command (variante con funciones de Python):
      crearAccionesInterfaz() encapsula cada operación como un objeto
      invocable guardado en un diccionario; la interfaz (invocador) lo ejecuta
      sin conocer qué gestor la realiza (receptor).
    - Herencia: KhronoacApp hereda de tk.Tk para ser la ventana principal.
    - Inyección de dependencias: es la raíz de composición. Obtiene el
      servicio con crearServicioKhronoac() y pasa por constructor a cada
      gestor los datos, la persistencia, la interfaz y los callbacks
      (invalidarHorario, refrescarListas); a la interfaz le inyecta el
      diccionario de acciones.
    - Uso del patrón Strategy: cambiarEstrategia() elige en tiempo de ejecución
      EstrategiaBalanceada, EstrategiaMatutina o EstrategiaCompacta.
    - Uso del patrón Facade: toda la lógica pasa por ServicioKhronoac.
    - Principios SOLID: SRP (solo coordina la ventana y traduce resultados a
      mensajes; la lógica vive en gestores y servicios) y DIP (la interfaz
      depende de acciones abstractas, no de los gestores concretos).
"""

from __future__ import annotations
import tkinter as tk
from pathlib import Path
from typing import Any

from khronoac.aplicacion import (
    MotivoSolicitudHorarioInvalida,
    SolicitudHorarioInvalida,
    crearServicioKhronoac,
)
from khronoac.gestion import GestorAsignaturas, GestorDocentes, GestorEspacios
from khronoac.interfaz import KhronoacInterfaz
from khronoac.planificacion import DatosPlanificacionInvalidos, SinPlanificacionDisponible
from khronoac.planificacion.EstrategiaPlanificacion import (
    EstrategiaBalanceada,
    EstrategiaCompacta,
    EstrategiaMatutina,
)


DIAS       = ("Lunes", "Martes", "Miércoles", "Jueves", "Viernes")
HORA_INICIO = 7
HORA_FIN    = 20

RAIZ_PROYECTO   = Path(__file__).resolve().parent
DIRECTORIO_DATOS = RAIZ_PROYECTO / "datos"
ICONO           = RAIZ_PROYECTO / "assets" / "khronoac_icon.ico"


class KhronoacApp(tk.Tk):
    # Controlador principal que organiza la ventana y enlaza vistas y gestores. 

    def __init__(self) -> None:
        super().__init__()

        self.title("Khronoac — Planificador de Horarios Académicos")
        self.geometry("1200x780")
        self.minsize(960, 640)
        self.configure(bg="#0f1623")

        try:
            self.iconbitmap(str(ICONO))
        except Exception:
            pass

       
        self.servicioAplicacion = crearServicioKhronoac(
            DIRECTORIO_DATOS, DIAS, HORA_INICIO, HORA_FIN
        )
        self.datos = self.servicioAplicacion.datos

        self.interfaz = KhronoacInterfaz(self, {}, DIAS)
        self.gestorDocentes = GestorDocentes(
            self.datos,
            self.servicioAplicacion.persistencia,
            self.interfaz,
            self.servicioAplicacion.invalidarHorario,
            self.refrescarListas,
        )
        self.gestorAsignaturas = GestorAsignaturas(
            self.datos,
            self.servicioAplicacion.persistencia,
            obtenerDocente=self.gestorDocentes.obtener,
            interfaz=self.interfaz,
            invalidarPlan=self.servicioAplicacion.invalidarHorario,
            refrescarListas=self.refrescarListas,
        )
        self.gestorEspacios = GestorEspacios(
            self.datos,
            self.servicioAplicacion.persistencia,
            interfaz=self.interfaz,
            invalidarPlan=self.servicioAplicacion.invalidarHorario,
            refrescarListas=self.refrescarListas,
        )
        self.interfaz.acciones.update(self.crearAccionesInterfaz())
        self.interfaz.construir()
        self.refrescarListas()

    def crearAccionesInterfaz(self) -> dict[str, Any]:
        # Mapa de callbacks que la interfaz puede invocar.
        return {
            "guardarDocente":      self.gestorDocentes.guardarDesdeInterfaz,
            "limpiarDocente":      self.gestorDocentes.limpiarDesdeInterfaz,
            "eliminarDocente":     self.gestorDocentes.eliminarDesdeInterfaz,
            "seleccionarDocente":  self.gestorDocentes.seleccionarDesdeInterfaz,
            "guardarAsignatura":   self.gestorAsignaturas.guardarDesdeInterfaz,
            "limpiarAsignatura":   self.gestorAsignaturas.limpiarDesdeInterfaz,
            "eliminarAsignatura":  self.gestorAsignaturas.eliminarDesdeInterfaz,
            "seleccionarAsignatura": self.gestorAsignaturas.seleccionarDesdeInterfaz,
            "guardarEspacio":      self.gestorEspacios.guardarDesdeInterfaz,
            "limpiarEspacio":      self.gestorEspacios.limpiarDesdeInterfaz,
            "eliminarEspacio":     self.gestorEspacios.eliminarDesdeInterfaz,
            "seleccionarEspacio":  self.gestorEspacios.seleccionarDesdeInterfaz,
            "generarHorario":      self.generarHorario,
            "construirHorarioDocente": self.construirHorarioDocente,
            "construirHorarioAula": self.construirHorarioAula,
            "exportarHorario":     self.exportarHorario,
            "exportarHorarioArchivo": self.exportarHorarioArchivo,
            "cambiarEstrategia":   self.cambiarEstrategia,
            "obtenerHistorial":    self.servicioAplicacion.obtenerHistorialEventos,
        }

    def refrescarListas(self) -> None:
        self.interfaz.actualizarListas(
            self.datos["docentes"],
            self.datos["asignaturas"],
            self.datos["espacios"],
        )
        self.mostrarPlanGuardado()

    # Coordina la solicitud gráfica con los servicios de planificación y datos.
    def generarHorario(self) -> None:
        try:
            minimo = int(self.interfaz.leerMinimoParalelo())
        except ValueError:
            self.interfaz.mostrarAviso(
                "Mínimo inválido",
                "El mínimo por paralelo debe ser un entero mayor que cero.",
            )
            return

        id_horario = getattr(self.interfaz, "horario_id_var", tk.StringVar(value="HOR-001")).get()
        periodo = getattr(self.interfaz, "horario_periodo_var", tk.StringVar(value="Periodo actual")).get()

        try:
            plan = self.servicioAplicacion.generarHorario(minimo, id_horario, periodo)
        except SolicitudHorarioInvalida as error:
            mensajes = {
                MotivoSolicitudHorarioInvalida.SIN_ASIGNATURAS: (
                    "Faltan asignaturas",
                    "Registra al menos una asignatura antes de generar el horario.",
                ),
                MotivoSolicitudHorarioInvalida.SIN_RECURSOS: (
                    "Faltan recursos",
                    "Registra al menos un docente y un espacio físico.",
                ),
                MotivoSolicitudHorarioInvalida.MINIMO_INVALIDO: (
                    "Mínimo inválido",
                    "El mínimo por paralelo debe ser un entero mayor que cero.",
                ),
            }
            self.interfaz.mostrarAviso(*mensajes[error.motivo])
            return
        except DatosPlanificacionInvalidos as error:
            mensaje_detalle = "\n".join(
                f"• {problema}" for problema in str(error).splitlines()
            )
            self.interfaz.mostrarError(
                "No se puede generar el horario",
                f"Corrige los siguientes inconvenientes:\n\n{mensaje_detalle}",
            )
            self.interfaz.mostrarEstadoHorario(
                "No se generó el horario: hay recursos o paralelos que no cumplen las restricciones."
            )
            return
        except SinPlanificacionDisponible as error:
            self.interfaz.mostrarError("No se encontró una planificación", str(error))
            self.interfaz.mostrarEstadoHorario(
                "No se encontró una planificación que satisfaga todas las restricciones."
            )
            return
        except OSError as error:
            self.interfaz.mostrarError(
                "No se pudo guardar el horario", f"No se guardó la planificación: {error}"
            )
            return

        self.mostrarPlanGuardado()
        self.interfaz.mostrarEstadoHorario(
            f"Horario generado: {len(plan['paralelos'])} paralelos, {len(plan['sesiones'])}"
            " bloques de clase. Demanda distribuida entre"
            f" {minimo} y la capacidad de cada aula."
        )

    def cambiarEstrategia(self, nombre: str) -> None:
        mapa = {
            "Balanceada": EstrategiaBalanceada,
            "Matutina": EstrategiaMatutina,
            "Compacta": EstrategiaCompacta,
        }
        clase = mapa.get(nombre, EstrategiaBalanceada)
        self.servicioAplicacion.cambiarEstrategia(clase())
        self.interfaz.mostrarEstadoHorario(f"Estrategia activa: {nombre}")

    def mostrarPlanGuardado(self) -> None:
        self.interfaz.mostrarHorario(
            self.servicioAplicacion.obtenerHorario(), self.datos["docentes"]
        )

    # Delega la vista docente al servicio de aplicación.
    def construirHorarioDocente(self, cedulaDocente: str) -> dict[str, Any] | None:
        return self.servicioAplicacion.construirHorarioDocente(cedulaDocente)

    # Delega la vista por aula al servicio de aplicación.
    def construirHorarioAula(self, codigoAula: str) -> dict[str, Any] | None:
        return self.servicioAplicacion.construirHorarioAula(codigoAula)

    def exportarHorario(self) -> None:
        try:
            archivo = self.servicioAplicacion.exportarHorario()
        except OSError as error:
            self.interfaz.mostrarError(
                "No se pudo exportar el horario", f"No se guardó el archivo: {error}"
            )
            return
        if archivo is None:
            self.interfaz.mostrarInformacion(
                "Sin horario", "Genera un horario antes de exportarlo."
            )
            return
        self.interfaz.mostrarInformacion(
            "Horario exportado", f"Se guardó el horario en:\n{archivo}"
        )

    def exportarHorarioArchivo(self, ruta: str, formato: str) -> None:
        id_horario = getattr(self.interfaz, "horario_id_var", tk.StringVar(value="HOR-001")).get()
        periodo = getattr(self.interfaz, "horario_periodo_var", tk.StringVar(value="Periodo actual")).get()
        try:
            archivo = self.servicioAplicacion.exportarHorario(
                ruta, formato, idHorario=id_horario, periodo=periodo
            )
        except OSError as error:
            self.interfaz.mostrarError(
                "No se pudo exportar el horario", f"No se guardó el archivo: {error}"
            )
            return
        if archivo is None:
            self.interfaz.mostrarInformacion(
                "Sin horario", "Genera un horario antes de exportarlo."
            )
            return
        self.interfaz.mostrarInformacion(
            "Horario exportado", f"Se guardó el horario en:\n{archivo}"
        )


if __name__ == "__main__":
    KhronoacApp().mainloop()