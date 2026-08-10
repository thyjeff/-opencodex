"""Shared Codex app integration helpers."""
from __future__ import annotations

import os
from pathlib import Path


CODEX_HOME = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()
CODEX_CONFIG = CODEX_HOME / "config.toml"
MODEL_CATALOG_DIR = CODEX_HOME / "model-catalogs"
MODEL_CATALOG_FILE = MODEL_CATALOG_DIR / "opencodex.json"
PROXY_BASE_URL = "http://127.0.0.1:8787/v1"


def _toml_path(path: Path) -> str:
    return path.resolve().as_posix()


def catalog_json_line() -> str:
    return f'model_catalog_json = "{_toml_path(MODEL_CATALOG_FILE)}"'


def openai_base_url_line() -> str:
    return f'openai_base_url = "{PROXY_BASE_URL}"'


def strip_managed_settings(content: str) -> str:
    """Remove current and legacy OpenCodeX settings without touching user data."""
    managed = {catalog_json_line(), openai_base_url_line(), 'model_provider = "opencodex"'}
    output: list[str] = []
    skip_legacy_provider = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped == "[model_providers.opencodex]":
            skip_legacy_provider = True
            continue
        if skip_legacy_provider:
            if stripped.startswith("[") and stripped.endswith("]"):
                skip_legacy_provider = False
            else:
                continue
        if stripped in managed:
            continue
        output.append(line)
    return "\n".join(output).rstrip() + "\n"


def inject_loopback(content: str) -> str:
    """Keep Codex's native provider and override only its loopback endpoint."""
    lines = strip_managed_settings(content).splitlines()
    insert_at = next((i for i, line in enumerate(lines) if line.lstrip().startswith("[")), len(lines))
    lines[insert_at:insert_at] = [catalog_json_line(), openai_base_url_line()]
    return "\n".join(lines).rstrip() + "\n"


def is_integrated(content: str) -> bool:
    return catalog_json_line() in content and openai_base_url_line() in content
