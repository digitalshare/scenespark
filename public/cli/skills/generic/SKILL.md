# scenespark CLI Skill

Use this skill when an agent needs to automate SceneSpark through the public CLI.

## Contract Source

This file is generated from the CLI manifest. Treat the JSON manifest as canonical.
Canonical manifest: `https://digitalshare.github.io/scenespark/cli/latest.json`

## Invocation Rules

- Run commands with the `scenespark` executable, or `uv run scenespark` from a source checkout.
- Prefer JSON-producing list/show/create/update commands when another tool needs to inspect results.
- Never ask the CLI to print API keys. Use `scenespark provider set-key --provider <provider>` for interactive entry, or pass `--api-key` only when the caller explicitly supplies a secret.
- Respect `SCENESPARK_WORKSPACE` and `SCENESPARK_DB` when the caller needs an isolated workspace.
- Read command options and required fields from the manifest before constructing a command.

## Common Workflows

```bash
scenespark init
scenespark provider list
scenespark provider set --capability llm --provider openai --model gpt-4.1-mini
scenespark project create --title "Demo" --mode movie
scenespark scene create --project 1 --title "Opening" --prompt "A quiet station at dawn"
scenespark search script "station"
```

## Command Index

- `scenespark background create --name <NAME> [--description <DESCRIPTION>] [--visual-prompt <VISUAL-PROMPT>] [--mood-style-notes <MOOD-STYLE-NOTES>] [--notes <NOTES>]`: Create a global background scene.
- `scenespark background delete <background-id>`: Soft-delete a global background scene.
- `scenespark background list [--include-deleted/--no-include-deleted]`: List global background scene records.
- `scenespark background purge <background-id>`: Permanently purge a global background scene.
- `scenespark background restore <background-id>`: Restore a soft-deleted global background scene.
- `scenespark background show <background-id>`: Show one global background scene.
- `scenespark background update <background-id> [--name <NAME>] [--description <DESCRIPTION>] [--visual-prompt <VISUAL-PROMPT>] [--mood-style-notes <MOOD-STYLE-NOTES>] [--notes <NOTES>]`: Update a global background scene.
- `scenespark background upload --background <BACKGROUND> --file <FILE> [--resource-type <RESOURCE-TYPE>] [--label <LABEL>] [--tags <TAGS>]`: Upload a media resource for a global background scene.
- `scenespark character create --name <NAME> [--description <DESCRIPTION>] [--traits <TRAITS>] [--visual-prompt <VISUAL-PROMPT>] [--voice-hints <VOICE-HINTS>] [--notes <NOTES>]`: Create a global character.
- `scenespark character delete <character-id>`: Soft-delete a global character.
- `scenespark character list [--include-deleted/--no-include-deleted]`: List global character records.
- `scenespark character purge <character-id>`: Permanently purge a global character.
- `scenespark character restore <character-id>`: Restore a soft-deleted global character.
- `scenespark character show <character-id>`: Show one global character.
- `scenespark character update <character-id> [--name <NAME>] [--description <DESCRIPTION>] [--traits <TRAITS>] [--visual-prompt <VISUAL-PROMPT>] [--voice-hints <VOICE-HINTS>] [--notes <NOTES>]`: Update a global character.
- `scenespark character upload --character <CHARACTER> --file <FILE> [--resource-type <RESOURCE-TYPE>] [--label <LABEL>] [--tags <TAGS>]`: Upload a media resource for a global character.
- `scenespark config`: Show current provider/model setup without exposing API keys.
- `scenespark docs build-public [--output <OUTPUT>] [--public-base-url <PUBLIC-BASE-URL>]`: Build public CLI JSON, Markdown, and agent skill artifacts.
- `scenespark docs export [--format <FORMAT>] [--output <OUTPUT>] [--agent <AGENT>] [--public-base-url <PUBLIC-BASE-URL>]`: Export the generated CLI contract as JSON, Markdown, or agent skill text.
- `scenespark episode create --series <SERIES> --title <TITLE> [--description <DESCRIPTION>] [--position <POSITION>]`: Create a episode.
- `scenespark episode delete <episode-id>`: Soft-delete a episode.
- `scenespark episode list [--include-deleted/--no-include-deleted]`: List episode records.
- `scenespark episode purge <episode-id>`: Permanently purge a episode.
- `scenespark episode restore <episode-id>`: Restore a soft-deleted episode.
- `scenespark episode show <episode-id>`: Show one episode.
- `scenespark episode update <episode-id> [--title <TITLE>] [--description <DESCRIPTION>] [--position <POSITION>]`: Update a episode.
- `scenespark generate [--prompt <PROMPT>] [--script <SCRIPT>] [--format <FORMAT-TARGET>]`: Create a draft project from a prompt or script path.
- `scenespark import-script --project <PROJECT> --script <SCRIPT>`: Import a script as simple ordered scenes split by blank lines.
- `scenespark init`: Initialize the local scenespark workspace and SQLite database.
- `scenespark project create --title <TITLE> [--mode <MODE>] [--description <DESCRIPTION>] [--format <FORMAT-TARGET>] [--prompt <PROMPT>] [--script-path <SCRIPT-PATH>]`: Create a project.
- `scenespark project delete <project-id>`: Soft-delete a project.
- `scenespark project list [--include-deleted/--no-include-deleted]`: List project records.
- `scenespark project purge <project-id>`: Permanently purge a project.
- `scenespark project restore <project-id>`: Restore a soft-deleted project.
- `scenespark project show <project-id>`: Show one project.
- `scenespark project update <project-id> [--title <TITLE>] [--description <DESCRIPTION>] [--status <STATUS>]`: Update a project.
- `scenespark provider list`: List built-in providers, supported capabilities, and registered models.
- `scenespark provider set --capability <CAPABILITY> --provider <PROVIDER> --model <MODEL>`: Select the provider and model for one capability.
- `scenespark provider set-key --provider <PROVIDER> [--api-key <API-KEY>]`: Write a provider API key to .env without storing it in SQLite.
- `scenespark provider show`: Show selected provider/model configuration and API-key status.
- `scenespark scene attach-background --scene <SCENE> --background <BACKGROUND>`: Attach a background scene to a scene.
- `scenespark scene attach-character --scene <SCENE> --character <CHARACTER>`: Attach a character to a scene.
- `scenespark scene create --project <PROJECT> --title <TITLE> [--episode <EPISODE>] [--prompt <PROMPT>] [--position <POSITION>]`: Create a scene.
- `scenespark scene delete <scene-id>`: Soft-delete a scene.
- `scenespark scene list [--include-deleted/--no-include-deleted]`: List scene records.
- `scenespark scene purge <scene-id>`: Permanently purge a scene.
- `scenespark scene restore <scene-id>`: Restore a soft-deleted scene.
- `scenespark scene show <scene-id>`: Show one scene.
- `scenespark scene update <scene-id> [--title <TITLE>] [--prompt <PROMPT>] [--narration <NARRATION>] [--dialogue <DIALOGUE>] [--subtitles <SUBTITLES>] [--visual-direction <VISUAL-DIRECTION>] [--position <POSITION>]`: Update a scene.
- `scenespark search media <query> [--limit <LIMIT>]`: Search indexed media metadata.
- `scenespark search script <query> [--limit <LIMIT>]`: Search indexed script and scene text.
- `scenespark series create --project <PROJECT> --title <TITLE> [--description <DESCRIPTION>]`: Create a series.
- `scenespark series delete <series-id>`: Soft-delete a series.
- `scenespark series list [--include-deleted/--no-include-deleted]`: List series records.
- `scenespark series purge <series-id>`: Permanently purge a series.
- `scenespark series restore <series-id>`: Restore a soft-deleted series.
- `scenespark series show <series-id>`: Show one series.
- `scenespark series update <series-id> [--title <TITLE>] [--description <DESCRIPTION>]`: Update a series.
- `scenespark skill create --name <NAME> [--category <CATEGORY>] [--description <DESCRIPTION>] [--command <COMMAND>] [--enabled/--no-enabled]`: Create a reusable generation skill shown in the TUI.
- `scenespark skill delete <skill-id>`: Soft-delete a reusable generation skill.
- `scenespark skill disable <skill-id>`: Disable a skill in the TUI.
- `scenespark skill enable <skill-id>`: Enable a skill in the TUI.
- `scenespark skill list [--include-deleted/--no-include-deleted]`: List reusable generation skills.
- `scenespark skill purge <skill-id>`: Permanently purge a reusable generation skill.
- `scenespark skill restore <skill-id>`: Restore a soft-deleted reusable generation skill.
- `scenespark skill show <skill-id>`: Show one reusable generation skill.
- `scenespark skill update <skill-id> [--name <NAME>] [--category <CATEGORY>] [--description <DESCRIPTION>] [--command <COMMAND>]`: Update a reusable generation skill.
- `scenespark tui`: Open the terminal studio dashboard and skill manager.

## Agent Compatibility

Generated profile: `generic`.
