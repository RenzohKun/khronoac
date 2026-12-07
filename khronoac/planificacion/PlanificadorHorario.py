"""PlanificadorHorario.py: algoritmo que arma el horario sin cruces.

Qué hace:
    Calcula cuántos paralelos necesita cada asignatura según su demanda y la
    capacidad de los espacios aptos, y asigna a cada hora de clase un día, una
    hora y un espacio sin cruces de docente, paralelo, espacio ni nivel,
    respetando reglas pedagógicas (máximo de horas por día, bloques
    consecutivos y recesos).

Cómo lo hace:
    generarHorario() valida los datos, forma los paralelos y genera, para cada
    hora de clase, las franjas candidatas en las que el docente está
    disponible. asignarBloques() resuelve la asignación con backtracking
    (búsqueda recursiva con vuelta atrás): atiende primero las tareas con
    menos opciones, ordena los candidatos con la estrategia activa y tiene un
    límite de nodos para no buscar sin fin. Si hay problemas lanza
    DatosPlanificacionInvalidos o SinPlanificacionDisponible; si todo sale
    bien devuelve un ResultadoPlanificacion.

Este archivo contiene la implementación de:
    - Patrón de comportamiento Strategy (contexto): guarda una
      EstrategiaPlanificacion, la usa para ordenar candidatos y permite
      cambiarla con establecerEstrategia().
    - Uso del patrón creacional Prototype: crea las franjas candidatas
      clonando un prototipo de FranjaHoraria con clonar().
    - Polimorfismo: llama a estrategia.ordenarCandidatos() y a
      espacio.esAptoParaAsignatura() sin saber qué estrategia concreta es ni si
      el espacio es un aula o un Laboratorio.
    - Inyección de dependencias: la estrategia se recibe por constructor (si
      no se pasa, usa EstrategiaBalanceada) o con establecerEstrategia().
    - Principios SOLID: OCP (se cambia el criterio de ordenamiento sin
      modificar el algoritmo), DIP (depende de la abstracción
      EstrategiaPlanificacion) y SRP (solo calcula; no lee formularios ni
      construye el Horario).
"""

from __future__ import annotations

import math
from datetime import time
from typing import Any

from khronoac.modelos.EspacioFisico import EspacioFisico
from khronoac.modelos.FranjaHoraria import FranjaHoraria
from .EntradaPlanificacion import DatosPlanificacion
from .ErroresPlanificacion import DatosPlanificacionInvalidos, SinPlanificacionDisponible
from .EstrategiaPlanificacion import EstrategiaBalanceada, EstrategiaPlanificacion
from .ResultadoPlanificacion import ResultadoPlanificacion


