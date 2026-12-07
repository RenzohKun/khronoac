"""ventana.py: interfaz gráfica (vista) de Khronoac con Tkinter.

Qué hace:
    Construye la ventana: estilos, menú de secciones, formularios y tablas de
    docentes, asignaturas y espacios, la vista del horario (cuadrícula por
    paralelo, docente o aula), la ventana de estudiantes por curso y la del
    historial de eventos. También lee los formularios y muestra avisos.

Cómo lo hace:
    KhronoacInterfaz recibe del controlador un diccionario de acciones
    (callbacks) y lo conecta a los botones y eventos. No escribe archivos ni
    calcula el plan: cuando el usuario actúa, llama a la acción
    correspondiente, y el controlador o los gestores le devuelven los datos que
    debe presentar con métodos como mostrarHorario(), actualizarListas() o
    cargarDocente().

Este archivo contiene la implementación de:
    - Patrón de comportamiento Command (variante con funciones de Python): los
      botones y eventos (invocadores) ejecutan las acciones del diccionario
      sin conocer qué objeto las realiza.
    - Inyección de dependencias: recibe por constructor la ventana raíz, el
      diccionario de acciones, los días y el rango de horas.
    - Muestra el historial que genera el patrón Observer.
    - Principios SOLID: SRP (solo presenta y lee datos; la lógica está en los
      gestores y servicios) y DIP (depende de acciones abstractas y no de
      gestores o servicios concretos).
"""

from __future__ import annotations

import re
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Any, Callable


