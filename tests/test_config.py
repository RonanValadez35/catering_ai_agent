import subprocess
import sys

import pytest

from catering_ai_agent import main
from catering_ai_agent.config import load_settings


@pytest.fixture(autouse=True)
def clean_environment(monkeypatch):
    """Keep a developer's local settings out of every test in this file."""
    for name in (
        "OPENAI_API_KEY", "OPENAI_MODEL", "REQUEST_TIMEOUT",
        "LANGSMITH_TRACING", "LANGSMITH_API_KEY", "DATABASE_URL",
    ):
        monkeypatch.delenv(name, raising=False)


def test_import_does_not_load_settings(monkeypatch):
    # A fresh interpreter avoids reusing the module already imported by pytest.
    monkeypatch.setenv("REQUEST_TIMEOUT", "invalid-until-startup")
    subprocess.run(
        [sys.executable, "-c", "import catering_ai_agent.config"], check=True
    )


def test_offline_defaults():
    settings = load_settings("offline")
    assert settings.mode == "offline"
    assert settings.request_timeout == 30
    assert settings.langsmith_tracing is False
    assert settings.openai_api_key is None
    assert settings.openai_model is None
    assert settings.langsmith_api_key is None
    assert settings.database_url is None


@pytest.mark.parametrize("key", [None, "", "   "])
def test_live_requires_key(monkeypatch, key):
    if key is not None:
        monkeypatch.setenv("OPENAI_API_KEY", key)
    with pytest.raises(ValueError, match="OPENAI_API_KEY"):
        load_settings("live")


def test_live_settings_are_typed_and_masked(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "fake-provider-key")
    monkeypatch.setenv("OPENAI_MODEL", "test-model")
    monkeypatch.setenv("LANGSMITH_TRACING", "true")
    monkeypatch.setenv("LANGSMITH_API_KEY", "fake-tracing-key")
    monkeypatch.setenv("DATABASE_URL", "postgresql://user:fake-password@localhost/db")
    settings = load_settings("live")
    assert settings.openai_api_key.get_secret_value() == "fake-provider-key"
    assert settings.openai_model == "test-model"
    assert settings.langsmith_tracing is True
    assert settings.langsmith_api_key.get_secret_value() == "fake-tracing-key"
    assert "fake-password" in settings.database_url.get_secret_value()
    assert "fake-" not in repr(settings)


@pytest.mark.parametrize("seconds", [1, 60, 120])
def test_timeout_and_false_flag(monkeypatch, seconds):
    monkeypatch.setenv("REQUEST_TIMEOUT", str(seconds))
    monkeypatch.setenv("LANGSMITH_TRACING", "false")
    settings = load_settings("offline")
    assert settings.request_timeout == seconds
    assert settings.langsmith_tracing is False


@pytest.mark.parametrize("value", ["-5", "0", "121", "hello", ""])
def test_invalid_timeout(monkeypatch, value):
    monkeypatch.setenv("REQUEST_TIMEOUT", value)
    with pytest.raises(ValueError, match="REQUEST_TIMEOUT"):
        load_settings("offline")


def test_invalid_tracing_flag(monkeypatch):
    monkeypatch.setenv("LANGSMITH_TRACING", "sometimes")
    with pytest.raises(ValueError, match="LANGSMITH_TRACING"):
        load_settings("offline")


def test_invalid_mode():
    with pytest.raises(ValueError, match="MODE"):
        load_settings("unknown")


def test_startup_error_hides_secrets(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["catering-ai-agent", "--mode", "live"])
    monkeypatch.setenv("OPENAI_API_KEY", "fake-provider-key")
    monkeypatch.setenv("REQUEST_TIMEOUT", "sensitive-invalid-input")
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 2
    output = capsys.readouterr()
    assert output.out == ""
    assert output.err == "Invalid configuration for REQUEST_TIMEOUT\n"
