from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import typer

from scenespark.cli.tui import run_tui
from scenespark.cli.docs import (
    DEFAULT_PUBLIC_BASE_URL,
    build_cli_manifest,
    build_public_cli_docs,
    render_cli_markdown,
    render_manifest_json,
    render_skill_markdown,
)
from scenespark.core.db import init_db
from scenespark.core.providers import (
    get_provider_configs,
    provider_options,
    set_provider_api_key,
    set_provider_config,
)
from scenespark.core.repository import Repository
from scenespark.core.search import search_media, search_script

app = typer.Typer(help="scenespark local-first video generation studio.")
provider_app = typer.Typer(help="Provider/model configuration commands.")
project_app = typer.Typer(help="Project CRUD commands.")
series_app = typer.Typer(help="Series CRUD commands.")
episode_app = typer.Typer(help="Episode CRUD commands.")
scene_app = typer.Typer(help="Scene CRUD commands.")
character_app = typer.Typer(help="Global character commands.")
background_app = typer.Typer(help="Global background scene commands.")
search_app = typer.Typer(help="Global search commands.")
skill_app = typer.Typer(help="Reusable generation skill commands.")
docs_app = typer.Typer(help="Generated CLI contract and public documentation commands.")

app.add_typer(provider_app, name="provider")
app.add_typer(project_app, name="project")
app.add_typer(series_app, name="series")
app.add_typer(episode_app, name="episode")
app.add_typer(scene_app, name="scene")
app.add_typer(character_app, name="character")
app.add_typer(background_app, name="background")
app.add_typer(search_app, name="search")
app.add_typer(skill_app, name="skill")
app.add_typer(docs_app, name="docs")


def echo_json(value) -> None:
    typer.echo(json.dumps(value, indent=2, default=str))


def echo_or_write(text: str, output: Optional[Path]) -> None:
    if output is None:
        typer.echo(text, nl=False)
        return
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(text, encoding="utf-8")
    typer.echo(f"Wrote {output}")


@app.command()
def init() -> None:
    """Initialize the local scenespark workspace and SQLite database."""
    path = init_db()
    typer.echo(f"Initialized scenespark database: {path}")


@app.command()
def config() -> None:
    """Show current provider/model setup without exposing API keys."""
    echo_json(get_provider_configs())


@app.command()
def tui() -> None:
    """Open the terminal studio dashboard and skill manager."""
    run_tui()


@docs_app.command("export")
def docs_export(
    format: str = typer.Option("json", "--format", "-f", help="One of: json, markdown, skill."),
    output: Optional[Path] = typer.Option(None, "--output", "-o", help="Write output to a file instead of stdout."),
    agent: str = typer.Option("codex", "--agent", help="Agent profile name for --format skill."),
    public_base_url: str = typer.Option(DEFAULT_PUBLIC_BASE_URL, "--public-base-url"),
) -> None:
    """Export the generated CLI contract as JSON, Markdown, or agent skill text."""
    manifest = build_cli_manifest(app)
    manifest_url = f"{public_base_url.rstrip('/')}/latest.json"
    if format == "json":
        text = render_manifest_json(manifest)
    elif format in {"markdown", "md"}:
        text = render_cli_markdown(manifest, manifest_url)
    elif format == "skill":
        text = render_skill_markdown(manifest, agent, manifest_url)
    else:
        raise typer.BadParameter("format must be one of: json, markdown, skill")
    echo_or_write(text, output)


@docs_app.command("build-public")
def docs_build_public(
    output: Path = typer.Option(Path("public/cli"), "--output", "-o"),
    public_base_url: str = typer.Option(DEFAULT_PUBLIC_BASE_URL, "--public-base-url"),
) -> None:
    """Build public CLI JSON, Markdown, and agent skill artifacts."""
    written = build_public_cli_docs(app, output, public_base_url)
    for path in written:
        typer.echo(f"Wrote {path}")


@provider_app.command("list")
def provider_list() -> None:
    """List built-in providers, supported capabilities, and registered models."""
    echo_json(provider_options())


@provider_app.command("show")
def provider_show() -> None:
    """Show selected provider/model configuration and API-key status."""
    echo_json(get_provider_configs())


@provider_app.command("set")
def provider_set(
    capability: str = typer.Option(..., "--capability", "-c"),
    provider: str = typer.Option(..., "--provider", "-p"),
    model: str = typer.Option(..., "--model", "-m"),
) -> None:
    """Select the provider and model for one capability."""
    echo_json(set_provider_config(capability, provider, model))


