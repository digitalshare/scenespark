# scenespark Project Plan

## Product Goal

scenespark is a local-first video generation studio for turning prompts or scripts into structured scenes, generated media, and final stitched videos. It supports standalone movie projects and long-running series projects with episodes, scenes, reusable characters, reusable background scenes, managed media resources, and global search.

The first implementation is Python-based, with a Typer CLI for automation, a terminal TUI for studio operations and skill management, and a local FastAPI + React UI for configuration and CRUD workflows.

## Core Decisions

- Language and tooling: Python, `uv`, Typer.
- Local UI: FastAPI backend with React frontend.
- Terminal UI: curses-based TUI launched from the CLI, styled as an agent console with tool and skill panels.
- Storage: SQLite for metadata and indexes; managed workspace folders for uploaded and generated media.
- Secrets: API keys live in `.env`; non-secret provider/model settings live in application config.
- OS support: macOS first.
- Providers: OpenAI-first adapters plus mock providers for local testing and unsupported/expensive stages.
- Project modes: support both `movie` and `series`.
- Video formats:
  - `short`: 9:16, 1080x1920.
  - `long`: 16:9, 1920x1080.
- Subtitles: export both burned-in captions and `.srt`.
- Deletion: soft delete by default, explicit purge for permanent metadata/file removal.
- Skills: reusable generation skills are stored locally, can be enabled/disabled, and are available from both CLI and TUI.

## Product Scope

### Video Projects

- Support CRUD for video projects.
- A project is a full production record containing:
  - title, description, project mode, format target, status
  - prompt input or script input
  - provider/model settings used for generation
  - selected characters and background scenes
  - scenes, episodes, render jobs, assets, subtitles, and exports
- Movie projects can use a direct scene flow or a single default episode internally.
- Series projects use a `Series > Episodes > Scenes` hierarchy.
- Long scripts can be imported in one operation to create the full series, episode, and scene structure.
- Default long-script behavior is to plan the whole script, then render a selected episode, scene range, or full project on demand.

### Characters

- Support global reusable character CRUD.
- Characters are global library records that projects and scenes reference.
- A character profile includes:
  - name
  - description
  - traits
  - visual prompt
  - voice hints
  - notes
  - active/inactive state
- Characters can own managed uploaded image and video resources.
- Scene editors must let users select existing global characters or create new characters inline while writing a scene prompt.
- Scene generation automatically injects selected character context and references into planning, image, and video prompts.

### Background Scenes

- Support global reusable Background Scene CRUD.
- Background scenes represent reusable locations, sets, environments, or recurring visual contexts.
- A background scene profile includes:
  - name
  - description
  - visual prompt
  - mood/style notes
  - optional notes
- Background scenes can own managed uploaded images, videos, and audio.
- Scene editors must let users select existing background scenes or create new global background scenes inline.
- Background scene context is automatically injected into planning, image, and video prompts.
- Uploaded background audio is optional ambience/reference material; it is not always mixed unless explicitly selected for a scene/export.

### Scenes, Episodes, and Series

- Support CRUD for episodes and scenes in series projects.
- Support CRUD for scenes in movie projects.
- Support episode and scene reordering after script import or manual creation.
- Scene records include:
  - title/order
  - prompt
  - narration
  - dialogue
  - subtitles
  - selected characters
  - selected background scene
  - visual direction
  - generation prompts
  - status
  - generated asset links
- Scene prompt editing must support adding characters and background scenes directly from the editor.
- Bulk support in v1 means long-script import plus episode/scene reorder; batch update/delete/move can come later.

### Managed Media Resources

- Uploaded and generated media are copied into scenespark-managed workspace folders.
- Managed resources include images, videos, and audio.
- Resources can be associated with:
  - characters
  - background scenes
  - projects
  - episodes
  - scenes
  - final exports
- Resource metadata includes:
  - resource type
  - label
  - notes
  - tags
  - original filename
  - stored path
  - MIME/type hint
  - owner type
  - owner ID
  - source: uploaded or generated
  - provider metadata when generated
  - soft-delete state

### Global Search

