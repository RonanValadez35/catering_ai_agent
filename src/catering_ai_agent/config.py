import os
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
    ValidationError,
)

Mode = Literal["offline", "live"]


class Settings(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    mode: Mode

    openai_api_key: SecretStr | None = None
    openai_model: str | None = None

    request_timeout: int = Field(default=30, gt=0, le=120)

    langsmith_tracing: bool = False
    langsmith_api_key: SecretStr | None = None

    database_url: SecretStr | None = None


def _optional(name: str) -> str | None:
    """Treat blank values in the environment template as unset."""
    return os.getenv(name, "").strip() or None


def load_settings(mode: Mode) -> Settings:
    """Read the current environment only when the caller starts the application."""
    api_key = _optional("OPENAI_API_KEY")
    if mode == "live" and api_key is None:
        raise ValueError("OPENAI_API_KEY is required in live mode")

    try:
        return Settings.model_validate({
            "mode": mode,
            "openai_api_key": api_key,
            "openai_model": _optional("OPENAI_MODEL"),
            "request_timeout": os.getenv("REQUEST_TIMEOUT", "30"),
            "langsmith_tracing": os.getenv("LANGSMITH_TRACING", "false"),
            "langsmith_api_key": _optional("LANGSMITH_API_KEY"),
            "database_url": _optional("DATABASE_URL"),
        })
    except ValidationError as error:
        # Never include raw environment values in startup errors.
        field = error.errors(include_input=False)[0]["loc"][0]
        raise ValueError(f"Invalid configuration for {field.upper()}") from None
