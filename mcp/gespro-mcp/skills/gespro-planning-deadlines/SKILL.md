---
name: gespro-planning-deadlines
description: Revisa la planificación de un proyecto Redmine/GESPRO (versiones o hitos, vencimientos próximos y dependencias entre tareas). Úsala cuando pidan el roadmap, qué vence esta semana o el próximo mes, el estado de una versión o hito, o el impacto de una tarea que bloquea a otras.
license: MIT
compatibility: Requiere el servidor MCP gespro-mcp conectado (GESPRO_URL y GESPRO_API_KEY). Esta skill solo lee.
metadata:
  mcp-server: gespro-mcp
  version: "1.0"
---

# Planificación y vencimientos

## Cuándo usarla
Mirar hacia delante: qué viene, qué hitos hay y qué puede romper el calendario. Para lo ya vencido usa `gespro-daily-pulse`.

## Pasos
1. **Hitos.** `get_versions(project_id)`: versiones con estado y fecha.
2. **Vencimientos próximos.** `get_upcoming_deadlines(project_id, days=14, limit=50)`: abiertas que vencen en los próximos días, ordenadas por fecha.
3. **Dependencias.** Para tareas críticas, `get_issue_details(issue_id)`: hijos, relaciones y número de comentarios. Una tarea que bloquea a otras pesa más que su propia fecha.
4. **Cruza con la carga.** Si hay muchos vencimientos de una misma persona, consulta `get_workload(project_id)` (ver `gespro-workload-capacity`).
5. **Entrega** una línea de tiempo corta (qué vence y cuándo), los puntos de riesgo y la decisión que habría que tomar antes de cada hito.

## Reglas
- Una tarea sin fecha límite no aparece en los vencimientos. Cuántas tareas abiertas no tienen fecha es un dato útil: dilo si es una parte relevante del trabajo.
- Una versión "abierta" con fecha pasada es una señal de planificación desactualizada, no necesariamente de retraso.
- No muevas fechas desde esta skill. Si hay que replanificar, sigue `gespro-safe-writes`.

## Ejemplo
Petición: "¿qué vence en los próximos 10 días en el proyecto 58?"
1. `get_upcoming_deadlines(58, days=10)` → 7 tareas, 3 de la misma persona el mismo día.
2. Respuesta: 7 vencimientos; el jueves se concentran 3 en una persona (riesgo). Propuesta: escalonar o reasignar una.