- Support global media search across all managed images, audio, and videos.
- Media search in v1 is metadata/tag based, not AI visual/audio content search.
- Media search fields include:
  - filename
  - label
  - notes
  - tags
  - media type
  - owner type
  - owner name
  - project title
  - series title
  - episode title
  - scene title
  - scene prompt
  - generation prompt
  - provider metadata
- Media results show preview/thumbnail when possible plus:
  - project, series, episode, and scene context
  - owner
  - media type
  - file info
  - tags
  - source
  - association links

- Support global script search across:
  - imported script text
  - project titles
  - series titles
  - episode titles
  - scene prompts
  - narration
  - dialogue
  - subtitles
- Script search is semantic and uses the configured embedding provider/model.
- Store script text chunks with links back to project, series, episode, scene, character mentions, and background scene references.
- Script results show matched text preview plus project, series, episode, scene, script field type, and navigation target.
- Search is exposed in both the local UI and CLI.

### TUI and Skills

- Provide a first-class terminal UI launched with `scenespark tui`.
- Support the complete scenespark CLI command surface from the TUI by prefixing commands with `/`.
- Examples:
  - `/project list`
  - `/project create --title Demo`
  - `/character create --name Mira`
  - `/scene attach-character --scene 1 --character 2`
  - `/search media demo`
  - `/search script detective`
- Match the visual direction of an agent console:
  - large ASCII-style identity panel
  - dark terminal surface
  - yellow/cyan accent text
  - bordered content panels
  - bottom command prompt
  - `/skills` command surface
- The TUI home screen shows:
  - available scenespark tools
  - configured provider families
  - active skills
  - short status and usage hint
- The skills screen shows:
  - supported skill commands
  - installed skill list
  - enabled/disabled state
  - category, name, and description
  - filtered search results
- TUI commands:
  - `/skills`, `/browse`, `/help`
  - `/search <query>`
  - `/add <name> [category]`
  - `/enable <id>`
  - `/disable <id>`
  - `/delete <id>`
  - `/restore <id>`
  - `/home`
  - `/quit`
- TUI command entry supports autosuggestions when the input starts with `/`.
- TUI command entry supports Tab autocomplete for top-level commands and known subcommands.
- TUI-native commands are handled directly; other slash commands dispatch to the existing Typer CLI.
- CLI command output is rendered back inside the TUI so automation commands remain visible without leaving the terminal UI.
- Skills are reusable local records for generation workflows, not Python plugin execution in v1.
- A skill record includes:
  - name
  - category
  - description
  - command
  - enabled state
  - soft-delete state
- Default seeded skills should cover the core video workflow:
  - storyboard
  - voiceover
  - image-prompt
  - video-shot
- CLI skill commands remain the scriptable source of truth for automation.
- The TUI calls the same repository layer as the CLI so skill state stays consistent.

## Architecture

### CLI Layer

- Use Typer for command parsing.
- Load `.env`, application config, and project settings.
- Support both one-command generation and stepwise pipeline commands.
- Print clear progress, statuses, and output paths.
- Provide CRUD and search automation commands.
- Provide scriptable skill management commands.
- Whenever the CLI interface changes, update this plan's CLI command inventory in the same change.
- Regenerate public CLI artifacts after command, option, argument, or description changes:
  `uv run scenespark docs build-public --output public/cli`.

### Terminal TUI Layer

- Use the Python standard-library `curses` module to avoid adding a heavy runtime dependency.
- Launch through the Typer CLI as `scenespark tui`.
- Render a dashboard inspired by the reference agent console.
- Keep the TUI keyboard-driven with a single command prompt.
- Support full CLI command execution from slash commands.
- Start with skills management, full command dispatch, autosuggestions, autocomplete, and high-level studio status.
- Reuse repository and provider services instead of duplicating business logic.
- Keep rendering functions testable without a real terminal session.

### Local UI Layer

- FastAPI serves API endpoints and the React application.
- React UI supports:
  - provider/model configuration
  - project CRUD
  - series/episode/scene CRUD
  - scene prompt editing
  - inline character/background creation
  - character library
  - background scene library
  - managed media upload/browsing
  - global media and script search
- Search results navigate to related project, character, background scene, episode, scene, or media detail pages.

### Config Layer

