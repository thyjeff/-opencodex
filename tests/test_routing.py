from opencodex_proxy.app import OFFICIAL_MODELS, ProxyConfig


def _config() -> ProxyConfig:
    return ProxyConfig(
        bind="127.0.0.1",
        port=8787,
        chat_base_url="https://example.invalid/v1",
        api_key_env="TEST_KEY",
        timeout_sec=10,
        max_body_bytes=1024 * 1024,
        providers={"Ollama": {"base_url": "http://127.0.0.1:11434/v1", "api_key": "key"}},
        mappings={},
        routes={"llama3": "Ollama"},
        models={"llama3"},
    )


def test_explicit_provider_slash_routes_to_custom_provider() -> None:
    provider, model, base_url, api_key = _config().resolve_route("Ollama/llama3")
    assert (provider, model, base_url, api_key) == (
        "Ollama",
        "llama3",
        "http://127.0.0.1:11434/v1",
        "key",
    )


def test_official_models_are_explicitly_namespaced() -> None:
    assert "gpt-5-pro" in OFFICIAL_MODELS
    assert all(isinstance(model, str) and model for model in OFFICIAL_MODELS)