@provider_app.command("set-key")
def provider_set_key(
    provider: str = typer.Option(..., "--provider", "-p"),
    api_key: Optional[str] = typer.Option(None, "--api-key", help="Omit to enter the key securely."),
) -> None:
    """Write a provider API key to .env without storing it in SQLite."""
    if api_key is None:
        api_key = typer.prompt("API key", hide_input=True, confirmation_prompt=True)
    result = set_provider_api_key(provider, api_key)
    typer.echo(f"Saved {result['api_key_env']} to {result['env_path']}")


@project_app.command("create")
def project_create(
    title: str = typer.Option(..., "--title", "-t"),
    mode: str = typer.Option("movie", "--mode"),
    description: str = "",
    format_target: str = typer.Option("short", "--format"),
    prompt: str = "",
    script_path: str = "",
) -> None:
    echo_json(Repository().create_project(title, mode, description, format_target, prompt, script_path))


@project_app.command("list")
def project_list(include_deleted: bool = False) -> None:
    echo_json(Repository().list("projects", include_deleted))


@project_app.command("show")
def project_show(project_id: int) -> None:
    echo_json(Repository().get("projects", project_id))


@project_app.command("update")
def project_update(project_id: int, title: Optional[str] = None, description: Optional[str] = None, status: Optional[str] = None) -> None:
    echo_json(Repository().update("projects", project_id, title=title, description=description, status=status))


@project_app.command("delete")
def project_delete(project_id: int) -> None:
    Repository().soft_delete("projects", project_id)
    typer.echo(f"Deleted project {project_id}")


@project_app.command("restore")
def project_restore(project_id: int) -> None:
    Repository().restore("projects", project_id)
    typer.echo(f"Restored project {project_id}")


@project_app.command("purge")
def project_purge(project_id: int) -> None:
    Repository().purge("projects", project_id)
    typer.echo(f"Purged project {project_id}")


@series_app.command("create")
def series_create(project: int = typer.Option(..., "--project"), title: str = typer.Option(..., "--title"), description: str = "") -> None:
    echo_json(Repository().create_series(project, title, description))


@series_app.command("list")
def series_list(include_deleted: bool = False) -> None:
    echo_json(Repository().list("series", include_deleted))


@series_app.command("show")
def series_show(series_id: int) -> None:
    echo_json(Repository().get("series", series_id))


@series_app.command("update")
def series_update(series_id: int, title: Optional[str] = None, description: Optional[str] = None) -> None:
    echo_json(Repository().update("series", series_id, title=title, description=description))


@series_app.command("delete")
def series_delete(series_id: int) -> None:
    Repository().soft_delete("series", series_id)
    typer.echo(f"Deleted series {series_id}")


@series_app.command("restore")
def series_restore(series_id: int) -> None:
    Repository().restore("series", series_id)
    typer.echo(f"Restored series {series_id}")


@series_app.command("purge")
def series_purge(series_id: int) -> None:
    Repository().purge("series", series_id)
    typer.echo(f"Purged series {series_id}")


@episode_app.command("create")
def episode_create(series: int = typer.Option(..., "--series"), title: str = typer.Option(..., "--title"), description: str = "", position: int = 0) -> None:
    echo_json(Repository().create_episode(series, title, description, position))


@episode_app.command("list")
def episode_list(include_deleted: bool = False) -> None:
    echo_json(Repository().list("episodes", include_deleted))


@episode_app.command("show")
def episode_show(episode_id: int) -> None:
    echo_json(Repository().get("episodes", episode_id))


@episode_app.command("update")
def episode_update(episode_id: int, title: Optional[str] = None, description: Optional[str] = None, position: Optional[int] = None) -> None:
    echo_json(Repository().update("episodes", episode_id, title=title, description=description, position=position))


@episode_app.command("delete")
def episode_delete(episode_id: int) -> None:
    Repository().soft_delete("episodes", episode_id)
    typer.echo(f"Deleted episode {episode_id}")


@episode_app.command("restore")
def episode_restore(episode_id: int) -> None:
    Repository().restore("episodes", episode_id)
    typer.echo(f"Restored episode {episode_id}")


@episode_app.command("purge")
def episode_purge(episode_id: int) -> None:
    Repository().purge("episodes", episode_id)
    typer.echo(f"Purged episode {episode_id}")


@scene_app.command("create")
def scene_create(
    project: int = typer.Option(..., "--project"),
    title: str = typer.Option(..., "--title"),
    episode: Optional[int] = typer.Option(None, "--episode"),
    prompt: str = "",
    position: int = 0,
) -> None:
    echo_json(Repository().create_scene(project, title, episode, prompt, position))


