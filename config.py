import os


class Config:
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.environ.get("SECRET_KEY")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Each subclass below sets its own SQLALCHEMY_DATABASE_URI — Flask-SQLAlchemy
    # requires a valid value at init_app() time, so there's no safe shared default.

    # No safe default for either of these — payment just can't happen without
    # them. app.py's pay_order() checks for their absence and degrades to an
    # error message rather than crashing; see docs/security/secrets.md.
    SUMUP_API_KEY = os.environ.get("SUMUP_API_KEY")
    SUMUP_MERCHANT_CODE = os.environ.get("SUMUP_MERCHANT_CODE")


class DevelopmentConfig(Config):
    DEBUG = True
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-not-for-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///dev.db")


class TestingConfig(Config):
    TESTING = True
    SECRET_KEY = "testing-secret-key"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    # Fake but present, so tests exercise the real code path (mocking
    # sumup_client itself) instead of the "not configured" branch.
    SUMUP_API_KEY = "testing-sumup-api-key"
    SUMUP_MERCHANT_CODE = "TESTMERCHANT"


class ProductionConfig(Config):
    DEBUG = False
    # No fallback here: production must set SECRET_KEY via the environment
    # (see docs/security/secrets.md). create_app() checks for this.

    # Flask-SQLAlchemy requires *some* URI at init_app() time, even if it's
    # never successfully queried — it doesn't wait for the first query to
    # fail. Until DATABASE_URL is provisioned in production, fall back to an
    # inert in-memory SQLite DB with no tables, so init_app() doesn't crash
    # the whole app on import. Any real query against it then fails cleanly
    # (no such table), which app.py's home route already catches and falls
    # back to the static product list for.
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///:memory:")


CONFIG_BY_NAME = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
}


def get_config(name=None):
    name = name or os.environ.get("FLASK_ENV", "production")
    return CONFIG_BY_NAME.get(name, ProductionConfig)