- Store default provider/model selections for:
  - LLM/story planning
  - embeddings
  - text-to-speech
  - text-to-image
  - text-to-video
  - image-to-video
- Validate required API keys and provider-specific settings.
- Keep secrets in `.env`; keep preferences and non-secret settings in SQLite/config tables.
- Provide CLI and local UI controls to:
  - list available providers and models
  - select one provider/model per capability
  - enter provider API keys into `.env`
  - show whether each selected provider has its required key configured without displaying the secret
- Initial provider registry includes mock local providers for every capability plus OpenAI, ElevenLabs, and Runway options.

### Data Layer

- Use SQLite as the local metadata database.
- Core entities:
  - `Project`
  - `Series`
  - `Episode`
  - `Scene`
  - `Character`
  - `BackgroundScene`
  - `ManagedResource`
  - `ProviderConfig`
  - `Skill`
  - `RenderJob`
  - `ScriptTextChunk`
  - `SearchIndex`
- Use SQLite FTS for exact/fuzzy text filtering where useful.
- Store semantic embedding vectors in SQLite-backed tables for local-first v1.
- Update indexes when projects, episodes, scenes, scripts, characters, backgrounds, or resources are created, edited, deleted, restored, or purged.

### Story Planning Layer

- Convert a prompt or script into a structured project plan.
- Support short-form and long-form output planning.
- For long scripts, create series, episode, and scene records in one import operation.
- Produce stable IDs for generated records.
- Save prompts, scene plans, generated text, and manifest metadata.

### Provider Layer

- Abstract providers behind small interfaces:
  - LLM/story planner
  - embeddings
  - text-to-speech
  - text-to-image
  - text-to-video
  - image-to-video
- Keep provider-specific settings isolated.
- Provide mock providers for offline tests.
- Add retries, timeouts, and useful error messages.

### Asset Pipeline

- Generate or load per-scene:
  - narration audio
  - character dialogue audio
  - subtitle text and timing
  - reference image
  - video clip
  - metadata describing prompts, provider settings, timings, and file paths
- Generate a reference image before video generation for every scene.
- Persist every generated asset as a managed resource.
- Support resume and per-scene regeneration.

### Video Assembly Layer

- Use FFmpeg-based media normalization.
- Normalize clip dimensions, frame rate, audio format, and duration.
- Stitch scene clips in order.
- Mix or attach narration and dialogue audio.
- Include selected ambience when configured for a scene/export.
- Export final video with burned-in subtitles and `.srt`.
- Save final exports as managed media resources.

## CLI Commands

```bash
scenespark init
scenespark config
scenespark tui

scenespark docs export --format json
scenespark docs export --format markdown
scenespark docs export --format skill --agent codex
scenespark docs build-public --output public/cli

scenespark provider list
scenespark provider show
scenespark provider set --capability llm --provider openai --model gpt-4.1
scenespark provider set --capability embeddings --provider openai --model text-embedding-3-small
scenespark provider set-key --provider openai

scenespark project create
scenespark project list
scenespark project show <project-id>
scenespark project update <project-id>
scenespark project delete <project-id>
scenespark project restore <project-id>
scenespark project purge <project-id>

scenespark series create --project <project-id>
scenespark series list --project <project-id>
scenespark series show <series-id>
scenespark series update <series-id>
scenespark series delete <series-id>
scenespark series restore <series-id>
scenespark series purge <series-id>

scenespark episode create --series <series-id>
scenespark episode list --series <series-id>
scenespark episode show <episode-id>
scenespark episode update <episode-id>
scenespark episode delete <episode-id>
scenespark episode restore <episode-id>
scenespark episode purge <episode-id>
scenespark episode reorder --series <series-id>

scenespark scene create --project <project-id>
scenespark scene list --project <project-id>
scenespark scene show <scene-id>
scenespark scene update <scene-id>
scenespark scene delete <scene-id>
scenespark scene restore <scene-id>
scenespark scene purge <scene-id>
scenespark scene reorder --episode <episode-id>
scenespark scene attach-character --scene <scene-id> --character <character-id>
scenespark scene attach-background --scene <scene-id> --background <background-id>

scenespark character create
scenespark character list
scenespark character show <character-id>
scenespark character update <character-id>
scenespark character delete <character-id>
scenespark character restore <character-id>
scenespark character purge <character-id>
scenespark character upload --character <character-id> --file <path>

scenespark background create
scenespark background list
scenespark background show <background-id>
scenespark background update <background-id>
scenespark background delete <background-id>
scenespark background restore <background-id>
scenespark background purge <background-id>
scenespark background upload --background <background-id> --file <path>

scenespark skill create --name <name> --category <category>
scenespark skill list
scenespark skill show <skill-id>
scenespark skill update <skill-id>
scenespark skill enable <skill-id>
scenespark skill disable <skill-id>
scenespark skill delete <skill-id>
scenespark skill restore <skill-id>
scenespark skill purge <skill-id>

scenespark import-script --project <project-id> --script <path>
scenespark generate --prompt "A short sci-fi story about..."
scenespark generate --script story.md
scenespark plan --project <project-id>
scenespark render --project <project-id>
scenespark render --project <project-id> --episode <episode-id>
scenespark render --project <project-id> --scene-range <start>:<end>
scenespark render-scene --project <project-id> --scene <scene-id>
scenespark stitch --project <project-id>
scenespark status --project <project-id>

scenespark search media "<query>"
scenespark search script "<query>"
```

