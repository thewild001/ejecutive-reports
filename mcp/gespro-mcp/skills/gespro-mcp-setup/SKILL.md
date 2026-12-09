---
name: gespro-mcp-setup
description: Configura y diagnostica el servidor MCP gespro-mcp para Redmine/GESPRO (variables de entorno, clave API, certificados TLS, filtro de proyectos, transportes y Docker). Úsala cuando las herramientas de GESPRO fallen, den 401, 403, 404 o vacío, un proyecto "no esté permitido", haya errores de certificado, o al instalar y conectar el servidor por primera vez.
license: MIT
compatibility: Requiere Python 3.10 o superior y acceso de red a la instancia Redmine. El script usa solo la biblioteca estándar y variables de entorno.
metadata:
  mcp-server: gespro-mcp
  version: "1.0"
---

# Configuración y diagnóstico de gespro-mcp

## Comprobación rápida
Ejecuta el script de comprobación. Valida las variables y consulta la API sin mostrar la clave:

```bash
python scripts/check_connection.py
```

Sale con 0 si todo responde y con otro código si algo falla, con un mensaje que indica la causa.

## Variables de entorno

| Variable | Defecto | Uso |
|----------|---------|-----|
| `GESPRO_URL` | `https://redmine.example.com/` | URL base de la instancia |
| `GESPRO_API_KEY` | obligatoria | Clave API del usuario; sin ella el servidor no arranca |
| `GESPRO_VERIFY_SSL` | `true` | Verificación TLS |
| `GESPRO_TIMEOUT` | `30.0` | Timeout HTTP en segundos |
| `GESPRO_DEFAULT_LIMIT` | `50` | Límite por defecto en búsquedas |
| `GESPRO_PROJECT_FILTER` | vacío | Allowlist de proyectos: ids o identifiers separados por coma |
| `MCP_TRANSPORT` | `stdio` | Transporte si no se pasa `--transport` |

## Síntomas frecuentes

| Síntoma | Causa probable | Qué hacer |
|---------|----------------|-----------|
| El servidor se cierra al arrancar pidiendo `GESPRO_API_KEY` o `GESPRO_URL` | Variable sin definir | Definirla en `.env` o en el bloque `env` del cliente MCP |
| 401 | Clave API incorrecta, o API REST desactivada | Revisar la clave en "Mi cuenta" y que el administrador haya activado la API REST |
| 403 | El usuario no tiene permiso sobre ese proyecto o acción | Comprobar su rol; las escrituras exigen permisos de edición |
| "Proyecto N no está permitido por GESPRO_PROJECT_FILTER" | Proyecto fuera de la allowlist | Añadirlo al filtro o usar otro proyecto |
| Error de certificado TLS | CA interna no reconocida | Instalar la CA en el sistema. `GESPRO_VERIFY_SSL=false` solo como último recurso y temporal |
| Listados incompletos | Paginación por `limit` o filtro de proyectos | Subir `limit` o revisar `GESPRO_PROJECT_FILTER` |

## Filtro de proyectos
Con `GESPRO_PROJECT_FILTER=16,58` (ids) o con identifiers, `list_projects` devuelve solo esa intersección. Las herramientas con `project_id` rechazan los demás con un error claro, y `search_issues` sin `project_id` se limita a la lista.

## Transportes
`python main.py` usa `stdio`. Para acceso remoto: `--transport sse` o `--transport streamable-http` con `--host` y `--port`. Los registros van a stderr.

## Seguridad
- No pegues la clave API en el chat ni la guardes en archivos versionados. `.env` está en `.gitignore`.
- Usa un usuario con los permisos mínimos que necesite. Para consultas basta uno sin permisos de edición.
- Si la clave se ha expuesto, regénerala desde "Mi cuenta".
