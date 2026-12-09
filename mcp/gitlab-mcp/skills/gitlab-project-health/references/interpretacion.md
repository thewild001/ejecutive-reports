# Cómo interpretar la salud de un proyecto

Umbrales que usa la suite de reportes de este repositorio (`gitlab/portfolio_report.py`):

| Puntuación | Estado |
|------------|--------|
| 75 o más | Buena |
| 60 a 74 | Regular |
| Menos de 60 | Crítica |

## Señales y lectura

| Señal | Qué suele indicar | Qué comprobar antes de concluir |
|-------|-------------------|---------------------------------|
| Tasa de éxito de pipelines baja | Pruebas inestables o configuración rota | Si los fallos se concentran en un job o en una rama |
| Pipelines muy largos | Falta de caché o de paralelismo | Duración por job, no solo la media |
| Muchas ramas stale | Trabajo abandonado o falta de limpieza tras merge | Si hay una política de borrado automático de ramas |
| Issues abiertos sin respuesta | Falta de triaje | Si el proyecto usa issues o el trabajo vive en otra herramienta |
| MRs abiertos mucho tiempo | Cuello de botella en la revisión | `analizar_tiempo_revision_mr` |
| Factor bus de 1 | Todo el código depende de una persona | Periodo analizado: un proyecto nuevo siempre empieza así |
| Último commit antiguo | Proyecto inactivo | Si es estable a propósito (mantenimiento) |

## Advertencias
- La puntuación es una heurística de ayuda, no una evaluación del equipo.
- El periodo importa: la suite de reportes cuenta commits en una ventana corta (2 días por defecto), así que una semana sin actividad puntual no es un problema.
- Compara siempre con el historial del mismo proyecto antes que con otros proyectos.
