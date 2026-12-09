---
name: gitlab-mcp-setup
description: Configura y diagnostica el servidor MCP gitlab-mcp (variables de entorno, token, certificados TLS, filtro de proyectos, caché Redis, transportes). Úsala cuando las herramientas de GitLab fallen, devuelvan 401, 403 o vacío, haya errores de certificado, o cuando haya que instalar o conectar el servidor por primera vez.
license: MIT
compatibility: Requiere Python 3.10 o superior y acceso de red a la instancia GitLab. El script usa solo la biblioteca estándar y variables de entorno.
metadata:
  mcp-server: gitlab-mcp
  version: "1.0"
---

# Configuración y diagnóstico de gitlab-mcp

## Comprobación rápida
Ejecuta el script de comprobación. Valida las variables y llama a la API sin mostrar el token:

```bash
python scripts/check_connection.py
```

Sale con 0 si todo responde y con un código distinto de 0 si algo falla, con un mensaje que indica la causa.

## Variables de entorno

| Variable | Defecto | Uso |
|----------|---------|-----|
| `GITLAB_URL` | `https://gitlab.com` | URL base de la instancia |
| `GITLAB_TOKEN` | obligatoria | Token con scope `read_api` |
| `GITLAB_VERIFY_SSL` | `true` | `false` solo con certificados autofirmados |
| `GITLAB_TIMEOUT` | `30.0` | Timeout HTTP en segundos |
| `GITLAB_DEFAULT_LIMIT` | `50` | Límite por defecto en listados |
| `GITLAB_PROJECT_FILTER` | vacío | ids, rutas de proyecto o de grupo permitidos (coma) |
| `REDIS_URL` / `REDIS_TTL` | vacío / `300` | Caché opcional |

## Síntomas frecuentes

| Síntoma | Causa probable | Qué hacer |
|---------|----------------|-----------|
| El servidor no arranca y pide el token | `GITLAB_TOKEN` sin definir | Definirlo en `.env` o en el bloque `env` del cliente MCP |
| 401 | Token caducado o revocado | Crear un token nuevo con scope `read_api` |
| 403 o proyecto "no encontrado" | El token no ve ese proyecto, o `GITLAB_PROJECT_FILTER` lo excluye | Comprobar membresía del token y el filtro |
| Error de certificado TLS | CA interna no reconocida | Instalar la CA en el sistema. Usar `GITLAB_VERIFY_SSL=false` solo como último recurso y temporal |
| Listados vacíos | Filtro de proyectos demasiado estricto | Revisar `GITLAB_PROJECT_FILTER` |
| Respuestas lentas | Instancia grande y sin caché | Configurar `REDIS_URL` o bajar los límites |

## Transportes
`python main.py` usa `stdio` (clientes MCP). Para acceso remoto: `--transport sse` o `--transport streamable-http` con `--host` y `--port`. Los registros van a stderr para no contaminar el protocolo por stdout.

## Seguridad
- No pegues el token en el chat ni lo guardes en archivos versionados. `.env` está en `.gitignore`.
- No desactives la verificación TLS de forma permanente.
- Si el token se ha expuesto, revócalo y crea otro.
