---
name: gespro-workload-capacity
description: Analiza la carga y la capacidad del equipo en Redmine/GESPRO (tareas abiertas y vencidas por persona, horas estimadas frente a invertidas, imputaciones de tiempo). Úsala cuando pidan quién está sobrecargado, cómo repartir tareas, cuántas horas se han imputado o revisar el esfuerzo de un proyecto.
license: MIT
compatibility: Requiere el servidor MCP gespro-mcp conectado (GESPRO_URL y GESPRO_API_KEY). Esta skill solo lee.
metadata:
  mcp-server: gespro-mcp
  version: "1.0"
---

# Carga y capacidad del equipo

## Cuándo usarla
Preguntas sobre reparto de trabajo y esfuerzo. El objetivo es equilibrar la carga, no vigilar a las personas.

## Pasos
1. **Carga por persona.** `get_workload(project_id)`: abiertas, vencidas y horas estimadas e invertidas por miembro.
2. **Detalle de una persona.** `get_member_status(project_id, user_id)`, o `get_all_members_status(project_id)` para todo el equipo. Para saber qué tiene asignado, `get_member_tasks`.
3. **Tiempo imputado.** `get_time_entries(project_id, from_date, to_date, user_id, limit=100)`; las fechas van como `YYYY-MM-DD`. Define siempre un periodo.
4. **Equilibrio.** Compara abiertas y vencidas entre personas y busca desviaciones llamativas respecto a la mediana del equipo.
5. **Entrega** la desviación principal con su dato, el efecto probable (retrasos) y una redistribución propuesta, marcada como propuesta.

## Reglas
- **Las horas imputadas no son productividad.** Dependen de la disciplina de imputación. Si falta tiempo registrado, di que faltan datos antes de concluir que no se trabajó.
- Compara horas estimadas con invertidas solo en tareas que tengan ambas cifras.
- Un miembro con pocas tareas puede dedicar su tiempo a otros proyectos. Confirma antes de proponer moverle trabajo.
- Los datos por persona son sensibles: preséntalos a quien gestiona el equipo, no los publiques.
- `get_time_entries` sin filtros puede ser muy grande: acota siempre por proyecto, fechas o usuario.

## Ejemplo
Petición: "¿quién está más cargado en el proyecto 16?"
1. `get_workload(16)` → una persona concentra más del doble de abiertas que la mediana, con 5 vencidas.
2. Respuesta: carga desbalanceada en esa persona (dato). Propuesta: reasignar 3 tareas no vencidas a quien menos tiene, previa confirmación de disponibilidad.
