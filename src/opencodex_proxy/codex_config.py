"""Shared Codex app integration helpers."""
from __future__ import annotations

import os
from pathlib import Path


CODEX_HOME = Path(os.environ.get("CODEX_HOME", str(Path.home() / ".codex"))).expanduser()
CODEX_CONFIG = CODEX_HOME / "config.toml"
MODEL_CATALOG_DIR = CODEX_HOME / "model-catalogs"
MODEL_CATALOG_FILE = MODEL_CATALOG_DIR / "opencodex.json"
PROXY_BASE_URL = "http://127.0.0.1:8787/v1"
MANAGED_PROVIDER_NAME = "openai"
MANAGED_PROVIDER_MARKER = "# OpenCodeX managed HTTP-only provider"


def _toml_path(path: Path) -> str:
    return path.resolve().as_posix()


def catalog_json_line() -> str:
    return f'model_catalog_json = "{_toml_path(MODEL_CATALOG_FILE)}"'


def openai_base_url_line() -> str:
    return f'openai_base_url = "{PROXY_BASE_URL}"'


def managed_provider_block() -> list[str]:
    """Define an HTTP-only Responses provider for current Codex clients.

    New Codex builds may choose WebSocket transport when the selected
    provider advertises it.  Our local bridge speaks HTTP/SSE, so explicitly
    disable that transport at the provider level.
    """
    return [
        MANAGED_PROVIDER_MARKER,
        'model_provider = "openai"',
        "",
        "[model_providers.openai]",
        'name = "OpenCodeX"',
        f'base_url = "{PROXY_BASE_URL}"',
        'wire_api = "responses"',
        "requires_openai_auth = true",
        "supports_websockets = false",
    ]


def strip_managed_settings(content: str) -> str:
    """Remove current and legacy OpenCodeX settings without touching user data."""
    managed = {catalog_json_line(), openai_base_url_line(), 'model_provider = "opencodex"'}
    output: list[str] = []
    skip_legacy_provider = False
    skip_managed_openai = False
    managed_openai_started = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped == MANAGED_PROVIDER_MARKER:
            skip_managed_openai = True
            continue
        if skip_managed_openai:
            if stripped == "[model_providers.openai]":
                managed_openai_started = True
                continue
            if managed_openai_started:
                if stripped.startswith("[") and stripped.endswith("]"):
                    skip_managed_openai = False
                    managed_openai_started = False
                else:
                    continue
            else:
                if stripped.startswith("[") and stripped.endswith("]"):
                    skip_managed_openai = False
                else:
                    continue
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
    """Configure the loopback Responses provider with WebSockets disabled."""
    lines = strip_managed_settings(content).splitlines()
    insert_at = next((i for i, line in enumerate(lines) if line.lstrip().startswith("[")), len(lines))
    lines[insert_at:insert_at] = [catalog_json_line(), *managed_provider_block()]
    return "\n".join(lines).rstrip() + "\n"


def is_integrated(content: str) -> bool:
    return (
        catalog_json_line() in content
        and (
            openai_base_url_line() in content
            or '[model_providers.opencodex]' in content
            or MANAGED_PROVIDER_MARKER in content
        )
    )
