"""Provider/model routing primitives.

This module is deliberately independent from the HTTP server.  The TUI, CLI,
and data-plane can all use the same deterministic routing rules, matching the
adapter-oriented architecture used by modern OpenCodeX deployments.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping


@dataclass(frozen=True)
class RouteTarget:
    provider: str
    model: str
    base_url: str
    api_key: str | None


def model_id_of(value: Any) -> str:
    if isinstance(value, dict):
        return str(value.get("id") or value.get("slug") or "")
    return str(value or "")


class ModelRouter:
    """Resolve Codex model ids to provider adapter targets."""

    def __init__(
        self,
        providers: Mapping[str, dict],
        mappings: Mapping[str, str],
        routes: Mapping[str, str],
        *,
        default_base_url: str,
        default_model: str,
        aliases: Mapping[str, str] | None = None,
    ) -> None:
        self.providers = providers
        self.mappings = mappings
        self.routes = routes
        self.default_base_url = default_base_url.rstrip("/")
        self.default_model = default_model
        self.aliases = aliases or {}

    def _provider(self, name: str) -> tuple[str, dict] | None:
        if name in self.providers:
            return name, self.providers[name]
        folded = name.casefold()
        for configured, provider in self.providers.items():
            if configured.casefold() == folded:
                return configured, provider
        return None

    def _canonical_model(self, provider_name: str, name: str) -> str:
        folded = name.casefold()
        for known, owner in self.routes.items():
            if owner == provider_name and known.casefold() == folded:
                return known
        provider = self.providers.get(provider_name, {})
        for item in provider.get("models", []) or []:
            known = model_id_of(item)
            if known and known.casefold() == folded:
                return known
        return name

    def resolve(self, model: str) -> RouteTarget:
        # Explicit provider/model and legacy provider:model forms.
        for separator in ("/", ":"):
            if separator in model:
                pname, _, mname = model.partition(separator)
                found = self._provider(pname)
                if found:
                    canonical, provider = found
                    return RouteTarget(canonical, self._canonical_model(canonical, mname), provider["base_url"], provider.get("api_key"))

        # Explicit Codex-facing mapping.
        if model in self.mappings:
            pname, _, mname = self.mappings[model].partition(":")
            found = self._provider(pname)
            if found:
                canonical, provider = found
                return RouteTarget(canonical, self._canonical_model(canonical, mname or model), provider["base_url"], provider.get("api_key"))

        # Model discovered from a configured provider.
        pname = self.routes.get(model)
        if pname:
            found = self._provider(pname)
            if found:
                canonical, provider = found
                return RouteTarget(canonical, self._canonical_model(canonical, model), provider["base_url"], provider.get("api_key"))

        return RouteTarget("default", self.aliases.get(model, self.default_model), self.default_base_url, None)
