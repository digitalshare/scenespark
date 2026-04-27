from __future__ import annotations

from pathlib import Path

import pytest

from scenespark.core.config import Settings
from scenespark.core.providers import (
    get_provider_configs,
    provider_options,
    set_provider_api_key,
    set_provider_config,
)


def settings_for(tmp_path: Path) -> Settings:
    return Settings(database_path=tmp_path / "test.sqlite", workspace_path=tmp_path / "workspace")


def test_provider_options_include_mock_and_openai() -> None:
    providers = {item["provider"]: item for item in provider_options()}

    assert "mock" in providers
    assert "openai" in providers
    assert "llm" in providers["openai"]["capabilities"]
    assert "text-embedding-3-small" in providers["openai"]["models"]["embeddings"]


def test_set_provider_config_validates_model(tmp_path: Path) -> None:
    settings = settings_for(tmp_path)

    config = set_provider_config("llm", "openai", "gpt-4.1-mini", settings=settings)
    assert config["capability"] == "llm"
    assert config["provider"] == "openai"
    assert config["model"] == "gpt-4.1-mini"

    with pytest.raises(ValueError):
        set_provider_config("tts", "openai", "gpt-4.1-mini", settings=settings)


def test_api_key_written_to_env_and_status_masks_secret(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    settings = settings_for(tmp_path)

    set_provider_config("llm", "openai", "gpt-4.1", settings=settings)
    result = set_provider_api_key("openai", "sk-test-secret", path=tmp_path / ".env")
    configs = get_provider_configs(settings)
    llm_config = next(item for item in configs if item["capability"] == "llm")

    assert result["api_key_env"] == "OPENAI_API_KEY"
    assert "OPENAI_API_KEY=sk-test-secret" in (tmp_path / ".env").read_text(encoding="utf-8")
    assert llm_config["has_api_key"] is True
    assert "sk-test-secret" not in str(llm_config)

