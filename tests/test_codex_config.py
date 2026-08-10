from opencodex_proxy.codex_config import inject_loopback, is_integrated, strip_managed_settings


def test_loopback_provider_disables_websockets() -> None:
    original = 'model = "openai/gpt-5.6-luna"\n\n[windows]\nsandbox = "unelevated"\n'
    integrated = inject_loopback(original)

    assert 'model_provider = "openai"' in integrated
    assert '[model_providers.openai]' in integrated
    assert 'supports_websockets = false' in integrated
    assert is_integrated(integrated)
    restored = strip_managed_settings(integrated)
    assert 'model = "openai/gpt-5.6-luna"' in restored
    assert '[windows]' in restored and 'sandbox = "unelevated"' in restored
