from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, UploadFile
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from scenespark.core.providers import (
    get_provider_configs,
    provider_options,
    set_provider_api_key,
    set_provider_config,
)
from scenespark.core.repository import Repository
from scenespark.core.search import search_media, search_script


class ProjectCreate(BaseModel):
    title: str
    mode: str = "movie"
    description: str = ""
    format_target: str = "short"
    prompt: str = ""
    script_path: str = ""


class SceneCreate(BaseModel):
    project_id: int
    title: str
    episode_id: int | None = None
    prompt: str = ""
    position: int = 0


class CharacterCreate(BaseModel):
    name: str
    description: str = ""
    traits: str = ""
    visual_prompt: str = ""
    voice_hints: str = ""
    notes: str = ""


class BackgroundCreate(BaseModel):
    name: str
    description: str = ""
    visual_prompt: str = ""
    mood_style_notes: str = ""
    notes: str = ""


class ProviderConfigSet(BaseModel):
    capability: str
    provider: str
    model: str
    settings_json: dict = {}


class ProviderKeySet(BaseModel):
    provider: str
    api_key: str


def create_app() -> FastAPI:
    app = FastAPI(title="scenespark")
    repo = Repository()

    @app.get("/", response_class=HTMLResponse)
    def home() -> str:
        static = Path(__file__).resolve().parents[1] / "static" / "index.html"
        return static.read_text(encoding="utf-8")

    @app.get("/api/projects")
    def list_projects(include_deleted: bool = False):
        return repo.list("projects", include_deleted)

    @app.post("/api/projects")
    def create_project(payload: ProjectCreate):
        return repo.create_project(**payload.model_dump())

    @app.get("/api/scenes")
    def list_scenes(include_deleted: bool = False):
        return repo.list("scenes", include_deleted)

    @app.post("/api/scenes")
    def create_scene(payload: SceneCreate):
        return repo.create_scene(**payload.model_dump())

    @app.get("/api/characters")
    def list_characters(include_deleted: bool = False):
        return repo.list("characters", include_deleted)

    @app.post("/api/characters")
    def create_character(payload: CharacterCreate):
        return repo.create_character(**payload.model_dump())

    @app.get("/api/backgrounds")
    def list_backgrounds(include_deleted: bool = False):
        return repo.list("background_scenes", include_deleted)

    @app.post("/api/backgrounds")
    def create_background(payload: BackgroundCreate):
        return repo.create_background(**payload.model_dump())

    @app.get("/api/providers/options")
    def api_provider_options():
        return provider_options()

    @app.get("/api/providers/config")
    def api_provider_config():
        return get_provider_configs()

    @app.put("/api/providers/config")
    def api_set_provider_config(payload: ProviderConfigSet):
        return set_provider_config(**payload.model_dump())

    @app.post("/api/providers/key")
    def api_set_provider_key(payload: ProviderKeySet):
        return set_provider_api_key(payload.provider, payload.api_key)

    @app.post("/api/resources/{owner_type}/{owner_id}")
    async def upload_resource(owner_type: str, owner_id: int, resource_type: str, file: UploadFile = File(...)):
        upload_dir = repo.settings.workspace_path / "uploads"
        upload_dir.mkdir(parents=True, exist_ok=True)
        temp_path = upload_dir / file.filename
        temp_path.write_bytes(await file.read())
        return repo.add_resource(owner_type, owner_id, temp_path, resource_type, label=file.filename)

    @app.get("/api/search/media")
    def api_search_media(q: str, limit: int = 20):
        with repo.connect() as conn:
            return [result.__dict__ for result in search_media(conn, q, limit)]

    @app.get("/api/search/script")
    def api_search_script(q: str, limit: int = 20):
        with repo.connect() as conn:
            return [result.__dict__ for result in search_script(conn, q, limit)]

    return app


app = create_app()
