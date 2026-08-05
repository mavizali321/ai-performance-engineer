from backend.app.core.config import Settings, get_settings


def test_settings_defaults() -> None:
    settings = Settings(_env_file=None)
    assert settings.app_name == "AI Performance Engineer"
    assert settings.log_level == "INFO"
    assert settings.reports_dir == "reports"
    assert settings.cors_origin_list == ["http://localhost:3000", "http://127.0.0.1:3000"]


def test_settings_reads_backend_prefixed_env_vars(monkeypatch) -> None:
    monkeypatch.setenv("BACKEND_LOG_LEVEL", "DEBUG")
    monkeypatch.setenv("BACKEND_CORS_ORIGINS", "https://a.example.com, https://b.example.com")

    settings = Settings(_env_file=None)

    assert settings.log_level == "DEBUG"
    assert settings.cors_origin_list == ["https://a.example.com", "https://b.example.com"]


def test_get_settings_is_cached() -> None:
    assert get_settings() is get_settings()
