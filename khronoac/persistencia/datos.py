"""datos.py: persistencia de datos de Khronoac y exportación de horarios.

Qué hace:
    Carga y guarda los catálogos de docentes, asignaturas y espacios, y el
    último horario, en archivos JSON dentro de la carpeta de datos. También
    exporta un horario a JSON, CSV, Excel (.xlsx) o PDF.

Cómo lo hace:
    Cada sección se guarda en su propio archivo <nombre>.json. Para no
    corromper datos escribe primero en un archivo temporal .tmp y luego lo
    reemplaza. Si un archivo no existe o está dañado devuelve un valor por
    defecto. Excel y PDF se generan sin librerías externas: el .xlsx es un ZIP
    con los XML mínimos de Office Open XML y el PDF se arma con sus objetos y
    su tabla de referencias.

Este archivo contiene la implementación de:
    - Patrón creacional Singleton: __new__ guarda la única instancia en el
      atributo de clase _instancia y siempre devuelve esa misma; __init__ solo
      se ejecuta la primera vez (bandera _inicializado). Si se crea una segunda
      instancia con otro directorio, ese directorio se ignora.
    - Inyección de dependencias: esta instancia se inyecta en ServicioKhronoac
      y en los gestores, que la usan sin crearla.
    - Principios SOLID: SRP (toda la lectura y escritura de archivos está
      aquí).
"""

import csv
import json
from pathlib import Path
from typing import Any, Mapping, Optional
from xml.sax.saxutils import escape
import zipfile


