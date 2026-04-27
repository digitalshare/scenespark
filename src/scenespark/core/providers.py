from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from scenespark.core.config import Settings, load_settings
from scenespark.core.db import connect, init_db


CAPABILITIES = ("llm", "embeddings", "tts", "image", "video", "image_to_video")


@dataclass(frozen=True)
class ProviderOption:
    provider: str
    display_name: str
    capabilities: tuple[str, ...]
    models: dict[str, tuple[str, ...]]
    api_key_env: str | None = None
    notes: str = ""


PROVIDERS: tuple[ProviderOption, ...] = (
    ProviderOption(
        provider="mock",
        display_name="Mock Local Provider",
        capabilities=CAPABILITIES,
        models={
            "llm": ("mock-llm",),
            "embeddings": ("mock-embedding",),
            "tts": ("mock-tts",),
            "image": ("mock-image",),
            "video": ("mock-video",),
            "image_to_video": ("mock-image-to-video",),
        },
        notes="Deterministic local provider for tests and offline development.",
    ),
    ProviderOption(
        provider="openai",
        display_name="OpenAI",
        capabilities=("llm", "embeddings", "tts", "image"),
        models={
            "llm": ("gpt-4.1", "gpt-4.1-mini", "gpt-4o-mini"),
            "embeddings": ("text-embedding-3-small", "text-embedding-3-large"),
            "tts": ("gpt-4o-mini-tts", "tts-1"),
            "image": ("gpt-image-1",),
        },
        api_key_env="OPENAI_API_KEY",
    ),
    ProviderOption(
        provider="elevenlabs",
        display_name="ElevenLabs",
        capabilities=("tts",),
        models={"tts": ("eleven_multilingual_v2", "eleven_flash_v2_5")},
        api_key_env="ELEVENLABS_API_KEY",
    ),
    ProviderOption(
        provider="runway",
        display_name="Runway",
        capabilities=("video", "image_to_video"),
        models={"video": ("gen4_turbo",), "image_to_video": ("gen4_turbo",)},
        api_key_env="RUNWAY_API_KEY",
    ),
)


DEFAULT_CONFIGS: dict[str, tuple[str, str]] = {
    "llm": ("mock", "mock-llm"),
    "embeddings": ("mock", "mock-embedding"),
    "tts": ("mock", "mock-tts"),
    "image": ("mock", "mock-image"),
    "video": ("mock", "mock-video"),
    "image_to_video": ("mock", "mock-image-to-video"),
}


def env_path() -> Path:
    return Path(".env").resolve()


def read_env_file(path: Path | None = None) -> dict[str, str]:
    path = path or env_path()
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def write_env_value(key: str, value: str, path: Path | None = None) -> Path:
    path = path or env_path()
    lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else []
    output: list[str] = []
    replaced = False
    for line in lines:
        if line.strip().startswith(f"{key}="):
            output.append(f"{key}={value}")
            replaced = True
        else:
            output.append(line)
    if not replaced:
        output.append(f"{key}={value}")
    path.write_text("\n".join(output).rstrip() + "\n", encoding="utf-8")
    return path


def provider_options() -> list[dict[str, Any]]:
    return [asdict(option) for option in PROVIDERS]


def provider_by_name(provider: str) -> ProviderOption:
    for option in PROVIDERS:
        if option.provider == provider:
            return option
    raise ValueError(f"Unsupported provider: {provider}")


def validate_provider_model(capability: str, provider: str, model: str) -> None:
    if capability not in CAPABILITIES:
        raise ValueError(f"Unsupported capability: {capability}")
    option = provider_by_name(provider)
    if capability not in option.capabilities:
        raise ValueError(f"{provider} does not support {capability}")
    if model not in option.models.get(capability, ()):
        raise ValueError(f"{provider} model {model} is not registered for {capability}")


def ensure_default_provider_configs(settings: Settings | None = None) -> None:
    settings = settings or load_settings()
    init_db(settings)
    with connect(settings) as conn:
        for capability, (provider, model) in DEFAULT_CONFIGS.items():
            conn.execute(
                """
                INSERT INTO provider_configs(capability, provider, model)
                VALUES (?, ?, ?)
                ON CONFLICT(capability) DO NOTHING
                """,
                (capability, provider, model),
            )


def set_provider_config(
    capability: str,
    provider: str,
    model: str,
    settings_json: dict[str, Any] | None = None,
    settings: Settings | None = None,
) -> dict[str, Any]:
    validate_provider_model(capability, provider, model)
    settings = settings or load_settings()
    init_db(settings)
    encoded = json.dumps(settings_json or {}, separators=(",", ":"))
    with connect(settings) as conn:
        conn.execute(
            """
            INSERT INTO provider_configs(capability, provider, model, settings_json)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(capability) DO UPDATE SET
              provider = excluded.provider,
              model = excluded.model,
              settings_json = excluded.settings_json,
              updated_at = CURRENT_TIMESTAMP
            """,
            (capability, provider, model, encoded),
        )
        row = conn.execute("SELECT * FROM provider_configs WHERE capability = ?", (capability,)).fetchone()
        return dict(row)


def get_provider_configs(settings: Settings | None = None) -> list[dict[str, Any]]:
    settings = settings or load_settings()
    ensure_default_provider_configs(settings)
    env_values = read_env_file()
    with connect(settings) as conn:
        rows = conn.execute("SELECT * FROM provider_configs ORDER BY capability").fetchall()
        configs = []
        for row in rows:
            data = dict(row)
            option = provider_by_name(data["provider"])
            api_key_env = option.api_key_env
            data["api_key_env"] = api_key_env
            data["has_api_key"] = bool(api_key_env and env_values.get(api_key_env)) or api_key_env is None
            data["requires_api_key"] = api_key_env is not None
            configs.append(data)
        return configs


def set_provider_api_key(provider: str, api_key: str, path: Path | None = None) -> dict[str, Any]:
    option = provider_by_name(provider)
    if not option.api_key_env:
        raise ValueError(f"{provider} does not require an API key")
    written = write_env_value(option.api_key_env, api_key, path)
    return {"provider": provider, "api_key_env": option.api_key_env, "env_path": str(written), "has_api_key": True}

