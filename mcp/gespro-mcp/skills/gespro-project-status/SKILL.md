---
name: gespro-project-status
description: Genera el estado ejecutivo de un proyecto Redmine/GESPRO (avance por estado, tracker y prioridad, tiempo medio de cierre, equipo y riesgos). Úsala cuando pidan cómo va un proyecto, un resumen para dirección, un informe de situación o comparar el avance de varios proyectos.
license: MIT
compatibility: Requiere el servidor MCP gespro-mcp conectado (GESPRO_URL y GESPRO_API_KEY). Esta skill solo lee.
metadata:
  mcp-server: gespro-mcp
  version: "1.0"
---

# Estado ejecutivo de un proyecto

## Cuándo usarla
La audiencia quiere una foto del proyecto, no el seguimiento diario. Para el daily usa `gespro-daily-pulse`; para planificación y fechas, `gespro-planning-deadlines`.

## Pasos
1. **Proyecto.** `get_project(project_id)` y `get_project_members(project_id)` para nombre, estado y equipo. Si no sabes el id, `list_projects`.
2. **Reparto del trabajo.** `get_issues_by_status(project_id)`: conteos por estado, tracker y prioridad. De aquí salen el avance (cerradas sobre total) y dónde se acumula el trabajo abierto.
3. **Flujo.** `get_tracker_stats(project_id)`: abiertas, cerradas y tiempo medio de cierre por tracker.
4. **Riesgos.** `get_overdue_issues` y `get_stalled_issues` con `limit` bajo (10 a 20) para ejemplos. El conteo total importa más que la lista.
5. **Carga** (si el equipo es el tema). `get_workload(project_id)`; para más profundidad pasa a `gespro-workload-capacity`.
6. **Entrega** en este orden: veredicto de una línea, avance con su dato, tres riesgos principales con su dato, decisiones que necesita la dirección.

## Reglas
- Calcula el avance como cerradas entre total y di qué estados cuentan como cerrados. El servidor reconoce el estado cerrado de Redmine o, a falta de él, por nombre (closed, resolved, rejected, entre otros).
- Un estado con muchas tareas abiertas (por ejemplo "En revisión") es un cuello de botella probable. Nómbralo como hipótesis.
- El tiempo medio de cierre depende de las tareas ya cerradas: con pocas cerradas, no lo uses para predecir.
- Para varios proyectos, repite los pasos 2 y 3 en cada uno y presenta una tabla comparable (avance, vencidas, abiertas), no un párrafo por proyecto.

## Ejemplo
Petición: "estado del proyecto 58 para el comité".
1. `get_issues_by_status(58)` → 120 tareas, 78 cerradas.
2. `get_overdue_issues(58, limit=10)` → 9 vencidas en total.
3. Respuesta: "Avance 65 % (78 de 120). 9 vencidas, 5 de ellas en 'En revisión'. Decisión: asignar un segundo revisor."