@scene_app.command("list")
def scene_list(include_deleted: bool = False) -> None:
    echo_json(Repository().list("scenes", include_deleted))


@scene_app.command("show")
def scene_show(scene_id: int) -> None:
    echo_json(Repository().get("scenes", scene_id))


@scene_app.command("update")
def scene_update(
    scene_id: int,
    title: Optional[str] = None,
    prompt: Optional[str] = None,
    narration: Optional[str] = None,
    dialogue: Optional[str] = None,
    subtitles: Optional[str] = None,
    visual_direction: Optional[str] = None,
    position: Optional[int] = None,
) -> None:
    echo_json(
        Repository().update(
            "scenes",
            scene_id,
            title=title,
            prompt=prompt,
            narration=narration,
            dialogue=dialogue,
            subtitles=subtitles,
            visual_direction=visual_direction,
            position=position,
        )
    )


@scene_app.command("delete")
def scene_delete(scene_id: int) -> None:
    Repository().soft_delete("scenes", scene_id)
    typer.echo(f"Deleted scene {scene_id}")


@scene_app.command("restore")
def scene_restore(scene_id: int) -> None:
    Repository().restore("scenes", scene_id)
    typer.echo(f"Restored scene {scene_id}")


@scene_app.command("purge")
def scene_purge(scene_id: int) -> None:
    Repository().purge("scenes", scene_id)
    typer.echo(f"Purged scene {scene_id}")


@scene_app.command("attach-character")
def scene_attach_character(scene: int = typer.Option(..., "--scene"), character: int = typer.Option(..., "--character")) -> None:
    Repository().attach_character(scene, character)
    typer.echo(f"Attached character {character} to scene {scene}")


@scene_app.command("attach-background")
def scene_attach_background(scene: int = typer.Option(..., "--scene"), background: int = typer.Option(..., "--background")) -> None:
    echo_json(Repository().attach_background(scene, background))


@character_app.command("create")
def character_create(
    name: str = typer.Option(..., "--name"),
    description: str = "",
    traits: str = "",
    visual_prompt: str = "",
    voice_hints: str = "",
    notes: str = "",
) -> None:
    echo_json(Repository().create_character(name, description, traits, visual_prompt, voice_hints, notes))


@character_app.command("list")
def character_list(include_deleted: bool = False) -> None:
    echo_json(Repository().list("characters", include_deleted))


@character_app.command("show")
def character_show(character_id: int) -> None:
    echo_json(Repository().get("characters", character_id))


@character_app.command("update")
def character_update(character_id: int, name: Optional[str] = None, description: Optional[str] = None, traits: Optional[str] = None, visual_prompt: Optional[str] = None, voice_hints: Optional[str] = None, notes: Optional[str] = None) -> None:
    echo_json(Repository().update("characters", character_id, name=name, description=description, traits=traits, visual_prompt=visual_prompt, voice_hints=voice_hints, notes=notes))


@character_app.command("delete")
def character_delete(character_id: int) -> None:
    Repository().soft_delete("characters", character_id)
    typer.echo(f"Deleted character {character_id}")


@character_app.command("restore")
def character_restore(character_id: int) -> None:
    Repository().restore("characters", character_id)
    typer.echo(f"Restored character {character_id}")


@character_app.command("purge")
def character_purge(character_id: int) -> None:
    Repository().purge("characters", character_id)
    typer.echo(f"Purged character {character_id}")


@character_app.command("upload")
def character_upload(character: int = typer.Option(..., "--character"), file: Path = typer.Option(..., "--file"), resource_type: str = "image", label: str = "", tags: str = "") -> None:
    echo_json(Repository().add_resource("character", character, file, resource_type, label=label, tags=tags))


@background_app.command("create")
def background_create(
    name: str = typer.Option(..., "--name"),
    description: str = "",
    visual_prompt: str = "",
    mood_style_notes: str = "",
    notes: str = "",
) -> None:
    echo_json(Repository().create_background(name, description, visual_prompt, mood_style_notes, notes))


@background_app.command("list")
def background_list(include_deleted: bool = False) -> None:
    echo_json(Repository().list("background_scenes", include_deleted))


@background_app.command("show")
def background_show(background_id: int) -> None:
    echo_json(Repository().get("background_scenes", background_id))