class PlanificadorHorario:
    # Calcula paralelos y asigna sus franjas usando datos ya normalizados.
    def __init__(
        self,
        dias: tuple[str, ...],
        hora_inicio: int,
        hora_fin: int,
        limite_nodos: int = 250_000,
        estrategia: EstrategiaPlanificacion | None = None,
        max_horas_materia_dia: int = 2,
        max_horas_paralelo_dia: int = 6,
        max_horas_docente_dia: int = 6,
        max_bloques_consecutivos: int = 3,
        horas_receso: tuple[int, ...] = (),
    ) -> None:
        self.__dias = dias
        self.__hora_inicio = hora_inicio
        self.__hora_fin = hora_fin
        self.__limite_nodos = limite_nodos
        self.__estrategia: EstrategiaPlanificacion = estrategia or EstrategiaBalanceada()
        self.__max_horas_materia_dia = max_horas_materia_dia
        self.__max_horas_paralelo_dia = max_horas_paralelo_dia
        self.__max_horas_docente_dia = max_horas_docente_dia
        self.__max_bloques_consecutivos = max_bloques_consecutivos
        self.__horas_receso = set(horas_receso)

    @property
    def estrategia(self) -> EstrategiaPlanificacion:
        return self.__estrategia

    def establecerEstrategia(self, estrategia: EstrategiaPlanificacion) -> None:
        if not isinstance(estrategia, EstrategiaPlanificacion):
            raise TypeError("La estrategia debe implementar EstrategiaPlanificacion.")
        self.__estrategia = estrategia

    @staticmethod
    def _resolverCedulaParalelo(entrada: Any, indice: int) -> str:
        por_paralelo = getattr(entrada, "docentesPorParalelo", None) or {}
        letra = chr(64 + indice) if 1 <= indice <= 26 else ""
        return str(
            por_paralelo.get(str(indice))
            or por_paralelo.get(letra)
            or entrada.docenteCedula
        )

    @staticmethod
    def _excedeConsecutivos(horas_ocupadas: set[int], nueva_hora: int, limite: int) -> bool:
        if limite < 1:
            return False
        consecutivos = 1
        h = nueva_hora - 1
        while h in horas_ocupadas:
            consecutivos += 1
            h -= 1
        h = nueva_hora + 1
        while h in horas_ocupadas:
            consecutivos += 1
            h += 1
        return consecutivos > limite

    def generarHorario(
        self,
        datos: DatosPlanificacion,
        minimo: int,
    ) -> ResultadoPlanificacion:
        # Recibe la entrada normalizada y devuelve el resultado del algoritmo.
        docentes = datos.docentes
        espacios = datos.espacios
        secciones: list[dict[str, Any]] = []
        tareas: list[dict[str, Any]] = []
        problemas: list[str] = []
        prototipo_bloque = FranjaHoraria("Lunes", time(0), time(1))

        for entrada in datos.asignaturas:
            asignatura = entrada.asignatura
            docente_base = docentes.get(entrada.docenteCedula)
            if docente_base is None:
                problemas.append(
                    f"{asignatura.nombreAsignatura}: el docente registrado ya no existe."
                )
                continue

            espacios_validos = [
                (codigo, espacio)
                for codigo, espacio in espacios.items()
                if espacio.capacidadMaxima >= minimo
                and espacio.esAptoParaAsignatura(asignatura)
            ]
            if not espacios_validos:
                tipo = "laboratorio" if asignatura.requiereLaboratorio() else "aula"
                problemas.append(
                    f"{asignatura.nombreAsignatura}: no hay {tipo} con capacidad"
                    f" de al menos {minimo}."
                )
                continue

            demanda = entrada.demandaEstimada
            capacidad_maxima = max(
                espacio.capacidadMaxima for _, espacio in espacios_validos
            )
            cantidad_paralelos = math.ceil(demanda / capacidad_maxima)
            tamanos = [demanda // cantidad_paralelos] * cantidad_paralelos
            for indice in range(demanda % cantidad_paralelos):
                tamanos[indice] += 1

            if min(tamanos) < minimo:
                problemas.append(
                    f"{asignatura.nombreAsignatura}: con demanda {demanda},"
                    f" capacidad {capacidad_maxima} y mínimo {minimo}, no se"
                    " pueden formar paralelos válidos."
                )
                continue

            nivel_asignatura = getattr(entrada, "nivel", "") or ""

            for indice, cantidad in enumerate(tamanos, start=1):
                nombre_paralelo = f"{asignatura.nombreAsignatura} {indice}"
                cedula_paralelo = self._resolverCedulaParalelo(entrada, indice)
                docente = docentes.get(cedula_paralelo)
                if docente is None:
                    problemas.append(
                        f"{nombre_paralelo}: el docente asignado ({cedula_paralelo}) ya no existe."
                    )
                    continue

                seccion = {
                    "asignatura": asignatura.nombreAsignatura,
                    "nombreParalelo": nombre_paralelo,
                    "numero": indice,
                    "nivel": nivel_asignatura,
                    "demanda": cantidad,
                    "cupoMaximo": capacidad_maxima,
                    "docenteCedula": cedula_paralelo,
                    "horas": asignatura.obtenerHorasTotales(),
                    "requiereLaboratorio": asignatura.requiereLaboratorio(),
                }
                secciones.append(seccion)

                for numero_hora in range(1, asignatura.obtenerHorasTotales() + 1):
                    candidatos = []
                    for dia in self.__dias:
                        for hora in range(self.__hora_inicio, self.__hora_fin):
                            franja = prototipo_bloque.clonar(
                                nuevoDia=dia,
                                nuevaHoraInicio=time(hora),
                                nuevaHoraFin=time(hora + 1),
                            )
                            if not docente.verificarDisponibilidad(franja):
                                continue
                            for codigo, espacio in espacios_validos:
                                if espacio.capacidadMaxima >= cantidad:
                                    candidatos.append((dia, hora, codigo))
                    if not candidatos:
                        problemas.append(
                            f"{nombre_paralelo}, bloque {numero_hora}: el docente"
                            " no tiene disponibilidad en las horas laborables."
                        )
                    tareas.append({
                        "seccion": seccion,
                        "numeroHora": numero_hora,
                        "franjasCandidatas": candidatos,
                    })

        if problemas:
            raise DatosPlanificacionInvalidos("\n".join(problemas))

        resultado = self.asignarBloques(tareas, espacios)
        if resultado is None:
            raise SinPlanificacionDisponible(
                "No se pudieron ubicar todas las horas sin cruces. Revisa"
                " disponibilidades, número de aulas y horas requeridas."
            )

        resultado.sort(
            key=lambda sesion: (
                self.__dias.index(sesion["dia"]),
                sesion["inicio"],
                sesion["asignatura"],
                sesion["numeroParalelo"],
            )
        )
        return ResultadoPlanificacion(
            paralelos=secciones,
            sesiones=[
                {clave: valor for clave, valor in sesion.items() if clave != "franja"}
                for sesion in resultado
            ],
            estadisticas={"minimoEstudiantes": minimo, "bloqueMinutos": 60},
            franjasSinConflicto=not self.tieneConflicto(resultado),
        )

    def asignarBloques(
        self,
        tareas: list[dict[str, Any]],
        espacios: dict[str, EspacioFisico],
    ) -> list[dict[str, Any]] | None:
        # Busca una asignación de franjas sin cruces entre recursos, paralelos ni cohortes/niveles,
        # respetando reglas pedagógicas de carga diaria, bloques consecutivos y recesos.
        resultado: list[dict[str, Any]] = []
        docentes_ocupados: set[tuple[str, str, int]] = set()
        paralelos_ocupados: set[tuple[str, str, int]] = set()
        niveles_ocupados: set[tuple[str, int, str, int]] = set()
        carga_docente_dia: dict[tuple[str, str], int] = {}
        carga_paralelo_dia: dict[tuple[str, str], int] = {}
        horas_materia_dia: dict[tuple[str, str], int] = {}
        horas_docente_dia: dict[tuple[str, str], set[int]] = {}
        horas_paralelo_dia: dict[tuple[str, str], set[int]] = {}
        sesiones_por_dia = dict.fromkeys(self.__dias, 0)
        nodos = 0
        prototipo = FranjaHoraria("Lunes", time(0), time(1))

        def buscar(indice: int) -> bool:
            nonlocal nodos
            nodos += 1
            if nodos > self.__limite_nodos:
                return False
            if indice == len(tareas):
                return True

            tarea = tareas[indice]
            seccion = tarea["seccion"]
            nivel = (seccion.get("nivel") or "").strip().casefold()
            candidatos = self.__estrategia.ordenarCandidatos(
                tarea["franjasCandidatas"],
                sesiones_por_dia,
                self.__dias,
            )

            for dia, hora, codigo in candidatos:
                if hora in self.__horas_receso:
                    continue

                clave_docente = (seccion["docenteCedula"], dia, hora)
                clave_paralelo = (seccion["nombreParalelo"], dia, hora)
                clave_nivel = (nivel, seccion["numero"], dia, hora) if nivel else None
                espacio = espacios[codigo]

                if clave_docente in docentes_ocupados or clave_paralelo in paralelos_ocupados:
                    continue
                if clave_nivel is not None and clave_nivel in niveles_ocupados:
                    continue

                clave_doc_dia = (seccion["docenteCedula"], dia)
                clave_par_dia = (seccion["nombreParalelo"], dia)
                limite_materia = max(
                    self.__max_horas_materia_dia,
                    math.ceil(seccion["horas"] / max(1, len(self.__dias))),
                )
                if horas_materia_dia.get(clave_par_dia, 0) >= limite_materia:
                    continue
                if carga_paralelo_dia.get(clave_par_dia, 0) >= self.__max_horas_paralelo_dia:
                    continue
                if carga_docente_dia.get(clave_doc_dia, 0) >= self.__max_horas_docente_dia:
                    continue
                if self._excedeConsecutivos(
                    horas_paralelo_dia.get(clave_par_dia, set()),
                    hora,
                    self.__max_bloques_consecutivos,
                ):
                    continue
                if self._excedeConsecutivos(
                    horas_docente_dia.get(clave_doc_dia, set()),
                    hora,
                    self.__max_bloques_consecutivos,
                ):
                    continue

                franja = prototipo.clonar(
                    nuevoDia=dia,
                    nuevaHoraInicio=time(hora),
                    nuevaHoraFin=time(hora + 1),
                )
                if not espacio.estaDisponible(franja) or not espacio.reservarFranja(franja):
                    continue

                docentes_ocupados.add(clave_docente)
                paralelos_ocupados.add(clave_paralelo)
                if clave_nivel is not None:
                    niveles_ocupados.add(clave_nivel)
                sesiones_por_dia[dia] += 1
                carga_docente_dia[clave_doc_dia] = carga_docente_dia.get(clave_doc_dia, 0) + 1
                carga_paralelo_dia[clave_par_dia] = carga_paralelo_dia.get(clave_par_dia, 0) + 1
                horas_materia_dia[clave_par_dia] = horas_materia_dia.get(clave_par_dia, 0) + 1
                horas_docente_dia.setdefault(clave_doc_dia, set()).add(hora)
                horas_paralelo_dia.setdefault(clave_par_dia, set()).add(hora)
                resultado.append({
                    "dia": dia,
                    "inicio": f"{hora:02d}:00",
                    "fin": f"{hora + 1:02d}:00",
                    "asignatura": seccion["asignatura"],
                    "paralelo": seccion["nombreParalelo"],
                    "numeroParalelo": seccion["numero"],
                    "nivel": seccion.get("nivel", ""),
                    "estudiantes": seccion["demanda"],
                    "docente": seccion["docenteCedula"],
                    "espacio": codigo,
                    "franja": franja,
                })

                if buscar(indice + 1):
                    return True

                resultado.pop()
                sesiones_por_dia[dia] -= 1
                carga_docente_dia[clave_doc_dia] -= 1
                carga_paralelo_dia[clave_par_dia] -= 1
                horas_materia_dia[clave_par_dia] -= 1
                horas_docente_dia[clave_doc_dia].remove(hora)
                horas_paralelo_dia[clave_par_dia].remove(hora)
                docentes_ocupados.remove(clave_docente)
                paralelos_ocupados.remove(clave_paralelo)
                if clave_nivel is not None:
                    niveles_ocupados.remove(clave_nivel)
                espacio.liberarFranja(franja)

            return False

        tareas.sort(key=lambda tarea: len(tarea["franjasCandidatas"]))
        return resultado if buscar(0) else None

    def tieneConflicto(self, sesiones: list[dict[str, Any]]) -> bool:
        # Verifica que una sesión no repita recurso, nivel/cohorte, día y hora.
        ocupaciones: set[tuple[str, str, str]] = set()
        for sesion in sesiones:
            for recurso in ("docente", "espacio", "paralelo"):
                valor = sesion[recurso] if recurso != "paralelo" else sesion["paralelo"]
                clave = (recurso, valor, sesion["dia"] + sesion["inicio"])
                if clave in ocupaciones:
                    return True
                ocupaciones.add(clave)
            nivel = (sesion.get("nivel") or "").strip().casefold()
            if nivel:
                clave_nivel = ("nivel", f"{nivel}:{sesion.get('numeroParalelo')}", sesion["dia"] + sesion["inicio"])
                if clave_nivel in ocupaciones:
                    return True
                ocupaciones.add(clave_nivel)
        return False