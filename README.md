# scenespark

scenespark is a local-first video generation studio for prompts, scripts, scenes, reusable characters, reusable background scenes, managed media, and global search.

## Quick Start

```bash
uv sync --extra dev
uv run scenespark init
uv run scenespark provider list
uv run scenespark provider set --capability llm --provider openai --model gpt-4.1-mini
uv run scenespark provider set-key --provider openai
uv run scenespark project create --title "Demo" --mode movie
uv run scenespark search media "demo"
uv run uvicorn scenespark.api.app:create_app --factory --reload
```

The current implementation provides the project foundation from `PLAN.md`: SQLite metadata, managed media folders, CRUD services, provider/model configuration, `.env` API-key entry, CLI commands, FastAPI routes, a static local UI shell, and metadata/semantic search primitives. Model generation providers include mock local options so the pipeline can be tested without API calls.

API keys are stored in `.env`, not SQLite. Provider status commands and API responses only show whether a key is configured.