class KhronoacInterfaz:
    def __init__(
        self,
        raiz: tk.Misc,
        acciones: dict[str, Callable[..., Any]],
        dias: tuple[str, ...],
        hora_inicio: int = 7,
        hora_fin: int = 20,
    ) -> None:
        self.raiz = raiz
        self.acciones = acciones
        self.dias = dias
        self.hora_inicio = hora_inicio
        self.hora_fin = hora_fin
        self.docente_por_etiqueta: dict[str, str] = {}
        self.docente_dias_vars: dict[str, tk.BooleanVar] = {}
        self.plan_horario: dict[str, Any] | None = None
        self.docentes_horario: list[dict[str, Any]] = []
        self.vistasDocentes: dict[str, str] = {}
        self.vistasAulas: dict[str, str] = {}
        self.planVistaActual: dict[str, Any] | None = None
        self.asignaturas_estudiantes: list[dict[str, Any]] = []
        self.docentes_estudiantes: list[dict[str, Any]] = []
        self.ventana_estudiantes: tk.Toplevel | None = None
        self.combo_estudiantes_materia: ttk.Combobox | None = None
        self.combo_estudiantes_docente: ttk.Combobox | None = None
        self.tabla_estudiantes_curso: ttk.Treeview | None = None
        self.estado_estudiantes: tk.StringVar | None = None

    def construir(self) -> None:
        self.configurarEstilos()
        self.construirInterfaz()

    def configurarEstilos(self) -> None:
        estilo = ttk.Style(self.raiz)
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass

        BG          = "#0f1623"
        CARD        = "#1a2233"
        CARD_BORDER = "#243047"
        FG          = "#e8edf5"
        FG_MUTED    = "#7a8faa"
        ACCENT      = "#3b82f6"
        ACCENT_HOV  = "#2563eb"
        ACCENT2     = "#6366f1"
        HEADING_FG  = "#c7d8f0"
        ROW_ODD     = "#1a2233"
        SEL_BG      = "#1e3a5f"
        SEL_FG      = "#ffffff"

        estilo.configure("TFrame",           background=BG)
        estilo.configure("Card.TFrame",       background=CARD,    relief="flat",  borderwidth=1)
        estilo.configure("TLabel",            background=BG,      foreground=FG,  font=("Segoe UI", 10))
        estilo.configure("Title.TLabel",      background=BG,      foreground=FG,  font=("Segoe UI", 22, "bold"))
        estilo.configure("Subtitle.TLabel",   background=BG,      foreground=FG_MUTED, font=("Segoe UI", 9))
        estilo.configure("Card.TLabel",       background=CARD,    foreground=FG,  font=("Segoe UI", 9))
        estilo.configure("CardHead.TLabel",   background=CARD,    foreground=HEADING_FG, font=("Segoe UI", 9, "bold"))

        estilo.configure("TButton",
                         padding=(13, 8),
                         font=("Segoe UI", 9, "bold"),
                         background=CARD_BORDER,
                         foreground=FG,
                         relief="flat",
                         borderwidth=0)
        estilo.map("TButton",
                   background=[("active", "#2e3f5a")],
                   foreground=[("active", "#ffffff")])

        estilo.configure("Accent.TButton",
                         background=ACCENT,
                         foreground="#ffffff",
                         padding=(14, 8),
                         font=("Segoe UI", 9, "bold"),
                         relief="flat",
                         borderwidth=0)
        estilo.map("Accent.TButton",
                   background=[("active", ACCENT_HOV)],
                   foreground=[("active", "#ffffff")])

        estilo.configure("Danger.TButton",
                         background="#7f1d1d",
                         foreground="#fca5a5",
                         padding=(12, 7),
                         font=("Segoe UI", 9, "bold"),
                         relief="flat",
                         borderwidth=0)
        estilo.map("Danger.TButton",
                   background=[("active", "#991b1b")],
                   foreground=[("active", "#ffffff")])

        estilo.configure("Treeview",
                         background=ROW_ODD,
                         foreground=FG,
                         fieldbackground=ROW_ODD,
                         rowheight=30,
                         font=("Segoe UI", 9),
                         borderwidth=0,
                         relief="flat")
        estilo.configure("Treeview.Heading",
                         background=CARD_BORDER,
                         foreground=HEADING_FG,
                         font=("Segoe UI", 9, "bold"),
                         relief="flat",
                         padding=(6, 6))
        estilo.map("Treeview",
                   background=[("selected", SEL_BG)],
                   foreground=[("selected", SEL_FG)])
        estilo.map("Treeview.Heading",
                   background=[("active", ACCENT2)])

        estilo.configure("TScrollbar",
                         background=CARD_BORDER,
                         troughcolor=BG,
                         borderwidth=0,
                         arrowsize=12)
        estilo.map("TScrollbar",
                   background=[("active", ACCENT2)])

        estilo.configure("TEntry",
                         fieldbackground="#0d1520",
                         foreground=FG,
                         insertcolor=ACCENT,
                         borderwidth=1,
                         relief="flat",
                         padding=(6, 5))
        estilo.configure("TCombobox",
                         fieldbackground="#0d1520",
                         foreground=FG,
                         background=CARD_BORDER,
                         borderwidth=1,
                         relief="flat",
                         padding=(6, 5))
        estilo.map("TCombobox",
                   fieldbackground=[("readonly", "#0d1520")],
                   foreground=[("readonly", FG)])

        estilo.configure("TSpinbox",
                         fieldbackground="#0d1520",
                         foreground=FG,
                         background=CARD_BORDER,
                         borderwidth=1,
                         relief="flat",
                         padding=(4, 4))

    def construirInterfaz(self) -> None:
        encabezado = tk.Frame(self.raiz, bg="#0a1120", pady=0)
        encabezado.pack(fill="x")
        tk.Frame(encabezado, height=3, bg="#3b82f6").pack(fill="x")

        inner = tk.Frame(encabezado, bg="#0a1120")
        inner.pack(fill="x", padx=28, pady=(14, 14))

        fila_titulo = tk.Frame(inner, bg="#0a1120")
        fila_titulo.pack(fill="x")

        tk.Label(fila_titulo, text="🗓", font=("Segoe UI", 20),
                 bg="#0a1120", fg="#3b82f6").pack(side="left")
        tk.Label(fila_titulo, text=" Khronoac", font=("Segoe UI", 20, "bold"),
                 bg="#0a1120", fg="#e8edf5").pack(side="left")
        tk.Label(fila_titulo, text=" v1.0", font=("Segoe UI", 9, "bold"),
                 bg="#0a1120", fg="#3b82f6").pack(side="left", pady=(6, 0))

        tk.Label(inner,
                 text="Gestión de recursos académicos  ·  Generación automática de horarios sin conflictos",
                 font=("Segoe UI", 9), bg="#0a1120", fg="#4a6080").pack(anchor="w", pady=(3, 0))

        tk.Frame(self.raiz, height=1, bg="#1e3054").pack(fill="x")

        area_principal = ttk.Frame(self.raiz)
        area_principal.pack(fill="both", expand=True)

        self._sidebar = tk.Frame(area_principal, bg="#0d1420", width=210)
        self._sidebar.pack(side="left", fill="y")
        self._sidebar.pack_propagate(False)

        tk.Frame(area_principal, width=1, bg="#1e3054").pack(side="left", fill="y")

        self._contenedor = ttk.Frame(area_principal, padding=(24, 16, 24, 16))
        self._contenedor.pack(side="left", fill="both", expand=True)

        self.tab_docentes    = ttk.Frame(self._contenedor, padding=4)
        self.tab_asignaturas = ttk.Frame(self._contenedor, padding=4)
        self.tab_espacios    = ttk.Frame(self._contenedor, padding=4)
        self.tab_horario     = ttk.Frame(self._contenedor, padding=4)

        self.construirTabDocentes()
        self.construirTabAsignaturas()
        self.construirTabEspacios()
        self.construirTabHorario()

        self._btn_sidebar: dict[str, tuple[Any, ...]] = {}
        self._frame_activo: ttk.Frame | None = None

        tk.Frame(self._sidebar, bg="#0d1420", height=20).pack()
        tk.Label(self._sidebar, text="MENÚ", font=("Segoe UI", 7, "bold"),
                 bg="#0d1420", fg="#2d3f5a").pack(anchor="w", padx=20, pady=(0, 6))

        secciones = [
            ("👤", "Docentes",          self.tab_docentes),
            ("📚", "Asignaturas",        self.tab_asignaturas),
            ("🏫", "Aulas y Labs",       self.tab_espacios),
            ("🗓", "Planificar Horario", self.tab_horario),
        ]

        for icono, etiqueta, frame in secciones:
            contenedor_btn = tk.Frame(self._sidebar, bg="#0d1420")
            contenedor_btn.pack(fill="x", pady=1)

            indicador = tk.Frame(contenedor_btn, width=3, bg="#0d1420")
            indicador.pack(side="left", fill="y")

            cuerpo = tk.Frame(contenedor_btn, bg="#0d1420")
            cuerpo.pack(side="left", fill="x", expand=True)

            lbl_icono = tk.Label(cuerpo, text=icono, font=("Segoe UI", 13),
                                 bg="#0d1420", fg="#4a6080")
            lbl_icono.pack(side="left", padx=(14, 6), pady=10)

            lbl_texto = tk.Label(cuerpo, text=etiqueta, font=("Segoe UI", 10, "bold"),
                                 bg="#0d1420", fg="#4a6080", anchor="w")
            lbl_texto.pack(side="left", fill="x", expand=True)

            clave = etiqueta

            def activar(f=frame, k=clave, ind=indicador,
                        li=lbl_icono, lt=lbl_texto, cb=cuerpo):
                self.cambiarSeccion(k, f, ind, li, lt, cb)

            for widget in (contenedor_btn, cuerpo, lbl_icono, lbl_texto):
                widget.bind("<Button-1>", lambda _e, fn=activar: fn())
                widget.config(cursor="hand2")

            self._btn_sidebar[clave] = (indicador, lbl_icono, lbl_texto, cuerpo, frame)

        tk.Frame(self._sidebar, bg="#1a2640", height=1).pack(fill="x", padx=16, pady=12)
        tk.Label(self._sidebar, text="Khronoac v1.0", font=("Segoe UI", 7),
                 bg="#0d1420", fg="#2d3f5a").pack(anchor="w", padx=20)

        primer_clave = list(self._btn_sidebar)[0]
        primer_datos = self._btn_sidebar[primer_clave]
        self.cambiarSeccion(primer_clave, primer_datos[4],
                             primer_datos[0], primer_datos[1],
                             primer_datos[2], primer_datos[3])

    def cambiarSeccion(self, clave_activa: str, frame: ttk.Frame,
                       indicador: tk.Frame, lbl_icono: tk.Label,
                       lbl_texto: tk.Label, cuerpo: tk.Frame) -> None:
        if self._frame_activo is not None:
            self._frame_activo.pack_forget()

        for _clave, (ind, li, lt, cb, _) in self._btn_sidebar.items():
            ind.config(bg="#0d1420")
            li.config(bg="#0d1420", fg="#4a6080")
            lt.config(bg="#0d1420", fg="#4a6080")
            cb.config(bg="#0d1420")
            for w in cb.winfo_children():
                try:
                    w.config(bg="#0d1420")
                except Exception:
                    pass

        indicador.config(bg="#3b82f6")
        lbl_icono.config(bg="#162032", fg="#93c5fd")
        lbl_texto.config(bg="#162032", fg="#ffffff")
        cuerpo.config(bg="#162032")

        frame.pack(fill="both", expand=True)
        self._frame_activo = frame

    @staticmethod
    def crearTree(parent: tk.Misc, columnas: tuple[tuple[str, str, int], ...]) -> ttk.Treeview:
        contenedor = ttk.Frame(parent, style="Card.TFrame")
        contenedor.pack(fill="both", expand=True)
        nombres = tuple(columna[0] for columna in columnas)
        tree = ttk.Treeview(contenedor, columns=nombres, show="headings", selectmode="browse")
        for clave, titulo, ancho in columnas:
            tree.heading(clave, text=titulo)
            tree.column(clave, width=ancho, minwidth=70, anchor="w")
        scroll_y = ttk.Scrollbar(contenedor, orient="vertical", command=tree.yview)
        scroll_x = ttk.Scrollbar(contenedor, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)
        return tree

    @staticmethod
    def seccionHeader(parent: tk.Widget, icono: str, titulo: str, subtitulo: str = "") -> None:
        fila = tk.Frame(parent, bg="#0f1623")
        fila.pack(fill="x", pady=(0, 2))
        tk.Label(fila, text=icono, font=("Segoe UI", 16), bg="#0f1623", fg="#3b82f6").pack(side="left")
        bloque_txt = tk.Frame(fila, bg="#0f1623")
        bloque_txt.pack(side="left", padx=(8, 0))
        tk.Label(bloque_txt, text=titulo, font=("Segoe UI", 13, "bold"),
                 bg="#0f1623", fg="#e8edf5").pack(anchor="w")
        if subtitulo:
            tk.Label(bloque_txt, text=subtitulo, font=("Segoe UI", 8),
                     bg="#0f1623", fg="#7a8faa").pack(anchor="w")
        tk.Frame(parent, height=1, bg="#243047").pack(fill="x", pady=(6, 12))

    @staticmethod
    def campo(parent: tk.Widget, titulo: str, variable: tk.StringVar,
              fila: int, columna: int, ancho: int = 25) -> ttk.Entry:
        bloque = tk.Frame(parent, bg="#1a2233")
        bloque.grid(row=fila, column=columna, padx=(0, 10), pady=(0, 8), sticky="ew")
        tk.Label(bloque, text=titulo, font=("Segoe UI", 8), bg="#1a2233", fg="#7a8faa").pack(anchor="w", pady=(0, 2))
        entrada = ttk.Entry(bloque, textvariable=variable, width=ancho)
        entrada.pack(fill="x")
        return entrada

    def diaToggle(self, parent: tk.Frame, dia: str) -> tk.Button:
        var = tk.BooleanVar(value=True)
        self.docente_dias_vars[dia] = var

        ACTIVO   = ("#1e3a5f", "#3b82f6", "#93c5fd")
        INACTIVO = ("#151e2d", "#243047", "#4a5568")

        btn = tk.Button(
            parent,
            text=dia[:3],
            width=5,
            font=("Segoe UI", 9, "bold"),
            relief="flat", bd=0,
            cursor="hand2",
        )

        def actualizar():
            estado = var.get()
            bg, _, fg = ACTIVO if estado else INACTIVO
            btn.config(bg=bg, fg=fg, activebackground=bg, activeforeground=fg)

        def toggle():
            var.set(not var.get())
            actualizar()

        btn.config(command=toggle)
        actualizar()
        return btn

    def construirTabDocentes(self) -> None:
        self.seccionHeader(
            self.tab_docentes, "👤", "Gestión de Docentes",
            "Registra, edita y elimina los docentes del período académico"
        )

        card = tk.Frame(self.tab_docentes, bg="#1a2233", padx=16, pady=14)
        card.pack(fill="x", pady=(0, 10))
        tk.Frame(card, height=2, bg="#3b82f6").pack(fill="x", pady=(0, 12))

        self.doc_cedula      = tk.StringVar()
        self.doc_nombres     = tk.StringVar()
        self.doc_apellidos   = tk.StringVar()
        self.doc_correo      = tk.StringVar()
        self.doc_titulo      = tk.StringVar()
        self.doc_hora_inicio = tk.StringVar(value=f"{self.hora_inicio:02d}:00")
        self.doc_hora_fin    = tk.StringVar(value=f"{self.hora_fin:02d}:00")

        grid = tk.Frame(card, bg="#1a2233")
        grid.pack(fill="x")
        for col in range(5):
            grid.columnconfigure(col, weight=1)

        validar_cedula = (self.raiz.register(self.cedulaValida), "%P")
        entrada_cedula = self.campo(grid, "Cédula / identificador", self.doc_cedula, 0, 0)
        entrada_cedula.configure(validate="key", validatecommand=validar_cedula)
        self.campo(grid, "Nombres",            self.doc_nombres,   0, 1)
        self.campo(grid, "Apellidos",          self.doc_apellidos, 0, 2)
        self.campo(grid, "Correo electrónico", self.doc_correo,    0, 3)

        bloque_titulo = tk.Frame(grid, bg="#1a2233")
        bloque_titulo.grid(row=0, column=4, padx=(0, 0), pady=(0, 8), sticky="ew")
        tk.Label(
            bloque_titulo, text="Título académico", font=("Segoe UI", 8),
            bg="#1a2233", fg="#7a8faa",
        ).pack(anchor="w", pady=(0, 2))
        ttk.Combobox(
            bloque_titulo,
            textvariable=self.doc_titulo,
            values=("Ingeniero", "Tecnólogo", "Especialización", "Maestría", "Doctorado"),
            state="readonly",
        ).pack(fill="x")

        fila_dias = tk.Frame(card, bg="#1a2233")
        fila_dias.pack(fill="x", pady=(4, 0))
        tk.Label(fila_dias, text="Días disponibles:",
                 font=("Segoe UI", 8), bg="#1a2233", fg="#7a8faa").pack(side="left", padx=(0, 10))
        for dia in self.dias:
            self.diaToggle(fila_dias, dia).pack(side="left", padx=3)

        horas_opciones = tuple(f"{h:02d}:00" for h in range(self.hora_inicio, self.hora_fin + 1))
        tk.Label(fila_dias, text="Desde:", font=("Segoe UI", 8),
                 bg="#1a2233", fg="#7a8faa").pack(side="left", padx=(18, 4))
        ttk.Combobox(
            fila_dias, textvariable=self.doc_hora_inicio,
            values=horas_opciones[:-1], state="readonly", width=7,
        ).pack(side="left")

        tk.Label(fila_dias, text="Hasta:", font=("Segoe UI", 8),
                 bg="#1a2233", fg="#7a8faa").pack(side="left", padx=(10, 4))
        ttk.Combobox(
            fila_dias, textvariable=self.doc_hora_fin,
            values=horas_opciones[1:], state="readonly", width=7,
        ).pack(side="left")

        fila_btn = tk.Frame(card, bg="#1a2233")
        fila_btn.pack(fill="x", pady=(12, 0))
        tk.Frame(fila_btn, bg="#1a2233").pack(side="left", expand=True)
        ttk.Button(fila_btn, text="  ✔  Guardar docente", style="Accent.TButton",
                   command=self.guardarDocente).pack(side="left", padx=(0, 6))
        ttk.Button(fila_btn, text="  ✕  Limpiar",
                   command=self.acciones["limpiarDocente"]).pack(side="left")

        fila_tabla = tk.Frame(self.tab_docentes, bg="#0f1623")
        fila_tabla.pack(fill="x", pady=(4, 4))
        tk.Label(fila_tabla, text="Docentes registrados", font=("Segoe UI", 9, "bold"),
                 bg="#0f1623", fg="#c7d8f0").pack(side="left")
        ttk.Button(fila_tabla, text="  🗑  Eliminar seleccionado", style="Danger.TButton",
                   command=self.acciones["eliminarDocente"]).pack(side="right")

        columnas = (
            ("cedula",  "Identificador",    115),
            ("nombre",  "Docente",          200),
            ("correo",  "Correo",           190),
            ("titulo",  "Título",           130),
            ("dias",    "Días disponibles", 210),
            ("horario", "Franja horaria",   120),
        )
        self.tree_docentes = self.crearTree(self.tab_docentes, columnas)
        self.tree_docentes.bind("<<TreeviewSelect>>", self.eventoSeleccionDocente)

    @staticmethod
    def cedulaValida(valor: str) -> bool:
        return len(valor) <= 10 and all("0" <= digito <= "9" for digito in valor)

    @staticmethod
    def correoValido(valor: str) -> bool:
        return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", valor) is not None

    def guardarDocente(self) -> None:
        cedula = self.doc_cedula.get()
        if cedula and not self.cedulaValida(cedula):
            self.mostrarAviso(
                "Cédula inválida",
                "La cédula debe contener solo números y un máximo de 10 dígitos.",
            )
            return

        correo = self.doc_correo.get().strip()
        if not self.correoValido(correo):
            self.mostrarAviso(
                "Correo inválido",
                "Ingresa un correo válido, por ejemplo nombre@dominio.com.",
            )
            return

        self.acciones["guardarDocente"]()

    def construirTabAsignaturas(self) -> None:
        self.seccionHeader(
            self.tab_asignaturas, "📚", "Gestión de Asignaturas",
            "Vincula asignaturas con docentes, nivel/cohorte y demanda estimada"
        )

        card = tk.Frame(self.tab_asignaturas, bg="#1a2233", padx=16, pady=14)
        card.pack(fill="x", pady=(0, 10))
        tk.Frame(card, height=2, bg="#6366f1").pack(fill="x", pady=(0, 12))

        self.asig_nombre        = tk.StringVar()
        self.asig_nivel         = tk.StringVar()
        self.asig_horas         = tk.StringVar(value="3")
        self.asig_regulares     = tk.StringVar(value="25")
        self.asig_repetidores   = tk.StringVar(value="3")
        self.asig_adelantados   = tk.StringVar(value="2")
        self.asig_demanda       = tk.StringVar(value="30")
        self.asig_docente       = tk.StringVar()
        self.asig_doc_paralelos = tk.StringVar()
        self.asig_laboratorio   = tk.BooleanVar()

        for var in (self.asig_regulares, self.asig_repetidores, self.asig_adelantados):
            var.trace_add("write", self._recalcularDemandaUI)

        grid = tk.Frame(card, bg="#1a2233")
        grid.pack(fill="x")
        for col in range(4):
            grid.columnconfigure(col, weight=1)

        self.campo(grid, "Nombre de la asignatura", self.asig_nombre, 0, 0)
        self.campo(grid, "Nivel / Cohorte (ej. 3er Semestre)", self.asig_nivel, 0, 1)
        self.campo(grid, "Horas por semana", self.asig_horas, 0, 2)

        bloque_doc = tk.Frame(grid, bg="#1a2233")
        bloque_doc.grid(row=0, column=3, padx=(0, 0), pady=(0, 8), sticky="ew")
        tk.Label(bloque_doc, text="Docente base", font=("Segoe UI", 8),
                 bg="#1a2233", fg="#7a8faa").pack(anchor="w", pady=(0, 2))
        self.combo_docente = ttk.Combobox(bloque_doc, textvariable=self.asig_docente, state="readonly")
        self.combo_docente.pack(fill="x")

        self.campo(grid, "Estudiantes regulares", self.asig_regulares, 1, 0)
        self.campo(grid, "Repetidores", self.asig_repetidores, 1, 1)
        self.campo(grid, "Adelantados / traslado", self.asig_adelantados, 1, 2)
        self.campo(grid, "Demanda total estimada", self.asig_demanda, 1, 3)

        fila_extra = tk.Frame(card, bg="#1a2233")
        fila_extra.pack(fill="x", pady=(2, 0))

        lab_var = self.asig_laboratorio
        self._lab_lbl = tk.Label(fila_extra, text="⬜  Requiere laboratorio", font=("Segoe UI", 9),
                                 bg="#1a2233", fg="#7a8faa", cursor="hand2")
        self._lab_lbl.pack(side="left", padx=(0, 20))

        def toggleLab(_=None):
            lab_var.set(not lab_var.get())
            self._actualizarEstiloLab()
        self._lab_lbl.bind("<Button-1>", toggleLab)

        tk.Label(
            fila_extra,
            text="Docentes por paralelo (opcional, ej. 1:0911111111, 2:0922222222):",
            font=("Segoe UI", 8), bg="#1a2233", fg="#7a8faa",
        ).pack(side="left", padx=(0, 6))
        ttk.Entry(fila_extra, textvariable=self.asig_doc_paralelos, width=32).pack(side="left", fill="x", expand=True)

        fila_btn = tk.Frame(card, bg="#1a2233")
        fila_btn.pack(fill="x", pady=(12, 0))
        tk.Frame(fila_btn, bg="#1a2233").pack(side="left", expand=True)
        ttk.Button(fila_btn, text="  ✔  Guardar asignatura", style="Accent.TButton",
                   command=self.acciones["guardarAsignatura"]).pack(side="left", padx=(0, 6))
        ttk.Button(fila_btn, text="  ✕  Limpiar",
                   command=self.acciones["limpiarAsignatura"]).pack(side="left")

        fila_tabla = tk.Frame(self.tab_asignaturas, bg="#0f1623")
        fila_tabla.pack(fill="x", pady=(4, 4))
        tk.Label(fila_tabla, text="Asignaturas registradas", font=("Segoe UI", 9, "bold"),
                 bg="#0f1623", fg="#c7d8f0").pack(side="left")
        ttk.Button(fila_tabla, text="  🗑  Eliminar seleccionado", style="Danger.TButton",
                   command=self.acciones["eliminarAsignatura"]).pack(side="right")
        ttk.Button(
            fila_tabla,
            text="  👥  Ver estudiantes",
            command=self.abrirVentanaEstudiantes,
        ).pack(side="right", padx=(0, 6))

        columnas = (
            ("nombre",  "Asignatura",        200),
            ("nivel",   "Nivel / Cohorte",   130),
            ("horas",   "Horas/sem",          85),
            ("demanda", "Demanda estimada",  130),
            ("docente", "Docente",           210),
            ("lab",     "Laboratorio",        95),
        )
        self.tree_asignaturas = self.crearTree(self.tab_asignaturas, columnas)
        self.tree_asignaturas.bind("<<TreeviewSelect>>", self.eventoSeleccionAsignatura)

    def _recalcularDemandaUI(self, *_args: Any) -> None:
        try:
            reg = int(self.asig_regulares.get().strip() or 0)
            rep = int(self.asig_repetidores.get().strip() or 0)
            ade = int(self.asig_adelantados.get().strip() or 0)
            if reg >= 0 and rep >= 0 and ade >= 0 and (reg + rep + ade) > 0:
                self.asig_demanda.set(str(reg + rep + ade))
        except ValueError:
            pass

    def _actualizarEstiloLab(self) -> None:
        if hasattr(self, "_lab_lbl"):
            activo = self.asig_laboratorio.get()
            self._lab_lbl.config(
                text=("☑  Requiere laboratorio" if activo else "⬜  Requiere laboratorio"),
                fg=("#3b82f6" if activo else "#7a8faa"),
            )

    def construirTabEspacios(self) -> None:
        self.seccionHeader(
            self.tab_espacios, "🏫", "Aulas y Laboratorios",
            "Administra los espacios físicos disponibles y su capacidad"
        )

        card = tk.Frame(self.tab_espacios, bg="#1a2233", padx=16, pady=14)
        card.pack(fill="x", pady=(0, 10))
        tk.Frame(card, height=2, bg="#10b981").pack(fill="x", pady=(0, 12))

        self.esp_codigo    = tk.StringVar()
        self.esp_capacidad = tk.StringVar(value="30")
        self.esp_tipo      = tk.StringVar(value="Aula")
        self.esp_tipo_lab  = tk.StringVar()
        self.esp_equipos   = tk.StringVar()

        grid = tk.Frame(card, bg="#1a2233")
        grid.pack(fill="x")
        for col in range(4):
            grid.columnconfigure(col, weight=1)

        self.campo(grid, "Código del espacio",  self.esp_codigo,    0, 0)
        self.campo(grid, "Capacidad máxima",    self.esp_capacidad, 0, 1)

        bloque_tipo = tk.Frame(grid, bg="#1a2233")
        bloque_tipo.grid(row=0, column=2, padx=(0, 10), pady=(0, 8), sticky="ew")
        tk.Label(bloque_tipo, text="Tipo", font=("Segoe UI", 8),
                 bg="#1a2233", fg="#7a8faa").pack(anchor="w", pady=(0, 2))
        ttk.Combobox(bloque_tipo, textvariable=self.esp_tipo,
                     values=("Aula", "Laboratorio"), state="readonly").pack(fill="x")

        self.campo(grid, "Tipo de laboratorio", self.esp_tipo_lab, 0, 3)
        self.campo(grid, "Equipos especiales",  self.esp_equipos,  1, 0)

        tk.Label(grid, text="ℹ  Los campos de laboratorio solo aplican cuando el tipo es 'Laboratorio'.",
                 font=("Segoe UI", 8), bg="#1a2233", fg="#4a5568").grid(
                     row=1, column=1, columnspan=2, sticky="w", pady=(4, 0))

        fila_btn = tk.Frame(card, bg="#1a2233")
        fila_btn.pack(fill="x", pady=(12, 0))
        tk.Frame(fila_btn, bg="#1a2233").pack(side="left", expand=True)
        ttk.Button(fila_btn, text="  ✔  Guardar espacio", style="Accent.TButton",
                   command=self.acciones["guardarEspacio"]).pack(side="left", padx=(0, 6))
        ttk.Button(fila_btn, text="  ✕  Limpiar",
                   command=self.acciones["limpiarEspacio"]).pack(side="left")

        fila_tabla = tk.Frame(self.tab_espacios, bg="#0f1623")
        fila_tabla.pack(fill="x", pady=(4, 4))
        tk.Label(fila_tabla, text="Espacios registrados", font=("Segoe UI", 9, "bold"),
                 bg="#0f1623", fg="#c7d8f0").pack(side="left")
        ttk.Button(fila_tabla, text="  🗑  Eliminar seleccionado", style="Danger.TButton",
                   command=self.acciones["eliminarEspacio"]).pack(side="right")

        columnas = (
            ("codigo",   "Código",              150),
            ("tipo",     "Tipo",                140),
            ("capacidad","Capacidad",            110),
            ("detalle",  "Equipamiento / tipo",  360),
        )
        self.tree_espacios = self.crearTree(self.tab_espacios, columnas)
        self.tree_espacios.bind("<<TreeviewSelect>>", self.eventoSeleccionEspacio)

    def construirTabHorario(self) -> None:
        self.seccionHeader(
            self.tab_horario, "🗓", "Planificador de Horarios",
            "Configura estrategia, periodo e identificador y genera o exporta el horario"
        )

        card = tk.Frame(self.tab_horario, bg="#1a2233", padx=16, pady=12)
        card.pack(fill="x", pady=(0, 8))
        tk.Frame(card, height=2, bg="#f59e0b").pack(fill="x", pady=(0, 10))

        fila_top = tk.Frame(card, bg="#1a2233")
        fila_top.pack(fill="x", pady=(0, 8))

        tk.Label(fila_top, text="ID Horario:", font=("Segoe UI", 8),
                 bg="#1a2233", fg="#7a8faa").pack(side="left", padx=(0, 4))
        self.horario_id_var = tk.StringVar(value="HOR-001")
        ttk.Entry(fila_top, textvariable=self.horario_id_var, width=11).pack(side="left", padx=(0, 12))

        tk.Label(fila_top, text="Periodo:", font=("Segoe UI", 8),
                 bg="#1a2233", fg="#7a8faa").pack(side="left", padx=(0, 4))
        self.horario_periodo_var = tk.StringVar(value="2026-2")
        ttk.Entry(fila_top, textvariable=self.horario_periodo_var, width=14).pack(side="left", padx=(0, 12))

        tk.Label(fila_top, text="Mín. est.:", font=("Segoe UI", 8),
                 bg="#1a2233", fg="#7a8faa").pack(side="left", padx=(0, 4))
        self.minimo_var = tk.StringVar(value="10")
        ttk.Spinbox(fila_top, from_=1, to=200, textvariable=self.minimo_var, width=5).pack(side="left", padx=(0, 12))

        tk.Label(fila_top, text="Estrategia:", font=("Segoe UI", 8),
                 bg="#1a2233", fg="#7a8faa").pack(side="left", padx=(0, 4))
        self.estrategia_var = tk.StringVar(value="Balanceada")
        combo_est = ttk.Combobox(
            fila_top,
            textvariable=self.estrategia_var,
            values=("Balanceada", "Matutina", "Compacta"),
            state="readonly",
            width=12,
        )
        combo_est.pack(side="left")
        combo_est.bind("<<ComboboxSelected>>", self.eventoCambioEstrategia)

        fila_ctrl = tk.Frame(card, bg="#1a2233")
        fila_ctrl.pack(fill="x")

        ttk.Button(fila_ctrl, text="  ▶  Generar horario", style="Accent.TButton",
                   command=self.acciones["generarHorario"]).pack(side="left", padx=(0, 6))
        ttk.Button(fila_ctrl, text="  ↓  Exportar...",
                   command=self.solicitarExportacion).pack(side="left", padx=6)
        ttk.Button(fila_ctrl, text="  📜  Historial",
                   command=self.abrirVentanaHistorial).pack(side="left", padx=6)

        ttk.Label(fila_ctrl, text="Vista:", style="Card.TLabel").pack(side="left", padx=(14, 6))
        self.paralelo_var = tk.StringVar(value="Todos los paralelos")
        self.combo_paralelo = ttk.Combobox(
            fila_ctrl,
            textvariable=self.paralelo_var,
            values=("Todos los paralelos",),
            state="readonly",
            width=24,
        )
        self.combo_paralelo.pack(side="left")
        self.combo_paralelo.bind("<<ComboboxSelected>>", self.eventoCambioParalelo)

        ttk.Label(
            self.tab_horario,
            text=(
                f"Bloques de 60 min · Lunes a Viernes · {self.hora_inicio:02d}:00 – {self.hora_fin:02d}:00 · "
                "Sin cruces de docente, aula, paralelo ni nivel/cohorte."
            ),
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(4, 8))

        contenedor = ttk.Frame(self.tab_horario, style="Card.TFrame", padding=1)
        contenedor.pack(fill="both", expand=True)
        self.horario_canvas = tk.Canvas(
            contenedor,
            background="#fffefa",
            highlightthickness=0,
            borderwidth=0,
        )
        scroll_y = ttk.Scrollbar(
            contenedor, orient="vertical", command=self.horario_canvas.yview
        )
        scroll_x = ttk.Scrollbar(
            contenedor, orient="horizontal", command=self.horario_canvas.xview
        )
        self.horario_canvas.configure(
            yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set
        )
        self.horario_canvas.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        contenedor.rowconfigure(0, weight=1)
        contenedor.columnconfigure(0, weight=1)
        self.horario_canvas.bind("<Configure>", self.redibujarHorario)

        self.estado_horario = tk.StringVar(value="Registra docentes, asignaturas y espacios para comenzar.")
        tk.Label(self.tab_horario, textvariable=self.estado_horario,
                 font=("Segoe UI", 8), bg="#0f1623", fg="#7a8faa",
                 wraplength=900, justify="left").pack(anchor="w", pady=(8, 0))

    def eventoCambioEstrategia(self, _evento: tk.Event | None = None) -> None:
        accion = self.acciones.get("cambiarEstrategia")
        if accion is not None:
            accion(self.estrategia_var.get())

    def solicitarExportacion(self) -> None:
        id_sugerido = (self.horario_id_var.get().strip() or "HOR-001").replace(" ", "_")
        ruta = filedialog.asksaveasfilename(
            parent=self.raiz,
            title="Exportar horario académico",
            initialfile=f"{id_sugerido}.xlsx",
            defaultextension=".xlsx",
            filetypes=[
                ("Excel (*.xlsx)", "*.xlsx"),
                ("CSV (*.csv)", "*.csv"),
                ("PDF (*.pdf)", "*.pdf"),
                ("JSON (*.json)", "*.json"),
            ],
        )
        if not ruta:
            return
        formato = Path(ruta).suffix.lstrip(".").lower() or "json"
        if "exportarHorarioArchivo" in self.acciones:
            self.acciones["exportarHorarioArchivo"](ruta, formato)
        else:
            self.acciones["exportarHorario"]()

    def abrirVentanaHistorial(self) -> None:
        obtener = self.acciones.get("obtenerHistorial")
        eventos = obtener() if obtener is not None else []

        ventana = tk.Toplevel(self.raiz)
        ventana.title("Historial de eventos de planificación")
        ventana.geometry("760x400")
        ventana.minsize(600, 300)
        ventana.configure(bg="#0f1623")
        ventana.transient(self.raiz)

        contenido = tk.Frame(ventana, bg="#0f1623", padx=20, pady=16)
        contenido.pack(fill="both", expand=True)
        self.seccionHeader(
            contenido,
            "📜",
            "Historial de Eventos (Observer)",
            "Registro cronológico de cambios de estrategia y generaciones de horario",
        )

        columnas = (
            ("fecha", "Fecha / Hora", 170),
            ("tipo", "Evento", 180),
            ("detalle", "Detalle", 360),
        )
        tabla = self.crearTree(contenido, columnas)
        if not eventos:
            tabla.insert("", "end", values=("—", "Sin eventos", "Aún no se han registrado eventos en esta sesión."))
        else:
            for ev in eventos:
                tabla.insert(
                    "", "end",
                    values=(
                        str(ev.get("fecha", ev.get("timestamp", "—"))),
                        str(ev.get("tipo", ev.get("evento", "—"))),
                        str(ev.get("detalle", ev.get("mensaje", str(ev)))),
                    ),
                )

    @staticmethod
    def _parsearDocentesParalelo(texto: str) -> dict[str, str]:
        resultado: dict[str, str] = {}
        for bloque in texto.split(","):
            parte = bloque.strip()
            if ":" in parte:
                par, ced = parte.split(":", 1)
                if par.strip() and ced.strip():
                    resultado[par.strip()] = ced.strip()
        return resultado

    def leerFormularioDocente(self) -> dict[str, Any]:
        hora_ini = int(self.doc_hora_inicio.get().split(":")[0])
        hora_fin = int(self.doc_hora_fin.get().split(":")[0])
        return {
            "cedula": self.doc_cedula.get(),
            "nombres": self.doc_nombres.get(),
            "apellidos": self.doc_apellidos.get(),
            "correoElectronico": self.doc_correo.get(),
            "tituloAcademico": self.doc_titulo.get(),
            "diasDisponibles": [
                dia for dia, variable in self.docente_dias_vars.items() if variable.get()
            ],
            "horaInicioDisponibilidad": hora_ini,
            "horaFinDisponibilidad": hora_fin,
        }

    def leerFormularioAsignatura(self) -> dict[str, Any]:
        return {
            "nombreAsignatura": self.asig_nombre.get(),
            "nivel": self.asig_nivel.get(),
            "horasRequeridas": self.asig_horas.get(),
            "estudiantesRegulares": self.asig_regulares.get(),
            "estudiantesRepetidores": self.asig_repetidores.get(),
            "estudiantesAdelantados": self.asig_adelantados.get(),
            "demandaEstimada": self.asig_demanda.get(),
            "docenteCedula": self.docente_por_etiqueta.get(self.asig_docente.get()),
            "docentesPorParalelo": self._parsearDocentesParalelo(self.asig_doc_paralelos.get()),
            "requiereLaboratorio": self.asig_laboratorio.get(),
        }

    def leerFormularioEspacio(self) -> dict[str, Any]:
        return {
            "codigoAula": self.esp_codigo.get(),
            "capacidadMaxima": self.esp_capacidad.get(),
            "tipo": self.esp_tipo.get(),
            "tipoLaboratorio": self.esp_tipo_lab.get(),
            "equiposEspeciales": self.esp_equipos.get(),
        }

    def leerMinimoParalelo(self) -> str:
        return self.minimo_var.get()

    def docenteSeleccionado(self) -> str | None:
        return self.idSeleccionado(self.tree_docentes)

    def asignaturaSeleccionada(self) -> str | None:
        return self.idSeleccionado(self.tree_asignaturas)

    def espacioSeleccionado(self) -> str | None:
        return self.idSeleccionado(self.tree_espacios)

    @staticmethod
    def idSeleccionado(tabla: ttk.Treeview) -> str | None:
        seleccion = tabla.selection()
        return seleccion[0] if seleccion else None

    def cargarDocente(self, docente: dict[str, Any]) -> None:
        self.doc_cedula.set(docente["cedula"])
        self.doc_nombres.set(docente["nombres"])
        self.doc_apellidos.set(docente["apellidos"])
        self.doc_correo.set(docente["correoElectronico"])
        self.doc_titulo.set(docente["tituloAcademico"])
        ini = int(docente.get("horaInicioDisponibilidad", self.hora_inicio))
        fin = int(docente.get("horaFinDisponibilidad", self.hora_fin))
        self.doc_hora_inicio.set(f"{ini:02d}:00")
        self.doc_hora_fin.set(f"{fin:02d}:00")
        for dia, variable in self.docente_dias_vars.items():
            variable.set(dia in docente["diasDisponibles"])

    def cargarAsignatura(
        self, asignatura: dict[str, Any], docente: dict[str, Any] | None
    ) -> None:
        self.asig_nombre.set(asignatura["nombreAsignatura"])
        self.asig_nivel.set(asignatura.get("nivel", ""))
        self.asig_horas.set(str(asignatura["horasRequeridas"]))
        desglose = asignatura.get("desgloseDemanda") or {}
        if desglose:
            self.asig_regulares.set(str(desglose.get("regulares", 0)))
            self.asig_repetidores.set(str(desglose.get("repetidores", 0)))
            self.asig_adelantados.set(str(desglose.get("adelantados", 0)))
        else:
            self.asig_regulares.set(str(asignatura["demandaEstimada"]))
            self.asig_repetidores.set("0")
            self.asig_adelantados.set("0")
        self.asig_demanda.set(str(asignatura["demandaEstimada"]))
        por_par = asignatura.get("docentesPorParalelo") or {}
        self.asig_doc_paralelos.set(
            ", ".join(f"{k}:{v}" for k, v in por_par.items())
        )
        self.asig_laboratorio.set(asignatura["requiereLaboratorio"])
        self._actualizarEstiloLab()
        self.asig_docente.set(self.etiquetaDocente(docente) if docente else "")

    def cargarEspacio(self, espacio: dict[str, Any]) -> None:
        self.esp_codigo.set(espacio["codigoAula"])
        self.esp_capacidad.set(str(espacio["capacidadMaxima"]))
        self.esp_tipo.set(espacio["tipo"])
        self.esp_tipo_lab.set(espacio.get("tipoLaboratorio", ""))
        self.esp_equipos.set(espacio.get("equiposEspeciales", ""))

    def limpiarDocente(self) -> None:
        for variable in (
            self.doc_cedula, self.doc_nombres, self.doc_apellidos,
            self.doc_correo, self.doc_titulo,
        ):
            variable.set("")
        self.doc_hora_inicio.set(f"{self.hora_inicio:02d}:00")
        self.doc_hora_fin.set(f"{self.hora_fin:02d}:00")
        for variable in self.docente_dias_vars.values():
            variable.set(True)
        self.tree_docentes.selection_remove(self.tree_docentes.selection())

    def limpiarAsignatura(self) -> None:
        self.asig_nombre.set("")
        self.asig_nivel.set("")
        self.asig_horas.set("3")
        self.asig_regulares.set("25")
        self.asig_repetidores.set("3")
        self.asig_adelantados.set("2")
        self.asig_demanda.set("30")
        self.asig_doc_paralelos.set("")
        self.asig_laboratorio.set(False)
        self._actualizarEstiloLab()
        docentes = list(self.docente_por_etiqueta)
        self.asig_docente.set(docentes[0] if docentes else "")
        self.tree_asignaturas.selection_remove(self.tree_asignaturas.selection())

    def limpiarEspacio(self) -> None:
        self.esp_codigo.set("")
        self.esp_capacidad.set("30")
        self.esp_tipo.set("Aula")
        self.esp_tipo_lab.set("")
        self.esp_equipos.set("")
        self.tree_espacios.selection_remove(self.tree_espacios.selection())

    def actualizarListas(
        self,
        docentes: list[dict[str, Any]],
        asignaturas: list[dict[str, Any]],
        espacios: list[dict[str, Any]],
    ) -> None:
        self.docentes_estudiantes = docentes
        self.asignaturas_estudiantes = asignaturas

        for tabla in (self.tree_docentes, self.tree_asignaturas, self.tree_espacios):
            tabla.delete(*tabla.get_children())

        for docente in docentes:
            ini = int(docente.get("horaInicioDisponibilidad", self.hora_inicio))
            fin = int(docente.get("horaFinDisponibilidad", self.hora_fin))
            self.tree_docentes.insert(
                "", "end", iid=docente["cedula"], values=(
                    docente["cedula"],
                    f"{docente['nombres']} {docente['apellidos']}",
                    docente["correoElectronico"],
                    docente["tituloAcademico"],
                    ", ".join(docente["diasDisponibles"]),
                    f"{ini:02d}:00 - {fin:02d}:00",
                )
            )

        self.docente_por_etiqueta = {
            self.etiquetaDocente(docente): docente["cedula"] for docente in docentes
        }
        valores_docentes = list(self.docente_por_etiqueta)
        self.combo_docente.configure(values=valores_docentes)
        if self.asig_docente.get() not in valores_docentes:
            self.asig_docente.set(valores_docentes[0] if valores_docentes else "")

        docentes_por_cedula = {docente["cedula"]: docente for docente in docentes}
        for asignatura in asignaturas:
            docente = docentes_por_cedula.get(asignatura["docenteCedula"])
            nombre_docente = self.etiquetaDocente(docente) if docente else "Sin docente"
            self.tree_asignaturas.insert(
                "", "end", iid=asignatura["nombreAsignatura"], values=(
                    asignatura["nombreAsignatura"],
                    asignatura.get("nivel") or "—",
                    asignatura["horasRequeridas"],
                    asignatura["demandaEstimada"],
                    nombre_docente,
                    "Sí" if asignatura["requiereLaboratorio"] else "No",
                )
            )

        for espacio in espacios:
            detalle = (
                f"{espacio.get('tipoLaboratorio', '')} | {espacio.get('equiposEspeciales', '')}"
                if espacio["tipo"] == "Laboratorio" else "Aula general"
            )
            self.tree_espacios.insert(
                "", "end", iid=espacio["codigoAula"], values=(
                    espacio["codigoAula"], espacio["tipo"],
                    espacio["capacidadMaxima"], detalle,
                )
            )
        self.actualizarVentanaEstudiantes()

    def abrirVentanaEstudiantes(self) -> None:
        if (
            self.ventana_estudiantes is not None
            and self.ventana_estudiantes.winfo_exists()
        ):
            self.ventana_estudiantes.lift()
            self.actualizarVentanaEstudiantes()
            return

        ventana = tk.Toplevel(self.raiz)
        self.ventana_estudiantes = ventana
        ventana.title("Estudiantes por materia y docente")
        ventana.geometry("760x420")
        ventana.minsize(620, 340)
        ventana.configure(bg="#0f1623")
        ventana.transient(self.raiz)

        contenido = tk.Frame(ventana, bg="#0f1623", padx=24, pady=20)
        contenido.pack(fill="both", expand=True)
        self.seccionHeader(
            contenido,
            "👥",
            "Estudiantes del curso",
            "Consulta la cantidad estimada según la materia y su docente",
        )

        filtros = tk.Frame(contenido, bg="#1a2233", padx=16, pady=14)
        filtros.pack(fill="x", pady=(8, 12))
        filtros.columnconfigure(0, weight=1)
        filtros.columnconfigure(1, weight=1)

        bloque_materia = tk.Frame(filtros, bg="#1a2233")
        bloque_materia.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        tk.Label(
            bloque_materia,
            text="Materia",
            font=("Segoe UI", 8),
            bg="#1a2233",
            fg="#7a8faa",
        ).pack(anchor="w", pady=(0, 2))
        self.combo_estudiantes_materia = ttk.Combobox(
            bloque_materia, state="readonly"
        )
        self.combo_estudiantes_materia.pack(fill="x")
        self.combo_estudiantes_materia.bind(
            "<<ComboboxSelected>>", self.mostrarEstudiantesCurso
        )

        bloque_docente = tk.Frame(filtros, bg="#1a2233")
        bloque_docente.grid(row=0, column=1, sticky="ew")
        tk.Label(
            bloque_docente,
            text="Docente",
            font=("Segoe UI", 8),
            bg="#1a2233",
            fg="#7a8faa",
        ).pack(anchor="w", pady=(0, 2))
        self.combo_estudiantes_docente = ttk.Combobox(
            bloque_docente, state="readonly"
        )
        self.combo_estudiantes_docente.pack(fill="x")
        self.combo_estudiantes_docente.bind(
            "<<ComboboxSelected>>", self.mostrarEstudiantesCurso
        )

        self.estado_estudiantes = tk.StringVar()
        tk.Label(
            contenido,
            textvariable=self.estado_estudiantes,
            font=("Segoe UI", 9, "bold"),
            bg="#0f1623",
            fg="#c7d8f0",
            anchor="w",
        ).pack(fill="x", pady=(2, 8))

        columnas = (
            ("materia", "Materia", 280),
            ("docente", "Docente", 240),
            ("cantidad", "Estudiantes estimados", 170),
        )
        self.tabla_estudiantes_curso = self.crearTree(contenido, columnas)
        ventana.protocol("WM_DELETE_WINDOW", ventana.destroy)
        self.actualizarVentanaEstudiantes()

    def actualizarVentanaEstudiantes(self) -> None:
        if (
            self.ventana_estudiantes is None
            or not self.ventana_estudiantes.winfo_exists()
            or self.combo_estudiantes_materia is None
            or self.combo_estudiantes_docente is None
        ):
            return

        indice_materia = self.combo_estudiantes_materia.current()
        indice_docente = self.combo_estudiantes_docente.current()
        nombres_materias = [
            str(asignatura["nombreAsignatura"])
            for asignatura in self.asignaturas_estudiantes
        ]
        nombres_docentes = [
            self.etiquetaDocente(docente)
            for docente in self.docentes_estudiantes
        ]
        self.combo_estudiantes_materia.configure(values=nombres_materias)
        self.combo_estudiantes_docente.configure(values=nombres_docentes)

        if nombres_materias:
            if not 0 <= indice_materia < len(nombres_materias):
                indice_materia = 0
            self.combo_estudiantes_materia.current(indice_materia)
        else:
            self.combo_estudiantes_materia.set("")

        if nombres_docentes:
            if 0 <= indice_docente < len(nombres_docentes):
                self.combo_estudiantes_docente.current(indice_docente)
            elif nombres_materias:
                cedula_docente = self.asignaturas_estudiantes[
                    indice_materia
                ]["docenteCedula"]
                indice_docente = next(
                    (
                        indice
                        for indice, docente in enumerate(self.docentes_estudiantes)
                        if docente["cedula"] == cedula_docente
                    ),
                    0,
                )
                self.combo_estudiantes_docente.current(indice_docente)
            else:
                self.combo_estudiantes_docente.current(0)
        else:
            self.combo_estudiantes_docente.set("")

        self.mostrarEstudiantesCurso()

    def mostrarEstudiantesCurso(self, evento: tk.Event | None = None) -> None:
        if evento is not None and evento.widget not in (
            self.combo_estudiantes_materia,
            self.combo_estudiantes_docente,
        ):
            return

        if (
            self.combo_estudiantes_materia is None
            or self.combo_estudiantes_docente is None
            or self.tabla_estudiantes_curso is None
            or self.estado_estudiantes is None
        ):
            return

        self.tabla_estudiantes_curso.delete(
            *self.tabla_estudiantes_curso.get_children()
        )
        indice_materia = self.combo_estudiantes_materia.current()
        indice_docente = self.combo_estudiantes_docente.current()
        if (
            indice_materia < 0
            or indice_materia >= len(self.asignaturas_estudiantes)
            or indice_docente < 0
            or indice_docente >= len(self.docentes_estudiantes)
        ):
            self.estado_estudiantes.set(
                "Registra una materia y un docente para consultar el curso."
            )
            return

        asignatura = self.asignaturas_estudiantes[indice_materia]
        docente = self.docentes_estudiantes[indice_docente]
        if asignatura["docenteCedula"] != docente["cedula"]:
            self.estado_estudiantes.set(
                "El docente seleccionado no está asignado a esta materia."
            )
            return

        demanda = asignatura.get("demandaEstimada")
        if isinstance(demanda, bool) or not isinstance(demanda, int) or demanda < 0:
            self.estado_estudiantes.set(
                "La materia no tiene una cantidad estimada de estudiantes válida."
            )
            return

        self.estado_estudiantes.set(f"Total estimado de estudiantes: {demanda}")
        self.tabla_estudiantes_curso.insert(
            "",
            "end",
            values=(
                asignatura["nombreAsignatura"],
                f"{docente['nombres']} {docente['apellidos']}",
                demanda,
            ),
        )

    def mostrarHorario(
        self,
        plan: dict[str, Any] | None,
        docentes: list[dict[str, Any]],
    ) -> None:
        self.plan_horario = plan
        self.docentes_horario = docentes
        datos_plan = plan or {}
        if datos_plan.get("identificador"):
            self.horario_id_var.set(str(datos_plan["identificador"]))
        if datos_plan.get("periodo"):
            self.horario_periodo_var.set(str(datos_plan["periodo"]))

        paralelos = sorted(
            {sesion["paralelo"] for sesion in datos_plan.get("sesiones", [])}
        )
        cedulas_docentes = {
            sesion["docente"] for sesion in datos_plan.get("sesiones", [])
        }
        docentes_por_cedula = {
            docente["cedula"]: docente for docente in docentes
        }
        self.vistasDocentes = {
            f"Docente: {self.etiquetaDocente(docentes_por_cedula.get(cedula))} ({cedula})": cedula
            for cedula in sorted(cedulas_docentes)
        }
        codigos_aulas = {
            sesion["espacio"]
            for sesion in datos_plan.get("sesiones", [])
            if sesion.get("espacio")
        }
        self.vistasAulas = {
            f"Aula: {codigo}": codigo
            for codigo in sorted(codigos_aulas)
        }
        opciones = (
            "Todos los paralelos",
            *paralelos,
            *self.vistasDocentes,
            *self.vistasAulas,
        )
        self.combo_paralelo.configure(values=opciones)
        if self.paralelo_var.get() not in opciones:
            self.paralelo_var.set("Todos los paralelos")
        self.planVistaActual = None
        self.eventoCambioParalelo(None)
        if not datos_plan.get("sesiones"):
            return
        self.mostrarEstadoHorario(
            f"Horario guardado ({datos_plan.get('identificador', 'HOR-001')} · "
            f"{datos_plan.get('periodo', '')}): {len(datos_plan.get('paralelos', []))} paralelos, "
            f"{len(datos_plan['sesiones'])} bloques; mínimo configurado: "
            f"{datos_plan.get('minimoEstudiantes', '—')} estudiantes."
        )

    def eventoCambioParalelo(self, _evento: tk.Event | None) -> None:
        seleccion = self.paralelo_var.get()
        cedulaDocente = self.vistasDocentes.get(seleccion)
        codigoAula = self.vistasAulas.get(seleccion)
        if cedulaDocente is not None:
            self.planVistaActual = self.acciones["construirHorarioDocente"](
                cedulaDocente
            )
        elif codigoAula is not None:
            self.planVistaActual = self.acciones["construirHorarioAula"](
                codigoAula
            )
        else:
            self.planVistaActual = None
        self.redibujarHorario()

    def redibujarHorario(self, _evento: tk.Event | None = None) -> None:
        canvas = getattr(self, "horario_canvas", None)
        if canvas is None:
            return

        ancho = max(canvas.winfo_width(), 900)
        margen = 24
        ancho_hora = 88
        ancho_dia = (ancho - margen * 2 - ancho_hora) / len(self.dias)
        alto_cabecera = 36
        inicio_tabla = 132
        seleccion = self.paralelo_var.get()
        esVistaEspecial = (
            seleccion in self.vistasDocentes or seleccion in self.vistasAulas
        )
        planVista = (
            self.planVistaActual
            if esVistaEspecial
            else self.plan_horario
        )
        sesiones = (planVista or {}).get("sesiones", [])
        paralelo = self.paralelo_var.get()
        if paralelo != "Todos los paralelos" and not esVistaEspecial:
            sesiones = [sesion for sesion in sesiones if sesion["paralelo"] == paralelo]

        sesiones_por_celda: dict[tuple[int, str], list[dict[str, Any]]] = {}
        for sesion in sesiones:
            hora = int(sesion["inicio"].split(":")[0])
            sesiones_por_celda.setdefault((hora, sesion["dia"]), []).append(sesion)
        for bloques in sesiones_por_celda.values():
            bloques.sort(key=lambda sesion: (sesion["asignatura"], sesion["paralelo"]))

        asignaturas = sorted({sesion["asignatura"] for sesion in sesiones})
        paleta = (
            ("#dbeafe", "#2563eb"),
            ("#dcfce7", "#16a34a"),
            ("#fef3c7", "#d97706"),
            ("#f3e8ff", "#9333ea"),
            ("#ffe4e6", "#e11d48"),
            ("#cffafe", "#0891b2"),
        )
        colores = {
            asignatura: paleta[indice % len(paleta)]
            for indice, asignatura in enumerate(asignaturas)
        }
        docentes = {
            docente["cedula"]: f"{docente['nombres']} {docente['apellidos']}"
            for docente in self.docentes_horario
        }
        alturas = {}
        for hora in range(self.hora_inicio, self.hora_fin):
            cantidad = max(
                (len(sesiones_por_celda.get((hora, dia), [])) for dia in self.dias),
                default=0,
            )
            alturas[hora] = max(64, 8 + cantidad * 58)

        alto_total = inicio_tabla + alto_cabecera + sum(alturas.values()) + margen
        canvas.delete("all")
        canvas.configure(scrollregion=(0, 0, ancho, alto_total))
        canvas.create_rectangle(0, 0, ancho, alto_total, fill="#fffefa", outline="")
        canvas.create_rectangle(
            margen, 20, ancho - margen, 48, fill="#f1f1f1", outline=""
        )
        id_txt = (self.plan_horario or {}).get("identificador") or self.horario_id_var.get()
        per_txt = (self.plan_horario or {}).get("periodo") or self.horario_periodo_var.get()
        canvas.create_text(
            margen + 12, 34, text=f"Khronoac · {id_txt} ({per_txt})",
            anchor="w", fill="#202020", font=("Segoe UI", 11, "bold"),
        )
        canvas.create_rectangle(
            margen, 56, ancho - margen - 190, 84, fill="#f1f1f1", outline=""
        )
        canvas.create_text(
            margen + 12, 70, text=f"Curso: {paralelo}",
            anchor="w", fill="#202020", font=("Segoe UI", 10),
        )
        canvas.create_text(
            ancho - margen - 8, 63, text="HORARIO",
            anchor="e", fill="#202020", font=("Segoe UI", 22, "bold"),
        )

        x_inicio = margen
        y_inicio = inicio_tabla
        columnas_x = [x_inicio, x_inicio + ancho_hora]
        for _dia in self.dias:
            columnas_x.append(columnas_x[-1] + ancho_dia)
        columnas_x[-1] = ancho - margen

        canvas.create_rectangle(
            x_inicio, y_inicio, ancho - margen, y_inicio + alto_cabecera,
            fill="#f1f1f1", outline="",
        )
        canvas.create_text(
            x_inicio + ancho_hora / 2, y_inicio + alto_cabecera / 2,
            text="Hora", fill="#202020", font=("Segoe UI", 10, "bold"),
        )
        for indice, dia in enumerate(self.dias):
            centro = (columnas_x[indice + 1] + columnas_x[indice + 2]) / 2
            canvas.create_text(
                centro, y_inicio + alto_cabecera / 2, text=dia,
                fill="#202020", font=("Segoe UI", 10, "bold"),
            )

        y = y_inicio + alto_cabecera
        for hora in range(self.hora_inicio, self.hora_fin):
            alto = alturas[hora]
            canvas.create_rectangle(
                x_inicio, y, ancho - margen, y + alto,
                fill="#fffefa", outline="",
            )
            canvas.create_text(
                x_inicio + ancho_hora / 2, y + alto / 2,
                text=f"{hora:02d}:00 – {hora + 1:02d}:00",
                fill="#333333", font=("Segoe UI", 9),
            )
            for indice, dia in enumerate(self.dias):
                izquierda = columnas_x[indice + 1]
                derecha = columnas_x[indice + 2]
                for bloque_indice, sesion in enumerate(
                    sesiones_por_celda.get((hora, dia), [])
                ):
                    tarjeta_y = y + 4 + bloque_indice * 58
                    fondo, acento = colores[sesion["asignatura"]]
                    canvas.create_rectangle(
                        izquierda + 4, tarjeta_y, derecha - 4, tarjeta_y + 54,
                        fill=fondo, outline="#d9dee8",
                    )
                    canvas.create_rectangle(
                        izquierda + 4, tarjeta_y, izquierda + 8, tarjeta_y + 54,
                        fill=acento, outline="",
                    )
                    ancho_texto = max(24, derecha - izquierda - 22)
                    canvas.create_text(
                        izquierda + 13, tarjeta_y + 5,
                        text=sesion["asignatura"], anchor="nw", width=ancho_texto,
                        fill="#172033", font=("Segoe UI", 8, "bold"),
                    )
                    docente = docentes.get(sesion["docente"], sesion["docente"])
                    detalle = (
                        f"Paralelo {sesion['numeroParalelo']} · {sesion['espacio']}\n"
                        f"{docente}"
                    )
                    canvas.create_text(
                        izquierda + 13, tarjeta_y + 25,
                        text=detalle, anchor="nw", width=ancho_texto,
                        fill="#465268", font=("Segoe UI", 7),
                    )
            y += alto

        for x in columnas_x:
            canvas.create_line(x, y_inicio, x, y, fill="#343434", width=1)
        canvas.create_line(x_inicio, y_inicio, ancho - margen, y_inicio, fill="#343434")
        canvas.create_line(
            x_inicio, y_inicio + alto_cabecera, ancho - margen,
            y_inicio + alto_cabecera, fill="#343434",
        )
        fila_y = y_inicio + alto_cabecera
        for hora in range(self.hora_inicio, self.hora_fin):
            fila_y += alturas[hora]
            canvas.create_line(
                x_inicio, fila_y, ancho - margen, fila_y,
                fill="#343434", width=1,
            )

    def mostrarEstadoHorario(self, texto: str) -> None:
        self.estado_horario.set(texto)

    @staticmethod
    def mostrarAviso(titulo: str, texto: str) -> None:
        messagebox.showwarning(titulo, texto)

    @staticmethod
    def mostrarError(titulo: str, texto: str) -> None:
        messagebox.showerror(titulo, texto)

    @staticmethod
    def mostrarInformacion(titulo: str, texto: str) -> None:
        messagebox.showinfo(titulo, texto)

    @staticmethod
    def confirmar(titulo: str, texto: str) -> bool:
        return messagebox.askyesno(titulo, texto)

    @staticmethod
    def etiquetaDocente(docente: dict[str, Any] | None) -> str:
        if docente is None:
            return ""
        return f"{docente['cedula']} — {docente['nombres']} {docente['apellidos']}"

    def eventoSeleccionDocente(self, _evento: tk.Event) -> None:
        seleccionado = self.docenteSeleccionado()
        if seleccionado is not None:
            self.acciones["seleccionarDocente"](seleccionado)

    def eventoSeleccionAsignatura(self, _evento: tk.Event) -> None:
        seleccionado = self.asignaturaSeleccionada()
        if seleccionado is not None:
            self.acciones["seleccionarAsignatura"](seleccionado)

    def eventoSeleccionEspacio(self, _evento: tk.Event) -> None:
        seleccionado = self.espacioSeleccionado()
        if seleccionado is not None:
            self.acciones["seleccionarEspacio"](seleccionado)