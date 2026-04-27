from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    database_path: Path
    workspace_path: Path


def default_workspace() -> Path:
    return Path(os.environ.get("SCENESPARK_WORKSPACE", ".scenespark")).resolve()


def load_settings() -> Settings:
    workspace = default_workspace()
    database = Path(os.environ.get("SCENESPARK_DB", workspace / "scenespark.sqlite")).resolve()
    return Settings(database_path=database, workspace_path=workspace)