## Milestones

### Milestone 1: Project Foundation

- Set up Python project structure with `uv`.
- Add Typer CLI entrypoint.
- Add `.env` loading.
- Add logging, typed settings, and error handling.
- Add SQLite database initialization.
- Add managed workspace directory creation.

### Milestone 2: Data Model and CRUD

- Add SQLite schemas and migrations for projects, series, episodes, scenes, characters, background scenes, resources, jobs, and config.
- Add SQLite schema and repository operations for skills.
- Add CRUD services with soft delete, restore, and purge.
- Add CLI CRUD commands.
- Add CLI skill management commands.
- Add FastAPI CRUD endpoints.
- Add provider/model config commands, API endpoints, and `.env` API-key writer.

### Milestone 3: Terminal TUI and Skills

- Add `scenespark tui` command.
- Add dashboard rendering with ASCII identity panel, available tools, active skills, and bottom prompt.
- Add skills hub rendering with command list and installed skill table.
- Add TUI command handling for browse, search, add, enable, disable, delete, restore, home, and quit.
- Add TUI dispatch for all scenespark CLI commands through slash-prefixed commands.
- Add autosuggestions for slash commands.
- Add Tab autocomplete for top-level commands and known subcommands.
- Render CLI command output inside the TUI.
- Seed default video-generation skills on first TUI launch.
- Add tests for skill CRUD, renderer output, command handling, and default seed idempotence.

### Milestone 4: Local UI

- Add React app served by FastAPI.
- Add provider/model config page.
- Add provider API-key entry controls that save to `.env` and never echo stored secrets.
- Add project, series, episode, and scene management views.
- Add character and background scene libraries.
- Add upload and resource browsing views.
- Add scene editor with inline character/background creation.

### Milestone 5: Story Planning

- Implement prompt and script ingestion.
- Implement long-script import into series, episodes, and scenes.
- Add mock story planner.
- Add OpenAI-first LLM planner adapter.
- Save scene prompts, narration, dialogue, subtitles, and planning metadata.

### Milestone 6: Provider Interfaces

- Define provider interfaces for LLM, embeddings, TTS, image, and video generation.
- Add provider/model configuration.
- Add mock providers for local testing.
- Add real OpenAI-first adapters where available.
- Add retries, timeouts, and provider error handling.

### Milestone 7: Asset Generation

- Generate narration and character dialogue audio per scene.
- Generate subtitle text and timing per scene.
- Generate reference image per scene before video generation.
- Generate scene videos from text and/or reference images.
- Persist every uploaded/generated asset as a managed resource.
- Support per-scene regeneration and job resume.

### Milestone 8: Video Stitching

- Add FFmpeg-based normalization and stitching.
- Attach/mix narration, dialogue, and selected ambience.
- Export final videos with burned-in subtitles and `.srt`.
- Store final exports as managed resources.

### Milestone 9: Global Search

