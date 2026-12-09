---
name: gitlab-project-health
description: Diagnostica la salud de un proyecto GitLab (pipelines, ramas obsoletas, issues, merge requests y actividad reciente) y explica qué corregir primero. Úsala cuando pidan "cómo está el proyecto X", un chequeo de salud, una revisión técnica previa a un informe o saber si un repositorio está descuidado.
license: MIT
compatibility: Requiere el servidor MCP gitlab-mcp conectado (GITLAB_URL y GITLAB_TOKEN con scope read_api). Solo lectura.
metadata:
  mcp-server: gitlab-mcp
  version: "1.0"
---

# Salud de un proyecto GitLab

## Cuándo usarla
Una persona quiere saber si un repositorio está sano, qué le falla o qué atender primero. Para comparar varios proyectos usa `gitlab-portfolio-overview`; para el flujo de revisión de código, `gitlab-delivery-flow`.

## Pasos
1. **Identifica el proyecto.** `project_id` acepta el id numérico o la ruta (`grupo/subgrupo/proyecto`). Si solo hay un nombre, llama a `list_projects` con `search` y confirma cuál es cuando haya más de una coincidencia.
2. **Panorama.** Llama a `reporte_salud_proyecto`. Devuelve la puntuación de 0 a 100 y las alertas; es la base de todo el diagnóstico.
3. **Profundiza solo donde la puntuación o las alertas lo pidan:**
   - Pipelines con fallos o lentos: `analizar_rendimiento_pipelines`.
   - Ramas abandonadas: `detectar_ramas_stale` (parámetro `days_threshold`, por defecto 60).
   - Issues sin atender: `analizar_ciclo_vida_issues`.
   - MRs acumulados: `analizar_merge_requests`.
   - Dependencia de pocas personas: `analizar_distribucion_codigo_y_silos`.
4. **Interpreta con los umbrales** de [references/interpretacion.md](references/interpretacion.md): buena desde 75, regular desde 60, crítica por debajo.
5. **Entrega** el resultado como: veredicto en una línea, las dos o tres causas principales con su dato, y una acción concreta por causa.

## Reglas
- Separa lo que dicen los datos de lo que infieres. "Pipelines fallan un 40 %" es dato; "falta cobertura de pruebas" es hipótesis.
- Si una herramienta devuelve vacío o error de permisos, dilo. Un proyecto sin pipelines no tiene "0 % de éxito": no tiene CI.
- No ejecutes las seis herramientas por rutina. Cada llamada consume cuota de la API y, en proyectos grandes, tiempo.
- Cuando `GITLAB_PROJECT_FILTER` está activo, los proyectos fuera de la lista no aparecen: no concluyas que no existen.

## Ejemplo
Petición: "¿cómo está `plataforma/api`?"
1. `reporte_salud_proyecto(project_id="plataforma/api")` → 58/100, con alertas de ramas y pipelines.
2. `analizar_rendimiento_pipelines` y `detectar_ramas_stale` para confirmar ambas alertas.
3. Respuesta: crítica (58). Causa 1: tasa de éxito de pipelines baja (dato). Causa 2: ramas sin commits desde hace más de 60 días (dato). Acciones: estabilizar el pipeline principal; archivar o borrar las ramas listadas.
