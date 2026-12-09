---
name: gitlab-delivery-flow
description: Analiza cómo fluye el trabajo en GitLab de punta a punta (tiempos de revisión de merge requests, tasa de merge, estabilidad de pipelines y ciclo de vida de issues) para encontrar cuellos de botella. Úsala cuando pidan por qué se entrega lento, cuánto tardan las revisiones, si los MRs se atascan o cómo mejorar el flujo de entrega.
license: MIT
compatibility: Requiere el servidor MCP gitlab-mcp conectado (GITLAB_URL y GITLAB_TOKEN con scope read_api). Solo lectura.
metadata:
  mcp-server: gitlab-mcp
  version: "1.0"
---

# Flujo de entrega en GitLab

## Cuándo usarla
La pregunta es sobre velocidad o fricción del proceso, no sobre la salud general: "por qué tardamos tanto en mergear", "dónde se atasca el trabajo".

## Pasos
1. **Un proyecto cada vez.** Todas las herramientas reciben `project_id` (id o ruta). Si piden varios, repite el análisis por proyecto y compara al final.
2. **Revisión de código.** `analizar_merge_requests` (mergeados, abiertos, tiempo a merge, autores) y `analizar_tiempo_revision_mr` (detalle del proceso de revisión).
3. **Integración continua.** `analizar_rendimiento_pipelines`: éxito, fallos y duración.
4. **Gestión de issues.** `analizar_ciclo_vida_issues`: tiempos de respuesta y de resolución.
5. **Localiza el tramo lento** comparando los tres tiempos: espera de primera revisión, duración del pipeline, tiempo hasta cerrar el issue. El mayor es el cuello de botella probable.
6. **Entrega** el tramo lento con su dato, la hipótesis de causa (rotulada como hipótesis) y una prueba barata para confirmarla.

## Reglas
- Los parámetros `limit` acotan cuántos elementos se miran (50 por defecto en MRs y pipelines, 30 en tiempos de revisión). Con pocos datos, no saques conclusiones: indica el tamaño de la muestra.
- Los tiempos medios los distorsiona un caso extremo. Si la herramienta da mediana o máximo, cítalos.
- Un MR abierto durante semanas puede ser trabajo en borrador a propósito. Confírmalo antes de llamarlo atasco.
- Sin pipelines configurados no hay datos de CI: dilo en lugar de inventar una tasa.

## Ejemplo
Petición: "¿por qué tardan tanto las entregas en `plataforma/api`?"
1. `analizar_tiempo_revision_mr` → primera revisión tarda días (dato).
2. `analizar_rendimiento_pipelines` → pipeline de 8 minutos, estable.
3. Respuesta: el cuello de botella está en la espera de la primera revisión, no en CI. Hipótesis: pocas personas revisan. Para confirmarlo: contar cuántos autores distintos aprueban los MRs.
