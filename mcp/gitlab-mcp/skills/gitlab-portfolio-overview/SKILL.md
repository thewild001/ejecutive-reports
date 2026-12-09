---
name: gitlab-portfolio-overview
description: Resume el estado de muchos proyectos GitLab a la vez (un grupo con sus subgrupos o toda la instancia), los ordena por riesgo y señala cuáles atender. Úsala cuando pidan una vista ejecutiva, el pulso del equipo u organización, comparar repositorios, o preparar un informe de varios proyectos.
license: MIT
compatibility: Requiere el servidor MCP gitlab-mcp conectado (GITLAB_URL y GITLAB_TOKEN con scope read_api). Solo lectura. Con GITLAB_PROJECT_FILTER solo ve los proyectos permitidos.
metadata:
  mcp-server: gitlab-mcp
  version: "1.0"
---

# Panorama de varios proyectos GitLab

## Cuándo usarla
La pregunta abarca varios repositorios: "cómo vamos en el grupo X", "qué proyectos están en riesgo", "dame el estado de todo". Para un solo proyecto usa `gitlab-project-health`.

## Pasos
1. **Elige el alcance.**
   - Un grupo conocido: `analizar_grupo_salud(group_id=..., max_proyectos=20, min_actividad_dias=30)`. Incluye subgrupos.
   - Toda la instancia: `analizar_vision_general(max_proyectos=20, min_actividad_dias=30)`.
   - Si no sabes el grupo, busca antes con `list_projects(group=..., search=...)`.
2. **Respeta los límites.** Ambas herramientas recorren muchos proyectos: empieza con los valores por defecto y amplía `max_proyectos` solo si la persona lo pide. Con Redis configurado (`REDIS_URL`) el análisis de grupo se cachea; sin él, evita repetir la consulta.
3. **Ordena por riesgo**, de peor a mejor puntuación (buena desde 75, regular desde 60; ver `gitlab-project-health`).
4. **Detalla solo los peores.** Para los dos o tres proyectos críticos aplica `gitlab-project-health`; no analices los sanos.
5. **Entrega** una tabla breve (proyecto, puntuación, motivo principal) seguida de las acciones prioritarias.

## Reglas
- `min_actividad_dias` filtra proyectos sin actividad reciente: avisa de que los proyectos dormidos quedan fuera del tablero y no son "sanos", simplemente no se midieron.
- El resultado es una muestra (máximo `max_proyectos`), no un censo. Dilo cuando haya más proyectos de los analizados.
- Una media global de salud oculta los extremos: muestra siempre los peores individualmente.
- No hagas rankings de personas con estos datos; para eso existe `gitlab-team-activity`, con sus cautelas.

## Ejemplo
Petición: "estado del grupo `plataforma`".
1. `analizar_grupo_salud(group_id="plataforma")`.
2. Ordena y selecciona los tres peores.
3. Respuesta: "12 de 15 proyectos activos analizados; 2 críticos (`api`: pipelines; `web`: 9 ramas sin uso), 4 regulares, 6 buenos. Prioridad: estabilizar el pipeline de `api`."