class KhronoacPersistenciaDatos:
    _instancia: Optional["KhronoacPersistenciaDatos"] = None

    def __new__(cls, *args, **kwargs) -> "KhronoacPersistenciaDatos":
        if cls._instancia is None:
            cls._instancia = super().__new__(cls)
            cls._instancia._inicializado = False
        return cls._instancia

    def __init__(self, directorio_datos: Path) -> None:
        if getattr(self, "_inicializado", False):
            return

        self.__directorio_datos = Path(directorio_datos)
        self._inicializado = True

    def cargarDatos(self) -> dict[str, Any]:
        self.__directorio_datos.mkdir(parents=True, exist_ok=True)
        return {
            "docentes": self.leerSeccion("docentes", []),
            "asignaturas": self.leerSeccion("asignaturas", []),
            "espacios": self.leerSeccion("espacios", []),
            "ultimoHorario": self.leerSeccion("horario", None),
        }

    def guardarDatos(self, datos: Mapping[str, Any]) -> None:
        # Guarda las secciones principales en sus archivos JSON.
        self.guardarSeccion("docentes", datos["docentes"])
        self.guardarSeccion("asignaturas", datos["asignaturas"])
        self.guardarSeccion("espacios", datos["espacios"])
        self.guardarSeccion("horario", datos["ultimoHorario"])

    def guardarHorarioExportado(
        self,
        horario: Mapping[str, Any],
        nombre_archivo: str = "horario_exportado.json",
        ruta_destino: Path | str | None = None,
        formato: str | None = None,
    ) -> Path:
        if ruta_destino is not None:
            archivo = Path(ruta_destino)
            archivo.parent.mkdir(parents=True, exist_ok=True)
        else:
            self.__directorio_datos.mkdir(parents=True, exist_ok=True)
            archivo = self.__directorio_datos / nombre_archivo

        ext = (formato or archivo.suffix.lstrip(".") or "json").strip().lower()
        if not archivo.suffix:
            archivo = archivo.with_suffix(f".{ext}")

        datos_exportar = dict(horario)
        sesiones = list(datos_exportar.get("sesiones") or [])

        if ext == "csv":
            self._exportarCsv(archivo, datos_exportar, sesiones)
        elif ext in ("xlsx", "excel"):
            if archivo.suffix.lower() != ".xlsx":
                archivo = archivo.with_suffix(".xlsx")
            self._exportarXlsx(archivo, datos_exportar, sesiones)
        elif ext == "pdf":
            self._exportarPdf(archivo, datos_exportar, sesiones)
        else:
            with archivo.open("w", encoding="utf-8") as salida:
                json.dump(datos_exportar, salida, ensure_ascii=False, indent=2)
        return archivo

    @staticmethod
    def _filasExportacion(
        datos: Mapping[str, Any], sesiones: list[Mapping[str, Any]]
    ) -> tuple[list[str], list[list[str]]]:
        encabezados = [
            "Identificador",
            "Periodo",
            "Dia",
            "Inicio",
            "Fin",
            "Asignatura",
            "Paralelo",
            "Nivel",
            "Estudiantes",
            "Docente",
            "Espacio",
        ]
        identificador = str(datos.get("identificador") or "")
        periodo = str(datos.get("periodo") or "")
        filas = [
            [
                identificador,
                periodo,
                str(s.get("dia", "")),
                str(s.get("inicio", "")),
                str(s.get("fin", "")),
                str(s.get("asignatura", "")),
                str(s.get("paralelo", "")),
                str(s.get("nivel", "")),
                str(s.get("estudiantes", "")),
                str(s.get("docente", "")),
                str(s.get("espacio", "")),
            ]
            for s in sesiones
        ]
        return encabezados, filas

    def _exportarCsv(
        self,
        archivo: Path,
        datos: Mapping[str, Any],
        sesiones: list[Mapping[str, Any]],
    ) -> None:
        encabezados, filas = self._filasExportacion(datos, sesiones)
        with archivo.open("w", encoding="utf-8-sig", newline="") as salida:
            escritor = csv.writer(salida)
            escritor.writerow(encabezados)
            escritor.writerows(filas)

    def _exportarXlsx(
        self,
        archivo: Path,
        datos: Mapping[str, Any],
        sesiones: list[Mapping[str, Any]],
    ) -> None:
        # Genera un archivo Excel .xlsx nativo sin dependencias externas.
        encabezados, filas = self._filasExportacion(datos, sesiones)
        todas = [encabezados, *filas]
        filas_xml: list[str] = []
        for idx_fila, fila in enumerate(todas, start=1):
            celdas: list[str] = []
            for idx_col, valor in enumerate(fila, start=1):
                ref = f"{chr(64 + idx_col)}{idx_fila}"
                celdas.append(
                    f'<c r="{ref}" t="inlineStr"><is><t>{escape(str(valor))}</t></is></c>'
                )
            filas_xml.append(f'<row r="{idx_fila}">{"".join(celdas)}</row>')

        sheet_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            f"<sheetData>{''.join(filas_xml)}</sheetData>"
            "</worksheet>"
        )
        workbook_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
            '<sheets><sheet name="Horario" sheetId="1" r:id="rId1"/></sheets>'
            "</workbook>"
        )
        rels_root = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            "</Relationships>"
        )
        rels_wb = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
            "</Relationships>"
        )
        content_types = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            "</Types>"
        )
        with zipfile.ZipFile(archivo, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types)
            zf.writestr("_rels/.rels", rels_root)
            zf.writestr("xl/workbook.xml", workbook_xml)
            zf.writestr("xl/_rels/workbook.xml.rels", rels_wb)
            zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)

    def _exportarPdf(
        self,
        archivo: Path,
        datos: Mapping[str, Any],
        sesiones: list[Mapping[str, Any]],
    ) -> None:
        # Genera un PDF 1.4 válido sin dependencias externas.
        titulo = (
            f"Horario {datos.get('identificador', '')} - Periodo: {datos.get('periodo', '')}"
        ).strip()
        lineas = [titulo, "-" * 78]
        for s in sesiones:
            lineas.append(
                f"{s.get('dia', '')} {s.get('inicio', '')}-{s.get('fin', '')} | "
                f"{s.get('asignatura', '')} ({s.get('paralelo', '')}) | "
                f"Aula: {s.get('espacio', '')} | Doc: {s.get('docente', '')}"
            )
        if len(lineas) == 2:
            lineas.append("Sin sesiones planificadas.")

        def limpiar_pdf(texto: str) -> str:
            ascii_txt = texto.encode("latin-1", errors="replace").decode("latin-1")
            return ascii_txt.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

        ops = ["BT", "/F1 10 Tf", "40 760 Td"]
        for i, linea in enumerate(lineas[:52]):
            if i > 0:
                ops.append("0 -13 Td")
            ops.append(f"({limpiar_pdf(linea)}) Tj")
        ops.append("ET")
        stream_bytes = "\n".join(ops).encode("latin-1")

        objetos = [
            b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
            b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
            b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj\n",
            b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
            f"5 0 obj << /Length {len(stream_bytes)} >> stream\n".encode("ascii")
            + stream_bytes
            + b"\nendstream endobj\n",
        ]
        pdf = bytearray(b"%PDF-1.4\n")
        offsets = [0]
        for obj in objetos:
            offsets.append(len(pdf))
            pdf.extend(obj)
        xref_pos = len(pdf)
        pdf.extend(f"xref\n0 {len(offsets)}\n".encode("ascii"))
        pdf.extend(b"0000000000 65535 f \n")
        for off in offsets[1:]:
            pdf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
        pdf.extend(
            f"trailer << /Size {len(offsets)} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
                "ascii"
            )
        )
        archivo.write_bytes(bytes(pdf))

    def leerSeccion(self, nombre: str, por_defecto: Any) -> Any:
        archivo = self.__directorio_datos / f"{nombre}.json"
        if not archivo.exists():
            return por_defecto
        try:
            with archivo.open("r", encoding="utf-8") as entrada:
                return json.load(entrada)
        except (OSError, json.JSONDecodeError):
            return por_defecto

    def guardarSeccion(self, nombre: str, contenido: Any) -> None:
        self.__directorio_datos.mkdir(parents=True, exist_ok=True)
        archivo = self.__directorio_datos / f"{nombre}.json"
        temporal = self.__directorio_datos / f"{nombre}.tmp"
        with temporal.open("w", encoding="utf-8") as salida:
            json.dump(contenido, salida, ensure_ascii=False, indent=2)
        temporal.replace(archivo)