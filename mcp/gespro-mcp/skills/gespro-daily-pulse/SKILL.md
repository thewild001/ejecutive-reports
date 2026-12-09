---
name: gespro-daily-pulse
description: Prepara el pulso diario de un proyecto Redmine/GESPRO (tareas vencidas, actividad reciente y tareas estancadas) para una reunión diaria o un seguimiento rápido. Úsala cuando pidan el daily, qué se movió ayer, qué está vencido o bloqueado, o riesgos de estancamiento de un proyecto.
license: MIT
compatibility: Requiere el servidor MCP gespro-mcp conectado (GESPRO_URL y GESPRO_API_KEY). Esta skill solo lee.
metadata:
  mcp-server: gespro-mcp
  version: "1.0"
---

# Pulso diario de un proyecto

## Cuándo usarla
Seguimiento corto y frecuente: qué cambió, qué está tarde y qué lleva demasiado sin tocarse. Para un estado ejecutivo completo usa `gespro-project-status`.

## Pasos
1. **Identifica el proyecto.** Las herramientas reciben `project_id` numérico. Si solo hay un nombre, llama a `list_projects` y confirma cuál es cuando haya varias coincidencias.
2. **Actividad reciente.** `get_recent_activity(project_id, days=7)`: tareas creadas, cerradas y actualizadas. Para un daily usa `days=1` o `days=2`.
3. **Vencidas.** `get_overdue_issues(project_id, limit=50)`: abiertas con fecha límite anterior a hoy.
4. **Estancadas.** `get_stalled_issues(project_id, days=14, limit=50)`: abiertas sin actualización en ese plazo.
5. **Detalle puntual.** Para una tarea concreta que merezca explicación, `get_issue_details(issue_id)` (subtareas, relaciones y número de comentarios).
6. **Entrega** en este orden: lo vencido (con persona asignada y días de retraso), lo estancado, lo que avanzó. Termina con una pregunta o decisión por cada riesgo.

## Reglas
- Una tarea puede estar a la vez vencida y estancada: cuéntala una sola vez.
- "Sin actualizar" no es lo mismo que "sin avanzar": alguien puede trabajarla sin escribir en Redmine. Preséntalo como riesgo, no como acusación.
- No cierres ni cambies tareas desde un daily. Si hay que hacerlo, sigue `gespro-safe-writes` y confirma con la persona.
- Con `GESPRO_PROJECT_FILTER` activo, los proyectos fuera de la lista dan un error explícito: no es un fallo del servidor.

## Ejemplo
Petición: "prepárame el daily del proyecto 16".
1. `get_recent_activity(project_id=16, days=1)`.
2. `get_overdue_issues(project_id=16)` y `get_stalled_issues(project_id=16, days=7)`.
3. Respuesta: "Ayer se cerraron 3 y se crearon 2. Vencidas: 4 (la más antigua, 12 días, asignada a X). Estancadas: 2. Decisión pendiente: reasignar la tarea 123."
