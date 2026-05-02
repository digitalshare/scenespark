# scenespark CLI

scenespark local-first video generation studio.

This page is generated from the Typer command tree. Do not edit it by hand.

## Agent Contract

- Schema version: `1.0`
- Executable: `scenespark`
- Data-returning commands generally print JSON to stdout.
- Provider API keys are stored in `.env`; status commands expose key presence only.
- Machine-readable manifest: `https://digitalshare.github.io/scenespark/cli/latest.json`

## Environment

- `SCENESPARK_WORKSPACE`: Optional workspace directory. Defaults to .scenespark.
- `SCENESPARK_DB`: Optional SQLite database path. Defaults to <workspace>/scenespark.sqlite.

## Commands

### `background create`

Create a global background scene.

```bash
scenespark background create --name <NAME> [--description <DESCRIPTION>] [--visual-prompt <VISUAL-PROMPT>] [--mood-style-notes <MOOD-STYLE-NOTES>] [--notes <NOTES>]
```

Options:

- `--name` `STRING` required=true
- `--description` `STRING` required=false default=``
- `--visual-prompt` `STRING` required=false default=``
- `--mood-style-notes` `STRING` required=false default=``
- `--notes` `STRING` required=false default=``

### `background delete`

Soft-delete a global background scene.

```bash
scenespark background delete <background-id>
```

Arguments:

- `background_id` `INT` required=true

### `background list`

List global background scene records.

```bash
scenespark background list [--include-deleted/--no-include-deleted]
```

Options:

- `--include-deleted, --no-include-deleted` `BOOL` required=false default=`False`

### `background purge`

Permanently purge a global background scene.

```bash
scenespark background purge <background-id>
```

Arguments:

- `background_id` `INT` required=true

### `background restore`

Restore a soft-deleted global background scene.

```bash
scenespark background restore <background-id>
```

Arguments:

- `background_id` `INT` required=true

### `background show`

Show one global background scene.

```bash
scenespark background show <background-id>
```

Arguments:

- `background_id` `INT` required=true

### `background update`

Update a global background scene.

```bash
scenespark background update <background-id> [--name <NAME>] [--description <DESCRIPTION>] [--visual-prompt <VISUAL-PROMPT>] [--mood-style-notes <MOOD-STYLE-NOTES>] [--notes <NOTES>]
```

Arguments:

- `background_id` `INT` required=true

Options:

- `--name` `STRING` required=false
- `--description` `STRING` required=false
- `--visual-prompt` `STRING` required=false
- `--mood-style-notes` `STRING` required=false
- `--notes` `STRING` required=false

### `background upload`

Upload a media resource for a global background scene.

```bash
scenespark background upload --background <BACKGROUND> --file <FILE> [--resource-type <RESOURCE-TYPE>] [--label <LABEL>] [--tags <TAGS>]
```

Options:

- `--background` `INT` required=true
- `--file` `PATH` required=true
- `--resource-type` `STRING` required=false default=`image`
- `--label` `STRING` required=false default=``
- `--tags` `STRING` required=false default=``

### `character create`

Create a global character.

```bash
scenespark character create --name <NAME> [--description <DESCRIPTION>] [--traits <TRAITS>] [--visual-prompt <VISUAL-PROMPT>] [--voice-hints <VOICE-HINTS>] [--notes <NOTES>]
```

Options:

- `--name` `STRING` required=true
- `--description` `STRING` required=false default=``
- `--traits` `STRING` required=false default=``
- `--visual-prompt` `STRING` required=false default=``
- `--voice-hints` `STRING` required=false default=``
- `--notes` `STRING` required=false default=``

### `character delete`

Soft-delete a global character.

```bash
scenespark character delete <character-id>
```

Arguments:

- `character_id` `INT` required=true

### `character list`

List global character records.

```bash
scenespark character list [--include-deleted/--no-include-deleted]
```

Options:

- `--include-deleted, --no-include-deleted` `BOOL` required=false default=`False`

### `character purge`

Permanently purge a global character.

```bash
scenespark character purge <character-id>
```

Arguments:

- `character_id` `INT` required=true

### `character restore`

Restore a soft-deleted global character.

```bash
scenespark character restore <character-id>
```

Arguments:

- `character_id` `INT` required=true

### `character show`

Show one global character.

```bash
scenespark character show <character-id>
```

Arguments:

- `character_id` `INT` required=true

### `character update`

Update a global character.

```bash
scenespark character update <character-id> [--name <NAME>] [--description <DESCRIPTION>] [--traits <TRAITS>] [--visual-prompt <VISUAL-PROMPT>] [--voice-hints <VOICE-HINTS>] [--notes <NOTES>]
```

Arguments:

- `character_id` `INT` required=true

Options:

- `--name` `STRING` required=false
- `--description` `STRING` required=false
- `--traits` `STRING` required=false
- `--visual-prompt` `STRING` required=false
- `--voice-hints` `STRING` required=false
- `--notes` `STRING` required=false

### `character upload`

Upload a media resource for a global character.

```bash
scenespark character upload --character <CHARACTER> --file <FILE> [--resource-type <RESOURCE-TYPE>] [--label <LABEL>] [--tags <TAGS>]
```

Options:

- `--character` `INT` required=true
- `--file` `PATH` required=true
- `--resource-type` `STRING` required=false default=`image`
- `--label` `STRING` required=false default=``
- `--tags` `STRING` required=false default=``

### `config`

Show current provider/model setup without exposing API keys.

```bash
scenespark config
```

### `docs build-public`

Build public CLI JSON, Markdown, and agent skill artifacts.

```bash
scenespark docs build-public [--output <OUTPUT>] [--public-base-url <PUBLIC-BASE-URL>]
```

Options:

- `--output, -o` `PATH` required=false default=`public/cli`
- `--public-base-url` `STRING` required=false default=`https://digitalshare.github.io/scenespark/cli`

### `docs export`

Export the generated CLI contract as JSON, Markdown, or agent skill text.

```bash
scenespark docs export [--format <FORMAT>] [--output <OUTPUT>] [--agent <AGENT>] [--public-base-url <PUBLIC-BASE-URL>]
```

Options:

- `--format, -f` `STRING` required=false default=`json` One of: json, markdown, skill.
- `--output, -o` `PATH` required=false Write output to a file instead of stdout.
- `--agent` `STRING` required=false default=`codex` Agent profile name for --format skill.
- `--public-base-url` `STRING` required=false default=`https://digitalshare.github.io/scenespark/cli`

### `episode create`

Create a episode.

```bash
scenespark episode create --series <SERIES> --title <TITLE> [--description <DESCRIPTION>] [--position <POSITION>]
```

Options:

- `--series` `INT` required=true
- `--title` `STRING` required=true
- `--description` `STRING` required=false default=``
- `--position` `INT` required=false default=`0`

### `episode delete`

Soft-delete a episode.

```bash
scenespark episode delete <episode-id>
```

Arguments:

- `episode_id` `INT` required=true

### `episode list`

List episode records.

```bash
scenespark episode list [--include-deleted/--no-include-deleted]
```

Options:

- `--include-deleted, --no-include-deleted` `BOOL` required=false default=`False`

### `episode purge`

Permanently purge a episode.

```bash
scenespark episode purge <episode-id>
```

Arguments:

- `episode_id` `INT` required=true

### `episode restore`

Restore a soft-deleted episode.

```bash
scenespark episode restore <episode-id>
```

Arguments:

- `episode_id` `INT` required=true

### `episode show`

Show one episode.

```bash
scenespark episode show <episode-id>
```

Arguments:

- `episode_id` `INT` required=true

### `episode update`

Update a episode.

```bash
scenespark episode update <episode-id> [--title <TITLE>] [--description <DESCRIPTION>] [--position <POSITION>]
```

Arguments:

- `episode_id` `INT` required=true

Options:

- `--title` `STRING` required=false
- `--description` `STRING` required=false
- `--position` `INT` required=false

### `generate`

Create a draft project from a prompt or script path.

```bash
scenespark generate [--prompt <PROMPT>] [--script <SCRIPT>] [--format <FORMAT-TARGET>]
```

Options:

- `--prompt` `STRING` required=false default=``
- `--script` `PATH` required=false
- `--format` `STRING` required=false default=`short`

### `import-script`

Import a script as simple ordered scenes split by blank lines.

```bash
scenespark import-script --project <PROJECT> --script <SCRIPT>
```

Options:

- `--project` `INT` required=true
- `--script` `PATH` required=true

### `init`

Initialize the local scenespark workspace and SQLite database.

```bash
scenespark init
```

### `project create`

