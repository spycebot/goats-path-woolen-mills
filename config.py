import os


class Config:
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get("SECRET_KEY")


class DevelopmentConfig(Config):
    DEBUG = True
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-not-for-production")


class TestingConfig(Config):
    TESTING = True
    SECRET_KEY = "testing-secret-key"


class ProductionConfig(Config):
    DEBUG = False
    # No fallback here: production must set SECRET_KEY via the environment
    # (see docs/security/secrets.md). create_app() checks for this.


CONFIG_BY_NAME = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(name=None):
    name = name or os.environ.get("FLASK_ENV", "production")
    return CONFIG_BY_NAME.get(name, ProductionConfig)
