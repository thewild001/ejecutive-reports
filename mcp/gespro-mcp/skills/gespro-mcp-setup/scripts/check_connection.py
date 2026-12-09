#!/usr/bin/env python3
"""Comprueba la configuración de gespro-mcp sin mostrar la clave API.

Lee GESPRO_URL, GESPRO_API_KEY, GESPRO_VERIFY_SSL y GESPRO_TIMEOUT del entorno
(o del .env del servidor si existe) y llama a /users/current.json.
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


def main() -> int:
    _load_dotenv()
    base = os.environ.get("GESPRO_URL", "").rstrip("/")
    key = os.environ.get("GESPRO_API_KEY", "")
    verify = os.environ.get("GESPRO_VERIFY_SSL", "true").lower() not in {"0", "false", "no"}
    try:
        timeout = float(os.environ.get("GESPRO_TIMEOUT", "30"))
    except ValueError:
        print("GESPRO_TIMEOUT no es un número.", file=sys.stderr)
        return 2
    if not base or not base.startswith(("http://", "https://")):
        print("GESPRO_URL debe estar definida y empezar por http:// o https://.", file=sys.stderr)
        return 2
    if not key:
        print("Falta GESPRO_API_KEY.", file=sys.stderr)
        return 2
    ctx = ssl.create_default_context()
    if not verify:
        print("Aviso: verificación TLS desactivada.", file=sys.stderr)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
    req = urllib.request.Request(f"{base}/users/current.json", headers={"X-Redmine-API-Key": key})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            user = json.load(resp).get("user", {})
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            print(f"Autenticación rechazada (HTTP {exc.code}): revisa la clave y que la API REST esté activa.", file=sys.stderr)
            return 4
        print(f"La instancia respondió HTTP {exc.code}.", file=sys.stderr)
        return 3
    except (urllib.error.URLError, ssl.SSLError, TimeoutError, ValueError) as exc:
        print(f"No se pudo consultar {base}: {exc}", file=sys.stderr)
        return 3
    print(f"OK: {base}, clave de {user.get('login', '?')} (id {user.get('id', '?')}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
