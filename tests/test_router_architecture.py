from opencodex_proxy.routing import ModelRouter


def test_model_router_is_case_insensitive_and_provider_agnostic() -> None:
    router = ModelRouter(
        {"Ollama": {"base_url": "http://localhost:11434/v1", "api_key": None, "models": [{"id": "Qwen3:8B"}]}},
        {},
        {"Qwen3:8B": "Ollama"},
        default_base_url="https://example.invalid/v1",
        default_model="deepseek-v4-flash",
    )

    target = router.resolve("ollama/qwen3:8b")
    assert (target.provider, target.model) == ("Ollama", "Qwen3:8B")


def test_model_router_falls_back_to_default_alias() -> None:
    router = ModelRouter(
        {}, {}, {}, default_base_url="https://example.invalid/v1",
        default_model="deepseek-v4-flash", aliases={"fast": "deepseek-v4-flash"},
    )
    target = router.resolve("fast")
    assert target.provider == "default"
    assert target.model == "deepseek-v4-flash"
