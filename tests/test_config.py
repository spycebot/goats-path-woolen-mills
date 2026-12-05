from config import DevelopmentConfig, ProductionConfig, TestingConfig, get_config


def test_get_config_defaults_to_production(monkeypatch):
    monkeypatch.delenv("FLASK_ENV", raising=False)
    assert get_config() is ProductionConfig


def test_get_config_respects_flask_env(monkeypatch):
    monkeypatch.setenv("FLASK_ENV", "development")
    assert get_config() is DevelopmentConfig


def test_production_config_is_not_debug():
    assert ProductionConfig.DEBUG is False


def test_testing_config_has_a_secret_key():
    assert TestingConfig.SECRET_KEY
