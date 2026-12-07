# Khronoac

Khronoac es un programa orientado a la optimización y automatización en la creación de horarios académicos. Este programa abarcara desde la estimación de la demanda estudiantil y la proyección de paralelos, hasta la asignación optima de docentes, asignaturas, aulas y franjas horarias, reduciendo el margen de error humano y optimizando el tiempo de elaboración.

## 👤 Integrantes del proyecto
* Anchundia Vera Anthony Alexander
* Bailón Paredes Francis Joseph
* Pinoargote Holguin Carlos Alfredo
* Pacheco Olivo Enoc Elias
* Zambrano López Roberto Geovanny

## Asignatura

Programación Orientado a Objetos

## Profesor

Mgtr. Ormaza Sabando Jharol Antonio

## Periodo academico

2026-2

## Estructura del proyecto

```
khronoac/                      (raíz del repositorio)
├── main.py                    Punto de entrada: ventana principal y controlador
├── khronoac/                  Código fuente (paquete Python)
│   ├── abstraccion/           Interfaces abstractas (IFranjaHoraria)
│   ├── modelos/               Clases de dominio (Docente, Asignatura, EspacioFisico, ...)
│   ├── fabrica_espacios/      Factory de espacios físicos y laboratorios
│   ├── persistencia/          Lectura/escritura de JSON y exportación de horarios
│   ├── planificacion/         Algoritmo, Strategy, Builder y Observer del horario
│   ├── gestion/               Gestores de catálogos
│   │   ├── docentes/
│   │   ├── asignaturas/
│   │   └── espacios/
│   ├── aplicacion/            Servicio de aplicación (coordina datos y horarios)
│   └── interfaz/              Interfaz gráfica Tkinter
├── datos/                     Datos JSON que usa y guarda la aplicación
├── assets/                    Recursos (icono de la aplicación)
├── docs/                      Documentación
│   └── diagramas/             Versiones del diagrama de clases (JPG y PlantUML)
└── tests/                     Pruebas unitarias
```

## Cómo ejecutar

Requiere Python 3.10 o superior (con Tkinter). Desde la raíz del repositorio:

```
python main.py
```

## Cómo ejecutar las pruebas

```
python -m unittest discover -s tests -t .
```
