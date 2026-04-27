from __future__ import annotations

from pathlib import Path

from scenespark.core.config import Settings
from scenespark.core.repository import Repository
from scenespark.core.search import search_media, search_script


def repo_for(tmp_path: Path) -> Repository:
    return Repository(Settings(database_path=tmp_path / "test.sqlite", workspace_path=tmp_path / "workspace"))


def test_project_scene_character_background_crud(tmp_path: Path) -> None:
    repo = repo_for(tmp_path)
    project = repo.create_project("Pilot", mode="series", prompt="A bright city mystery")
    series = repo.create_series(project["id"], "Season 1")
    episode = repo.create_episode(series["id"], "Episode 1", position=1)
    scene = repo.create_scene(project["id"], "Opening", episode_id=episode["id"], prompt="Hero enters the neon station.")
    character = repo.create_character("Hero", traits="curious")
    background = repo.create_background("Neon Station", mood_style_notes="rainy, reflective")

    repo.attach_character(scene["id"], character["id"])
    updated_scene = repo.attach_background(scene["id"], background["id"])

    assert updated_scene["background_scene_id"] == background["id"]
    assert repo.get("projects", project["id"])["title"] == "Pilot"
    assert repo.list("characters")[0]["name"] == "Hero"


def test_soft_delete_restore_and_purge(tmp_path: Path) -> None:
    repo = repo_for(tmp_path)
    project = repo.create_project("Archive Test")

    repo.soft_delete("projects", project["id"])
    assert repo.list("projects") == []
    assert repo.list("projects", include_deleted=True)[0]["deleted_at"] is not None

    repo.restore("projects", project["id"])
    assert repo.list("projects")[0]["id"] == project["id"]

    repo.purge("projects", project["id"])
    assert repo.list("projects", include_deleted=True) == []


def test_managed_resource_and_media_search(tmp_path: Path) -> None:
    repo = repo_for(tmp_path)
    character = repo.create_character("Mira", description="pilot")
    source = tmp_path / "mira_ref.txt"
    source.write_text("fake image bytes", encoding="utf-8")

    resource = repo.add_resource(
        "character",
        character["id"],
        source,
        "image",
        label="Mira reference",
        notes="silver flight jacket",
        tags="pilot portrait",
    )

    assert Path(resource["stored_path"]).exists()
    with repo.connect() as conn:
        results = search_media(conn, "pilot", limit=5)

    assert results
    assert results[0].metadata["owner_type"] == "character"


def test_semantic_script_search_links_to_scene(tmp_path: Path) -> None:
    repo = repo_for(tmp_path)
    project = repo.create_project("Mystery", mode="movie")
    scene = repo.create_scene(
        project["id"],
        "Station Arrival",
        prompt="A detective arrives at a luminous train terminal.",
    )
    with repo.connect() as conn:
        results = search_script(conn, "detective terminal", limit=5)

    assert results
    assert results[0].metadata["scene_id"] == scene["id"]
    assert results[0].metadata["project_title"] == "Mystery"

