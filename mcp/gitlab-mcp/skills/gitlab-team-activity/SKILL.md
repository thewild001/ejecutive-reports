---
name: gitlab-team-activity
description: Describe la actividad de contribución de un proyecto GitLab (quién aporta, tendencia mensual de commits, patrones horarios y factor bus) con cautelas para no malinterpretar los números. Úsala cuando pidan contribuidores activos, concentración de conocimiento, riesgo de dependencia de una persona o cómo evoluciona la actividad del equipo.
license: MIT
compatibility: Requiere el servidor MCP gitlab-mcp conectado (GITLAB_URL y GITLAB_TOKEN con scope read_api). Solo lectura.
metadata:
  mcp-server: gitlab-mcp
  version: "1.0"
---

# Actividad de contribución

## Cuándo usarla
Preguntas sobre quién contribuye, cuánto y con qué concentración. El objetivo es entender el **riesgo del proyecto** (dependencia de pocas personas, caída de actividad), no puntuar a individuos.

## Pasos
1. **Quién está activo.** `analizar_colaboradores_activos(project_id, days=90)`: commits por persona en la ventana.
2. **Concentración.** `analizar_distribucion_codigo_y_silos`: factor bus y concentración por autor. Un factor bus de 1 es el hallazgo más importante de esta skill.
3. **Evolución.** `analizar_tendencia_contribuciones(project_id, months=6)`: serie mensual de commits, para ver si la actividad crece, se mantiene o cae.
4. **Ritmo de trabajo** (solo si lo piden). `obtener_patrones_horarios_commits`: franjas horarias y días de la semana.
5. **Ranking** (solo si lo piden). `ranking_contribuciones_proyecto`.
6. **Entrega** el riesgo principal, el dato que lo sostiene y una acción (por ejemplo, rotar revisores o documentar el módulo concentrado).

## Cautelas obligatorias
- **Commits no miden valor.** Cambian con el estilo de trabajo (commits pequeños o grandes), con los squash y con los bots. No uses el ranking para valorar el rendimiento de nadie y dilo si lo piden con ese fin.
- **Los patrones horarios no miden esfuerzo.** Dependen de zonas horarias y de la hora local del autor. No los presentes como "horas trabajadas".
- Un autor con varios correos puede aparecer duplicado: avísalo si ves nombres casi idénticos.
- Las cifras de personas son datos de personas: compártelas solo con quien tiene que verlas.

## Ejemplo
Petición: "¿hay riesgo de dependencia en `plataforma/api`?"
1. `analizar_distribucion_codigo_y_silos` → una persona concentra la mayoría de los commits (dato).
2. `analizar_tendencia_contribuciones` → actividad estable.
3. Respuesta: riesgo alto de factor bus; la actividad es estable, así que no es un proyecto abandonado. Acción: asignar revisión cruzada de los módulos de esa persona.
