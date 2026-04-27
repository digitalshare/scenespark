from __future__ import annotations

import shutil
import sqlite3
from pathlib import Path
from typing import Any

from scenespark.core.config import Settings, load_settings
from scenespark.core.db import connect, init_db


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row is not None else None


class Repository:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or load_settings()
        init_db(self.settings)

    def connect(self) -> sqlite3.Connection:
        return connect(self.settings)

    def create_project(self, title: str, mode: str = "movie", description: str = "", format_target: str = "short", prompt: str = "", script_path: str = "") -> dict[str, Any]:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO projects(title, description, mode, format_target, prompt, script_path)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (title, description, mode, format_target, prompt, script_path),
            )
            return self.get("projects", cur.lastrowid, conn=conn)

    def create_series(self, project_id: int, title: str, description: str = "") -> dict[str, Any]:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO series(project_id, title, description) VALUES (?, ?, ?)",
                (project_id, title, description),
            )
            return self.get("series", cur.lastrowid, conn=conn)

    def create_episode(self, series_id: int, title: str, description: str = "", position: int = 0) -> dict[str, Any]:
        with self.connect() as conn:
            cur = conn.execute(
                "INSERT INTO episodes(series_id, title, description, position) VALUES (?, ?, ?, ?)",
                (series_id, title, description, position),
            )
            return self.get("episodes", cur.lastrowid, conn=conn)

    def create_scene(self, project_id: int, title: str, episode_id: int | None = None, prompt: str = "", position: int = 0) -> dict[str, Any]:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO scenes(project_id, episode_id, title, prompt, position)
                VALUES (?, ?, ?, ?, ?)
                """,
                (project_id, episode_id, title, prompt, position),
            )
            return self.get("scenes", cur.lastrowid, conn=conn)

    def create_character(self, name: str, description: str = "", traits: str = "", visual_prompt: str = "", voice_hints: str = "", notes: str = "") -> dict[str, Any]:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO characters(name, description, traits, visual_prompt, voice_hints, notes)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (name, description, traits, visual_prompt, voice_hints, notes),
            )
            return self.get("characters", cur.lastrowid, conn=conn)

    def create_background(self, name: str, description: str = "", visual_prompt: str = "", mood_style_notes: str = "", notes: str = "") -> dict[str, Any]:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO background_scenes(name, description, visual_prompt, mood_style_notes, notes)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, description, visual_prompt, mood_style_notes, notes),
            )
            return self.get("background_scenes", cur.lastrowid, conn=conn)

    def create_skill(self, name: str, category: str = "general", description: str = "", command: str = "", enabled: bool = True) -> dict[str, Any]:
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO skills(name, category, description, command, enabled)
                VALUES (?, ?, ?, ?, ?)
                """,
                (name, category, description, command, int(enabled)),
            )
            return self.get("skills", cur.lastrowid, conn=conn)

    def set_skill_enabled(self, skill_id: int, enabled: bool) -> dict[str, Any]:
        with self.connect() as conn:
            conn.execute(
                "UPDATE skills SET enabled = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (int(enabled), skill_id),
            )
            return self.get("skills", skill_id, conn=conn)

    def attach_character(self, scene_id: int, character_id: int) -> None:
        with self.connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO scene_characters(scene_id, character_id) VALUES (?, ?)",
                (scene_id, character_id),
            )

    def attach_background(self, scene_id: int, background_id: int) -> dict[str, Any]:
        with self.connect() as conn:
            conn.execute(
                "UPDATE scenes SET background_scene_id = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (background_id, scene_id),
            )
            return self.get("scenes", scene_id, conn=conn)

    def add_resource(
        self,
        owner_type: str,
        owner_id: int,
        file_path: Path,
        resource_type: str,
        label: str = "",
        notes: str = "",
        tags: str = "",
        source: str = "uploaded",
        generation_prompt: str = "",
    ) -> dict[str, Any]:
        src = Path(file_path).expanduser().resolve()
        if not src.exists():
            raise FileNotFoundError(src)
        target_dir = self.settings.workspace_path / "media" / owner_type / str(owner_id)
        target_dir.mkdir(parents=True, exist_ok=True)
        target = target_dir / src.name
        if src != target:
            shutil.copy2(src, target)
        with self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO managed_resources(
                  resource_type, label, notes, tags, original_filename, stored_path,
                  mime_hint, owner_type, owner_id, source, generation_prompt
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (resource_type, label, notes, tags, src.name, str(target), "", owner_type, owner_id, source, generation_prompt),
            )
            return self.get("managed_resources", cur.lastrowid, conn=conn)

    def list(self, table: str, include_deleted: bool = False) -> list[dict[str, Any]]:
        self._validate_table(table)
        where = "" if include_deleted else "WHERE deleted_at IS NULL"
        with self.connect() as conn:
            rows = conn.execute(f"SELECT * FROM {table} {where} ORDER BY id").fetchall()
            return [dict(row) for row in rows]

    def get(self, table: str, item_id: int, conn: sqlite3.Connection | None = None) -> dict[str, Any]:
        self._validate_table(table)
        own_conn = conn is None
        conn = conn or self.connect()
        try:
            row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (item_id,)).fetchone()
            if row is None:
                raise KeyError(f"{table} id={item_id} not found")
            return dict(row)
        finally:
            if own_conn:
                conn.close()

    def update(self, table: str, item_id: int, **fields: Any) -> dict[str, Any]:
        self._validate_table(table)
        fields = {key: value for key, value in fields.items() if value is not None}
        if not fields:
            return self.get(table, item_id)
        assignments = ", ".join(f"{key} = ?" for key in fields)
        values = list(fields.values())
        values.append(item_id)
        with self.connect() as conn:
            conn.execute(
                f"UPDATE {table} SET {assignments}, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                values,
            )
            return self.get(table, item_id, conn=conn)

    def soft_delete(self, table: str, item_id: int) -> None:
        self._validate_table(table)
        with self.connect() as conn:
            conn.execute(f"UPDATE {table} SET deleted_at = CURRENT_TIMESTAMP WHERE id = ?", (item_id,))

    def restore(self, table: str, item_id: int) -> None:
        self._validate_table(table)
        with self.connect() as conn:
            conn.execute(f"UPDATE {table} SET deleted_at = NULL WHERE id = ?", (item_id,))

    def purge(self, table: str, item_id: int) -> None:
        self._validate_table(table)
        with self.connect() as conn:
            conn.execute(f"DELETE FROM {table} WHERE id = ?", (item_id,))

    @staticmethod
    def _validate_table(table: str) -> None:
        allowed = {
            "projects",
            "series",
            "episodes",
            "scenes",
            "characters",
            "background_scenes",
            "managed_resources",
            "provider_configs",
            "skills",
            "render_jobs",
            "script_text_chunks",
        }
        if table not in allowed:
            raise ValueError(f"Unsupported table: {table}")
