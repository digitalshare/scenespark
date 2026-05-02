from __future__ import annotations

import json
from pathlib import Path

from typer.testing import CliRunner

from scenespark.cli.app import app
from scenespark.cli.docs import build_cli_manifest, build_public_cli_docs


runner = CliRunner()


def command_by_operation(manifest: dict, operation_id: str) -> dict:
    return next(command for command in manifest["commands"] if command["operation_id"] == operation_id)


def test_cli_manifest_includes_nested_command_contracts() -> None:
    manifest = build_cli_manifest(app)

    project_create = command_by_operation(manifest, "project_create")
    title = next(option for option in project_create["options"] if option["name"] == "title")

    assert manifest["schema_version"] == "1.0"
    assert project_create["usage"].startswith("scenespark project create")
    assert title["required"] is True
    assert "--title" in title["opts"]


def test_docs_export_outputs_manifest_json() -> None:
    result = runner.invoke(app, ["docs", "export", "--format", "json"])

    assert result.exit_code == 0
    manifest = json.loads(result.output)
    assert command_by_operation(manifest, "docs_export")["path"] == ["docs", "export"]


def test_build_public_cli_docs_writes_agent_artifacts(tmp_path: Path) -> None:
    written = build_public_cli_docs(app, tmp_path, "https://example.test/cli")

    assert tmp_path.joinpath("latest.json").exists()
    assert tmp_path.joinpath("latest.md").exists()
    assert tmp_path.joinpath("skills", "codex", "SKILL.md").exists()
    assert len(written) == 5
