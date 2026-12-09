"""Skills de los MCP: conformidad con la especificación Agent Skills y coherencia con el servidor.

Especificación: https://agentskills.io/specification
"""
from __future__ import annotations

import asyncio
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MCPS = {"gespro-mcp": ROOT / "mcp" / "gespro-mcp", "gitlab-mcp": ROOT / "mcp" / "gitlab-mcp"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")  # sin guion inicial/final ni consecutivos
# Prefijos que identifican nombres de herramienta MCP escritos entre acentos graves.
TOOL_PREFIXES = ("get_", "list_", "search_", "create_", "update_", "add_", "log_",
                 "analizar_", "detectar_", "obtener_", "ranking_", "reporte_")


def _skill_dirs():
    return list(_iter_skill_dirs())


def _iter_skill_dirs():
    for mcp_name, base in MCPS.items():
        for md in sorted((base / "skills").glob("*/SKILL.md")):
            yield pytest.param(mcp_name, md.parent, id=md.parent.name)


def _parse(md: Path) -> tuple[dict, str]:
    yaml = pytest.importorskip("yaml")
    text = md.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.DOTALL)
    assert m, f"{md}: falta el frontmatter YAML entre líneas ---"
    meta = yaml.safe_load(m.group(1))
    assert isinstance(meta, dict)
    return meta, m.group(2)


def test_cada_mcp_tiene_skills():
    for name, base in MCPS.items():
        assert len(list((base / "skills").glob("*/SKILL.md"))) >= 4, name


@pytest.mark.parametrize(("mcp_name", "skill_dir"), _skill_dirs())
def test_frontmatter_cumple_la_especificacion(mcp_name, skill_dir):
    meta, body = _parse(skill_dir / "SKILL.md")
    name = meta.get("name")
    assert isinstance(name, str) and 1 <= len(name) <= 64 and NAME_RE.match(name), name
    assert name == skill_dir.name, "name debe coincidir con el directorio"
    desc = meta.get("description")
    assert isinstance(desc, str) and 1 <= len(desc.strip()) <= 1024
    assert "Úsala" in desc or "Use " in desc, "la descripción debe decir cuándo usarla"
    if "compatibility" in meta:
        assert isinstance(meta["compatibility"], str) and 1 <= len(meta["compatibility"]) <= 500
    if "metadata" in meta:
        assert all(isinstance(k, str) and isinstance(v, str) for k, v in meta["metadata"].items())
    allowed = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
    assert set(meta) <= allowed, f"campos fuera de la especificación: {set(meta) - allowed}"
    assert meta["metadata"]["mcp-server"] == mcp_name
    assert body.strip()
    assert len((skill_dir / "SKILL.md").read_text(encoding="utf-8").splitlines()) < 500


@pytest.mark.parametrize(("mcp_name", "skill_dir"), _skill_dirs())
def test_enlaces_relativos_y_scripts_existen(mcp_name, skill_dir):
    text = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)#]+)\)", text):
        if not target.startswith(("http://", "https://")):
            assert (skill_dir / target).exists(), f"enlace roto: {target}"
    for script in re.findall(r"scripts/[\w./-]+\.py", text):
        assert (skill_dir / script).is_file(), f"script inexistente: {script}"


@pytest.mark.parametrize(("mcp_name", "skill_dir"), _skill_dirs())
def test_sin_datos_de_organizacion_ni_secretos(mcp_name, skill_dir):
    for f in skill_dir.rglob("*"):
        if f.is_file():
            low = f.read_text(encoding="utf-8").lower()
            assert not re.search(r"glpat-[\w-]{10,}|api[_-]?key\s*[:=]\s*[0-9a-f]{20,}", low), f
            for literal in ("fortes", "uci", "xetid"):
                assert not re.search(rf"\b{literal}\b", low), f"{literal} en {f}"


def _registered_tools(mcp_name: str) -> set[str]:
    pytest.importorskip("fastmcp")
    if mcp_name == "gespro-mcp":
        pytest.importorskip("redmine_client")
    else:
        pytest.importorskip("gitlab")
        pytest.importorskip("pandas")
    os.environ.update(GESPRO_URL="https://r.example/", GESPRO_API_KEY="x", GITLAB_URL="https://g.example", GITLAB_TOKEN="x")
    base = str(MCPS[mcp_name])
    sys.path.insert(0, base)
    try:
        import server
        from fastmcp import Client

        async def names():
            async with Client(server.mcp) as c:
                return {t.name for t in await c.list_tools()}
        return asyncio.run(names())
    finally:
        sys.path.remove(base)
        sys.modules.pop("server", None)


@pytest.mark.parametrize("mcp_name", list(MCPS))
def test_herramientas_citadas_existen_en_el_servidor(mcp_name):
    tools = _registered_tools(mcp_name)
    cited: set[str] = set()
    for md in (MCPS[mcp_name] / "skills").rglob("*.md"):
        for token in re.findall(r"`([a-z_]+)(?:\(|`)", md.read_text(encoding="utf-8")):
            if token.startswith(TOOL_PREFIXES):
                cited.add(token)
    assert cited, "las skills deberían citar herramientas"
    assert cited <= tools, f"herramientas citadas que no existen: {sorted(cited - tools)}"


@pytest.mark.parametrize("mcp_name", list(MCPS))
def test_el_servidor_publica_las_skills_como_recursos(mcp_name):
    pytest.importorskip("fastmcp")
    if mcp_name == "gespro-mcp":
        pytest.importorskip("redmine_client")
    else:
        pytest.importorskip("gitlab")
        pytest.importorskip("pandas")
    os.environ.update(GESPRO_URL="https://r.example/", GESPRO_API_KEY="x", GITLAB_URL="https://g.example", GITLAB_TOKEN="x")
    base = str(MCPS[mcp_name])
    sys.path.insert(0, base)
    try:
        import server
        from fastmcp import Client

        async def uris():
            async with Client(server.mcp) as c:
                return {str(r.uri) for r in await c.list_resources()}
        published = asyncio.run(uris())
    finally:
        sys.path.remove(base)
        sys.modules.pop("server", None)
    expected = {f"skill://{d.name}/SKILL.md" for d in (MCPS[mcp_name] / "skills").iterdir() if d.is_dir()}
    if not any(u.startswith("skill://") for u in published):
        pytest.skip("esta versión de fastmcp no publica skills")
    assert expected <= published