Create a project.

```bash
scenespark project create --title <TITLE> [--mode <MODE>] [--description <DESCRIPTION>] [--format <FORMAT-TARGET>] [--prompt <PROMPT>] [--script-path <SCRIPT-PATH>]
```

Options:

- `--title, -t` `STRING` required=true
- `--mode` `STRING` required=false default=`movie`
- `--description` `STRING` required=false default=``
- `--format` `STRING` required=false default=`short`
- `--prompt` `STRING` required=false default=``
- `--script-path` `STRING` required=false default=``

### `project delete`

Soft-delete a project.

```bash
scenespark project delete <project-id>
```

Arguments:

- `project_id` `INT` required=true

### `project list`

List project records.

```bash
scenespark project list [--include-deleted/--no-include-deleted]
```

Options:

- `--include-deleted, --no-include-deleted` `BOOL` required=false default=`False`

### `project purge`

Permanently purge a project.

```bash
scenespark project purge <project-id>
```

Arguments:

- `project_id` `INT` required=true

### `project restore`

Restore a soft-deleted project.

```bash
scenespark project restore <project-id>
```

Arguments:

- `project_id` `INT` required=true

### `project show`

Show one project.

```bash
scenespark project show <project-id>
```

Arguments:

- `project_id` `INT` required=true

### `project update`

Update a project.

```bash
scenespark project update <project-id> [--title <TITLE>] [--description <DESCRIPTION>] [--status <STATUS>]
```

Arguments:

- `project_id` `INT` required=true

Options:

- `--title` `STRING` required=false
- `--description` `STRING` required=false
- `--status` `STRING` required=false

### `provider list`

List built-in providers, supported capabilities, and registered models.

```bash
scenespark provider list
```

### `provider set`

Select the provider and model for one capability.

```bash
scenespark provider set --capability <CAPABILITY> --provider <PROVIDER> --model <MODEL>
```

Options:

- `--capability, -c` `STRING` required=true
- `--provider, -p` `STRING` required=true
- `--model, -m` `STRING` required=true

### `provider set-key`

Write a provider API key to .env without storing it in SQLite.

```bash
scenespark provider set-key --provider <PROVIDER> [--api-key <API-KEY>]
```

Options:

- `--provider, -p` `STRING` required=true
- `--api-key` `STRING` required=false Omit to enter the key securely.

### `provider show`

Show selected provider/model configuration and API-key status.

```bash
scenespark provider show
```

### `scene attach-background`

Attach a background scene to a scene.

```bash
scenespark scene attach-background --scene <SCENE> --background <BACKGROUND>
```

Options:

- `--scene` `INT` required=true
- `--background` `INT` required=true

### `scene attach-character`

Attach a character to a scene.

```bash
scenespark scene attach-character --scene <SCENE> --character <CHARACTER>
```

Options:

- `--scene` `INT` required=true
- `--character` `INT` required=true

### `scene create`

Create a scene.

```bash
scenespark scene create --project <PROJECT> --title <TITLE> [--episode <EPISODE>] [--prompt <PROMPT>] [--position <POSITION>]
```

Options:

- `--project` `INT` required=true
- `--title` `STRING` required=true
- `--episode` `INT` required=false
- `--prompt` `STRING` required=false default=``
- `--position` `INT` required=false default=`0`

### `scene delete`

Soft-delete a scene.

```bash
scenespark scene delete <scene-id>
```

Arguments:

- `scene_id` `INT` required=true

### `scene list`

List scene records.

```bash
scenespark scene list [--include-deleted/--no-include-deleted]
```

Options:

- `--include-deleted, --no-include-deleted` `BOOL` required=false default=`False`

### `scene purge`

Permanently purge a scene.

```bash
scenespark scene purge <scene-id>
```

Arguments:

- `scene_id` `INT` required=true

### `scene restore`

Restore a soft-deleted scene.

```bash
scenespark scene restore <scene-id>
```

Arguments:

- `scene_id` `INT` required=true

### `scene show`

Show one scene.

```bash
scenespark scene show <scene-id>
```

Arguments:

- `scene_id` `INT` required=true

### `scene update`

Update a scene.

```bash
scenespark scene update <scene-id> [--title <TITLE>] [--prompt <PROMPT>] [--narration <NARRATION>] [--dialogue <DIALOGUE>] [--subtitles <SUBTITLES>] [--visual-direction <VISUAL-DIRECTION>] [--position <POSITION>]
```