- Add media search metadata indexing.
- Add script text chunking.
- Add SQLite FTS tables for exact/fuzzy filtering.
- Add SQLite-backed vector storage for semantic script search.
- Add embedding generation through configured embedding provider/model.
- Add search update hooks for create, update, delete, restore, and purge.
- Add CLI search commands.
- Add local UI global search page with filters and previews.

### Milestone 10: Quality and Documentation

- Add tests for schemas, CRUD, soft delete, purge, indexing, provider mocks, and CLI behavior.
- Add tests for TUI rendering and skill command behavior.
- Add UI/API tests for CRUD, uploads, and search.
- Add mock-provider end-to-end pipeline tests.
- Add examples for prompt, script, short, and long workflows.
- Add documentation for setup, `.env`, providers, media storage, search, and common workflows.

## Test Plan

### Unit Tests

- Project mode validation for `movie` and `series`.
- Project, series, episode, scene, character, background, and resource CRUD.
- Soft delete, restore, and purge behavior.
- Managed upload copying and metadata preservation.
- Character and background context injection into generation inputs.
- Media indexing includes uploaded and generated image/audio/video files.
- Script indexing chunks long script text and preserves project/series/episode/scene links.
- Semantic search returns script results through stored embeddings.

### CLI Tests

- CRUD commands work against a test SQLite database.
- Provider commands list models, select a provider/model, save API keys to `.env`, and do not print secret values.
- Skill commands create, list, show, update, enable, disable, soft-delete, restore, and purge skill records.
- `generate --prompt` and `generate --script` create project records and jobs.
- `import-script` creates series, episodes, and scenes in order.
- Reordering episodes/scenes updates ordering without losing generated asset links.
- Rendering selected episode or scene range skips unrelated scenes.
- `search media` returns matching files with hierarchy and owner info.
- `search script` returns matched script text with scene, episode, and series info.
- Search filters narrow results by media type, project, character, background, and scene.

### TUI Tests

- TUI renderer shows available tools, available skills, and installed skill rows.
- `/skills`, `/browse`, and `/help` switch to the skills hub.
- `/search <query>` filters skills by name, category, description, or command.
- `/add <name> [category]` creates a skill.
- `/enable <id>` and `/disable <id>` update skill state.
- `/delete <id>` and `/restore <id>` update soft-delete state.
- Slash commands dispatch to CLI commands such as `/project list`, `/project create --title Demo`, and `/character create --name Mira`.
- `/search media ...` and `/search script ...` dispatch to CLI search instead of the skill filter.
- Autosuggestions appear for slash-prefixed command input.
- Tab autocomplete completes known top-level commands and subcommands.
- Default skill seeding is idempotent.

### API/UI Tests

- Config page stores provider/model choices without exposing secrets.
- Provider API endpoints list options, save selected models, write API keys to `.env`, and return only key presence/status.
- Project detail page supports series, episode, and scene CRUD.
- Scene editor can select existing characters/backgrounds and create new ones inline.
- Character and background libraries accept valid uploads.
- Search page shows previews and related metadata for media results.
- Script results navigate to the correct scene editor location.
- Soft-deleted records are hidden by default and visible only with an explicit deleted filter.

### Pipeline Tests

- Mock-provider end-to-end run creates scene plan, reference images, audio placeholders, subtitles, video placeholders, manifest, and final stitched output placeholder.
- Short and long defaults produce expected format settings.
- Long-series plan-all/render-selected workflow creates full metadata but renders only the requested subset.
- Deleted characters/backgrounds/resources are excluded from new generation unless restored.
- Background ambience is included only when selected for scene/export behavior.

## Assumptions

- scenespark v1 is local-first and single-user.
- SQLite is sufficient for metadata, search indexes, and local vector storage in v1.
- Uploaded resources are copied into managed storage to avoid broken external links.
- Global character and background edits affect future generation, not already exported videos.
- Completed project outputs remain unchanged unless regenerated.
- Search covers all managed media, including character resources, background resources, scene assets, and final exports.
- AI visual/audio content search is out of v1 scope; media search uses metadata and tags.
- Semantic script search uses the configured embedding provider/model.
- A later full studio UI can build on the same FastAPI backend, React frontend, and SQLite data model.
