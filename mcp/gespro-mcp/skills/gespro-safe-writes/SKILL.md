---
name: gespro-safe-writes
description: Protocolo para modificar datos en Redmine/GESPRO con seguridad (crear tareas, cambiar estado, asignado, avance o fecha, añadir comentarios e imputar horas). Úsala siempre antes de llamar a create_issue, update_issue, add_note o log_time, o cuando pidan crear, cerrar, reasignar, replanificar, comentar o imputar tiempo en una tarea.
license: MIT
compatibility: Requiere el servidor MCP gespro-mcp conectado con una clave API cuyo usuario tenga permisos de escritura en el proyecto. Las herramientas de esta skill modifican datos.
metadata:
  mcp-server: gespro-mcp
  version: "1.0"
---

# Escrituras seguras en GESPRO

Estas cuatro herramientas cambian datos reales y visibles para todo el equipo. Los cambios en Redmine no se deshacen con un clic.

## Herramientas

| Herramienta | Efecto | Campos clave |
|-------------|--------|--------------|
| `create_issue` | Crea una tarea | `project_id`, `subject`; opcionales `description`, `tracker_id`, `priority_id`, `assigned_to_id`, `due_date` |
| `update_issue` | Cambia campos | `issue_id`; opcionales `status_id`, `assigned_to_id`, `done_ratio` (0 a 100), `due_date`, `subject` |
| `add_note` | Añade un comentario | `issue_id`, `notes` |
| `log_time` | Imputa horas | `issue_id`, `hours`; opcionales `activity_id`, `comments`, `spent_on` (hoy por defecto) |

Las fechas van como `YYYY-MM-DD`.

## Protocolo

1. **Resuelve los ids con catálogos, nunca los adivines.** Estados con `get_issue_statuses`, trackers con `get_trackers`, prioridades con `get_priorities`, personas con `get_users` o `get_project_members(project_id)`. Los ids cambian entre instancias.
2. **Lee antes de cambiar.** En `update_issue`, `add_note` y `log_time` llama primero a `get_issue_details(issue_id)` para confirmar que es la tarea correcta y ver su estado actual.
3. **Muestra el cambio exacto y pide confirmación.** Por ejemplo: "Voy a cambiar la tarea 42 'Revisar informe' de 'Nueva' a 'En curso' y el avance de 0 a 50. ¿Lo hago?" Sin un sí explícito, no escribas.
4. **Una operación por confirmación.** En cambios en lote, lista las tareas afectadas y confirma el conjunto una vez. Si el lote es mayor de unas 10 tareas, propón ejecutarlo por tramos.
5. **Ejecuta y verifica.** Tras la llamada, comprueba el resultado devuelto (la tarea actualizada) y compáralo con lo prometido. Informa de lo que cambió de verdad.
6. **Si falla, no reintentes a ciegas.** Lee el error: puede ser de permisos, de validación o de filtro de proyectos (`GESPRO_PROJECT_FILTER`). Un reintento tras un fallo ambiguo puede duplicar una tarea o una imputación.

## Reglas
- No inventes datos: sin `subject` claro no hay `create_issue`.
- Los comentarios (`add_note`) quedan firmados por el usuario de la clave API. No escribas en nombre de otra persona sin decirlo.
- Para `log_time`, confirma las horas y la fecha. Un error de unidad (minutos por horas) es el fallo más común.
- No cierres tareas por inferencia ("parece terminada"): pide confirmación a quien la lleva.
- No hay herramienta para borrar: no ofrezcas borrar ni prometas deshacer. Para corregir un error, usa `update_issue` o `add_note` y deja constancia.

## Ejemplo
Petición: "cierra la tarea 42 y comenta que se entregó".
1. `get_issue_details(42)` → estado "En curso". `get_issue_statuses` → "Cerrada" = id 5.
2. Pregunta: "¿Cambio la tarea 42 a 'Cerrada' (avance 100) y añado el comentario 'Entregado'?"
3. Con el sí: `update_issue(issue_id=42, status_id=5, done_ratio=100)` y `add_note(issue_id=42, notes="Entregado")`. Informa del estado final devuelto.
