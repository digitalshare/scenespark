from __future__ import annotations

from pathlib import Path

from scenespark.cli.tui import (
    TuiState,
    autocomplete_command,
    command_suggestions,
    execute_command,
    render_home,
    render_skills,
    seed_default_skills,
)
from scenespark.core.config import Settings
from scenespark.core.repository import Repository


def repo_for(tmp_path: Path) -> Repository:
    return Repository(Settings(database_path=tmp_path / "test.sqlite", workspace_path=tmp_path / "workspace"))


def test_skill_crud_and_enabled_state(tmp_path: Path) -> None:
    repo = repo_for(tmp_path)

    skill = repo.create_skill("storyboard", "creative", "Split a script into scenes", "generate storyboard")
    disabled = repo.set_skill_enabled(skill["id"], False)

    assert disabled["enabled"] == 0
    assert repo.list("skills")[0]["name"] == "storyboard"

    repo.soft_delete("skills", skill["id"])
    assert repo.list("skills") == []
    assert repo.list("skills", include_deleted=True)[0]["deleted_at"] is not None


def test_tui_renderers_include_tools_and_skills(tmp_path: Path) -> None:
    repo = repo_for(tmp_path)
    repo.create_skill("voiceover", "audio", "Prepare narration", "generate voiceover")

    home = "\n".join(render_home(repo, width=90, height=24))
    skills = "\n".join(render_skills(repo, width=90, height=24, state=TuiState(view="skills")))

    assert "Available Tools" in home
    assert "Available Skills" in home
    assert "voiceover" in home
    assert "Skills Hub Commands" in skills
    assert "voiceover" in skills


def test_tui_commands_manage_skills(tmp_path: Path) -> None:
    repo = repo_for(tmp_path)
    state = TuiState()

    assert execute_command(repo, state, "/add image-prompt media")
    skill = repo.list("skills")[0]
    assert skill["name"] == "image-prompt"
    assert skill["category"] == "media"

    assert execute_command(repo, state, f"/disable {skill['id']}")
    assert repo.get("skills", skill["id"])["enabled"] == 0

    assert execute_command(repo, state, f"/enable {skill['id']}")
    assert repo.get("skills", skill["id"])["enabled"] == 1

    assert execute_command(repo, state, "/search image")
    assert state.view == "skills"
    assert state.query == "image"


def test_tui_dispatches_slash_commands_to_cli(tmp_path: Path) -> None:
    repo = repo_for(tmp_path)
    state = TuiState()

    assert execute_command(repo, state, "/project create --title Demo")
    assert repo.list("projects")[0]["title"] == "Demo"
    assert "Demo" in state.command_output

    assert execute_command(repo, state, "/character create --name Mira")
    assert repo.list("characters")[0]["name"] == "Mira"

    assert execute_command(repo, state, "/project list")
    assert "Demo" in state.command_output


def test_tui_dispatches_cli_search_without_shadowing_skill_filter(tmp_path: Path) -> None:
    repo = repo_for(tmp_path)
    state = TuiState()

    project = repo.create_project("Mystery")
    repo.create_scene(project["id"], "Opening", prompt="Detective enters a bright station.")

    assert execute_command(repo, state, "/search detective")
    assert state.view == "skills"
    assert state.query == "detective"

    assert execute_command(repo, state, "/search script detective")
    assert "Detective enters" in state.command_output


def test_tui_autosuggests_and_autocompletes_slash_commands() -> None:
    assert "/project" in command_suggestions("/pro")
    assert "/project list" in command_suggestions("/project l")
    assert "/character create" in command_suggestions("/character c")
    assert autocomplete_command("/proj") == "/project "
    assert autocomplete_command("/project l") == "/project list "


def test_seed_default_skills_is_idempotent(tmp_path: Path) -> None:
    repo = repo_for(tmp_path)

    seed_default_skills(repo)
    first_count = len(repo.list("skills"))
    seed_default_skills(repo)

    assert first_count >= 4
    assert len(repo.list("skills")) == first_count
