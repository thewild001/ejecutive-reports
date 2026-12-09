#!/usr/bin/env python3
"""Comprueba la configuración de gitlab-mcp sin mostrar el token.

Lee GITLAB_URL, GITLAB_TOKEN, GITLAB_VERIFY_SSL y GITLAB_TIMEOUT del entorno
(o del .env del servidor si existe) y llama a /api/v4/version y /api/v4/user.
Códigos de salida: 0 correcto, 2 configuración, 3 red o TLS, 4 autenticación.
"""
from __future__ import annotations

import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path


def _load_dotenv() -> None:
    env = Path(__file__).resolve().parents[3] / ".env"
    if not env.is_file():
        return
    for line in env.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip().strip("\"'"))


def _get(url: str, token: str, ctx: ssl.SSLContext, timeout: float) -> dict:
    req = urllib.request.Request(url, headers={"PRIVATE-TOKEN": token})
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        return json.load(resp)


def main() -> int:
    _load_dotenv()
    base = os.environ.get("GITLAB_URL", "https://gitlab.com").rstrip("/")
    token = os.environ.get("GITLAB_TOKEN", "")
    verify = os.environ.get("GITLAB_VERIFY_SSL", "true").lower() not in {"0", "false", "no"}
    try:
        timeout = float(os.environ.get("GITLAB_TIMEOUT", "30"))
    except ValueError:
        print("GITLAB_TIMEOUT no es un número.", file=sys.stderr)
        return 2
    if not token:
        print("Falta GITLAB_TOKEN (scope read_api).", file=sys.stderr)
        return 2
    if not base.startswith(("http://", "https://")):
        print("GITLAB_URL debe empezar por http:// o https://.", file=sys.stderr)
        return 2
    ctx = ssl.create_default_context()
    if not verify:
        print("Aviso: verificación TLS desactivada.", file=sys.stderr)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    try:
        version = _get(f"{base}/api/v4/version", token, ctx, timeout)
        user = _get(f"{base}/api/v4/user", token, ctx, timeout)
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            print(f"Autenticación rechazada (HTTP {exc.code}): revisa el token y su scope.", file=sys.stderr)
            return 4
        print(f"La instancia respondió HTTP {exc.code}.", file=sys.stderr)
        return 3
    except (urllib.error.URLError, ssl.SSLError, TimeoutError) as exc:
        print(f"No se pudo conectar con {base}: {exc}", file=sys.stderr)
        return 3
    print(f"OK: GitLab {version.get('version', '?')} en {base}, token de @{user.get('username', '?')}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