Arguments:

- `scene_id` `INT` required=true

Options:

- `--title` `STRING` required=false
- `--prompt` `STRING` required=false
- `--narration` `STRING` required=false
- `--dialogue` `STRING` required=false
- `--subtitles` `STRING` required=false
- `--visual-direction` `STRING` required=false
- `--position` `INT` required=false

### `search media`

Search indexed media metadata.

```bash
scenespark search media <query> [--limit <LIMIT>]
```

Arguments:

- `query` `STRING` required=true

Options:

- `--limit` `INT` required=false default=`20`

### `search script`

Search indexed script and scene text.

```bash
scenespark search script <query> [--limit <LIMIT>]
```

Arguments:

- `query` `STRING` required=true

Options:

- `--limit` `INT` required=false default=`20`

### `series create`

Create a series.

```bash
scenespark series create --project <PROJECT> --title <TITLE> [--description <DESCRIPTION>]
```

Options:

- `--project` `INT` required=true
- `--title` `STRING` required=true
- `--description` `STRING` required=false default=``

### `series delete`

Soft-delete a series.

```bash
scenespark series delete <series-id>
```

Arguments:

- `series_id` `INT` required=true

### `series list`

List series records.

```bash
scenespark series list [--include-deleted/--no-include-deleted]
```

Options:

- `--include-deleted, --no-include-deleted` `BOOL` required=false default=`False`

### `series purge`

Permanently purge a series.

```bash
scenespark series purge <series-id>
```

Arguments:

- `series_id` `INT` required=true

### `series restore`

Restore a soft-deleted series.

```bash
scenespark series restore <series-id>
```

Arguments:

- `series_id` `INT` required=true

### `series show`

Show one series.

```bash
scenespark series show <series-id>
```

Arguments:

- `series_id` `INT` required=true

### `series update`

Update a series.

```bash
scenespark series update <series-id> [--title <TITLE>] [--description <DESCRIPTION>]
```

Arguments:

- `series_id` `INT` required=true

Options:

- `--title` `STRING` required=false
- `--description` `STRING` required=false

### `skill create`

Create a reusable generation skill shown in the TUI.

```bash
scenespark skill create --name <NAME> [--category <CATEGORY>] [--description <DESCRIPTION>] [--command <COMMAND>] [--enabled/--no-enabled]
```

Options:

- `--name` `STRING` required=true
- `--category, -c` `STRING` required=false default=`general`
- `--description` `STRING` required=false default=``
- `--command` `STRING` required=false default=``
- `--enabled, --no-enabled` `BOOL` required=false default=`True`

### `skill delete`

Soft-delete a reusable generation skill.

```bash
scenespark skill delete <skill-id>
```

Arguments:

- `skill_id` `INT` required=true

### `skill disable`

Disable a skill in the TUI.

```bash
scenespark skill disable <skill-id>
```

Arguments:

- `skill_id` `INT` required=true

### `skill enable`

Enable a skill in the TUI.

```bash
scenespark skill enable <skill-id>
```

Arguments:

- `skill_id` `INT` required=true

### `skill list`

List reusable generation skills.

```bash
scenespark skill list [--include-deleted/--no-include-deleted]
```

Options:

- `--include-deleted, --no-include-deleted` `BOOL` required=false default=`False`

### `skill purge`

Permanently purge a reusable generation skill.

```bash
scenespark skill purge <skill-id>
```

Arguments:

- `skill_id` `INT` required=true

### `skill restore`

Restore a soft-deleted reusable generation skill.

```bash
scenespark skill restore <skill-id>
```

Arguments:

- `skill_id` `INT` required=true

### `skill show`

Show one reusable generation skill.

```bash
scenespark skill show <skill-id>
```

Arguments:

- `skill_id` `INT` required=true

### `skill update`

Update a reusable generation skill.

```bash
scenespark skill update <skill-id> [--name <NAME>] [--category <CATEGORY>] [--description <DESCRIPTION>] [--command <COMMAND>]
```

Arguments:

- `skill_id` `INT` required=true

Options:

- `--name` `STRING` required=false
- `--category` `STRING` required=false
- `--description` `STRING` required=false
- `--command` `STRING` required=false

### `tui`

Open the terminal studio dashboard and skill manager.

```bash
scenespark tui
```
