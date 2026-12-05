import pytest
from pydantic import ValidationError

from app.core.config import INSECURE_DEFAULT_SECRET_KEY, Settings


def make(**kw):
    base = {"DATABASE_URL": "sqlite+aiosqlite:///:memory:"}
    base.update(kw)
    return Settings(_env_file=None, **base)


def test_production_rejects_default_secret_key():
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        make(ENVIRONMENT="production", SECRET_KEY=INSECURE_DEFAULT_SECRET_KEY)


def test_production_rejects_short_secret_key():
    with pytest.raises(ValidationError, match="SECRET_KEY"):
        make(ENVIRONMENT="production", SECRET_KEY="too-short")


def test_production_accepts_strong_secret_key():
    s = make(ENVIRONMENT="production", SECRET_KEY="x" * 48)
    assert s.SECRET_KEY == "x" * 48


def test_development_allows_default_secret_key(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    s = make(ENVIRONMENT="development")
    assert s.SECRET_KEY == INSECURE_DEFAULT_SECRET_KEY


def test_render_env_defaults_to_production(monkeypatch):
    monkeypatch.setenv("RENDER", "true")
    monkeypatch.delenv("ENVIRONMENT", raising=False)
    monkeypatch.delenv("SECRET_KEY", raising=False)
    import importlib
    import app.core.config as cfg

    with pytest.raises(ValidationError):
        importlib.reload(cfg)
    monkeypatch.delenv("RENDER")
    monkeypatch.setenv("ENVIRONMENT", "test")
    importlib.reload(cfg)


def test_postgres_url_gets_asyncpg_driver():
    s = make(DATABASE_URL="postgres://u:p@h:5432/db")
    assert s.DATABASE_URL.startswith("postgresql+asyncpg://")


def test_cors_origins_parsed_from_csv():
    s = make(CORS_ORIGINS="https://a.example, https://b.example/ ,")
    assert s.cors_origins_list == ["https://a.example", "https://b.example"]