@background_app.command("update")
def background_update(background_id: int, name: Optional[str] = None, description: Optional[str] = None, visual_prompt: Optional[str] = None, mood_style_notes: Optional[str] = None, notes: Optional[str] = None) -> None:
    echo_json(Repository().update("background_scenes", background_id, name=name, description=description, visual_prompt=visual_prompt, mood_style_notes=mood_style_notes, notes=notes))


@background_app.command("delete")
def background_delete(background_id: int) -> None:
    Repository().soft_delete("background_scenes", background_id)
    typer.echo(f"Deleted background {background_id}")


@background_app.command("restore")
def background_restore(background_id: int) -> None:
    Repository().restore("background_scenes", background_id)
    typer.echo(f"Restored background {background_id}")


@background_app.command("purge")
def background_purge(background_id: int) -> None:
    Repository().purge("background_scenes", background_id)
    typer.echo(f"Purged background {background_id}")


@background_app.command("upload")
def background_upload(background: int = typer.Option(..., "--background"), file: Path = typer.Option(..., "--file"), resource_type: str = "image", label: str = "", tags: str = "") -> None:
    echo_json(Repository().add_resource("background", background, file, resource_type, label=label, tags=tags))


@skill_app.command("create")
def skill_create(
    name: str = typer.Option(..., "--name"),
    category: str = typer.Option("general", "--category", "-c"),
    description: str = "",
    command: str = "",
    enabled: bool = True,
) -> None:
    """Create a reusable generation skill shown in the TUI."""
    echo_json(Repository().create_skill(name, category, description, command, enabled))


@skill_app.command("list")
def skill_list(include_deleted: bool = False) -> None:
    """List reusable generation skills."""
    echo_json(Repository().list("skills", include_deleted))


@skill_app.command("show")
def skill_show(skill_id: int) -> None:
    """Show one reusable generation skill."""
    echo_json(Repository().get("skills", skill_id))


@skill_app.command("update")
def skill_update(
    skill_id: int,
    name: Optional[str] = None,
    category: Optional[str] = None,
    description: Optional[str] = None,
    command: Optional[str] = None,
) -> None:
    """Update a reusable generation skill."""
    echo_json(Repository().update("skills", skill_id, name=name, category=category, description=description, command=command))


@skill_app.command("enable")
def skill_enable(skill_id: int) -> None:
    """Enable a skill in the TUI."""
    echo_json(Repository().set_skill_enabled(skill_id, True))


@skill_app.command("disable")
def skill_disable(skill_id: int) -> None:
    """Disable a skill in the TUI."""
    echo_json(Repository().set_skill_enabled(skill_id, False))


@skill_app.command("delete")
def skill_delete(skill_id: int) -> None:
    Repository().soft_delete("skills", skill_id)
    typer.echo(f"Deleted skill {skill_id}")


@skill_app.command("restore")
def skill_restore(skill_id: int) -> None:
    Repository().restore("skills", skill_id)
    typer.echo(f"Restored skill {skill_id}")


@skill_app.command("purge")
def skill_purge(skill_id: int) -> None:
    Repository().purge("skills", skill_id)
    typer.echo(f"Purged skill {skill_id}")


@app.command("generate")
def generate(prompt: str = "", script: Optional[Path] = None, format_target: str = typer.Option("short", "--format")) -> None:
    """Create a draft project from a prompt or script path."""
    if not prompt and not script:
        raise typer.BadParameter("Provide --prompt or --script")
    title = prompt[:60] if prompt else script.stem
    project = Repository().create_project(title=title, mode="movie", format_target=format_target, prompt=prompt, script_path=str(script or ""))
    echo_json(project)


@app.command("import-script")
def import_script(project: int = typer.Option(..., "--project"), script: Path = typer.Option(..., "--script")) -> None:
    """Import a script as simple ordered scenes split by blank lines."""
    text = script.read_text(encoding="utf-8")
    repo = Repository()
    created = []
    for index, chunk in enumerate([part.strip() for part in text.split("\n\n") if part.strip()], start=1):
        created.append(repo.create_scene(project, f"Scene {index}", prompt=chunk, position=index))
    echo_json(created)


@search_app.command("media")
def search_media_command(query: str, limit: int = 20) -> None:
    repo = Repository()
    with repo.connect() as conn:
        echo_json([result.__dict__ for result in search_media(conn, query, limit)])


@search_app.command("script")
def search_script_command(query: str, limit: int = 20) -> None:
    repo = Repository()
    with repo.connect() as conn:
        echo_json([result.__dict__ for result in search_script(conn, query, limit)])
