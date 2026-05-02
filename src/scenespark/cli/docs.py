from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import click
import typer
from typer.main import get_command

from scenespark import __version__


MANIFEST_SCHEMA_VERSION = "1.0"
DEFAULT_PUBLIC_BASE_URL = "https://digitalshare.github.io/scenespark/cli"


def build_cli_manifest(typer_app: typer.Typer) -> dict[str, Any]:
    """Build the public CLI contract from the Typer command tree."""
    root = get_command(typer_app)
    commands = [_command_manifest(command, click_command) for command, click_command in _iter_commands(root)]
    return {
        "schema_version": MANIFEST_SCHEMA_VERSION,
        "package": "scenespark",
        "version": __version__,
        "executable": "scenespark",
        "summary": root.help or "",
        "output_contract": {
            "structured": "Most data-returning commands print JSON to stdout.",
            "secrets": "API keys are read from or written to .env and are never emitted by status commands.",
        },
        "environment": [
            {
                "name": "SCENESPARK_WORKSPACE",
                "description": "Optional workspace directory. Defaults to .scenespark.",
            },
            {
                "name": "SCENESPARK_DB",
                "description": "Optional SQLite database path. Defaults to <workspace>/scenespark.sqlite.",
            },
        ],
        "commands": commands,
    }


def render_manifest_json(manifest: dict[str, Any]) -> str:
    return json.dumps(manifest, indent=2, sort_keys=True) + "\n"


def render_cli_markdown(manifest: dict[str, Any], manifest_url: str | None = None) -> str:
    lines = [
        "# scenespark CLI",
        "",
        manifest["summary"],
        "",
        "This page is generated from the Typer command tree. Do not edit it by hand.",
        "",
        "## Agent Contract",
        "",
        f"- Schema version: `{manifest['schema_version']}`",
        f"- Executable: `{manifest['executable']}`",
        "- Data-returning commands generally print JSON to stdout.",
        "- Provider API keys are stored in `.env`; status commands expose key presence only.",
    ]
    if manifest_url:
        lines.append(f"- Machine-readable manifest: `{manifest_url}`")
    lines.extend(
        [
            "",
            "## Environment",
            "",
        ]
    )
    for item in manifest["environment"]:
        lines.append(f"- `{item['name']}`: {item['description']}")

    lines.extend(["", "## Commands", ""])
    for command in manifest["commands"]:
        lines.extend(_command_markdown(command))

    return "\n".join(lines).rstrip() + "\n"


def render_skill_markdown(manifest: dict[str, Any], agent: str, manifest_url: str | None = None) -> str:
    title_agent = agent.strip() or "generic"
    lines = [
        "# scenespark CLI Skill",
        "",
        "Use this skill when an agent needs to automate SceneSpark through the public CLI.",
        "",
        "## Contract Source",
        "",
        "This file is generated from the CLI manifest. Treat the JSON manifest as canonical.",
    ]
    if manifest_url:
        lines.append(f"Canonical manifest: `{manifest_url}`")
    lines.extend(
        [
            "",
            "## Invocation Rules",
            "",
            "- Run commands with the `scenespark` executable, or `uv run scenespark` from a source checkout.",
            "- Prefer JSON-producing list/show/create/update commands when another tool needs to inspect results.",
            "- Never ask the CLI to print API keys. Use `scenespark provider set-key --provider <provider>` for interactive entry, or pass `--api-key` only when the caller explicitly supplies a secret.",
            "- Respect `SCENESPARK_WORKSPACE` and `SCENESPARK_DB` when the caller needs an isolated workspace.",
            "- Read command options and required fields from the manifest before constructing a command.",
            "",
            "## Common Workflows",
            "",
            "```bash",
            "scenespark init",
            "scenespark provider list",
            "scenespark provider set --capability llm --provider openai --model gpt-4.1-mini",
            "scenespark project create --title \"Demo\" --mode movie",
            "scenespark scene create --project 1 --title \"Opening\" --prompt \"A quiet station at dawn\"",
            "scenespark search script \"station\"",
            "```",
            "",
            "## Command Index",
            "",
        ]
    )
    for command in manifest["commands"]:
        summary = command["summary"] or "No description provided."
        lines.append(f"- `{command['usage']}`: {summary}")
    lines.extend(
        [
            "",
            "## Agent Compatibility",
            "",
            f"Generated profile: `{title_agent}`.",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def build_public_cli_docs(
    typer_app: typer.Typer,
    output_dir: Path,
    public_base_url: str = DEFAULT_PUBLIC_BASE_URL,
    agents: tuple[str, ...] = ("codex", "claude", "generic"),
) -> list[Path]:
    manifest = build_cli_manifest(typer_app)
    output_dir.mkdir(parents=True, exist_ok=True)
    base_url = public_base_url.rstrip("/")
    manifest_url = f"{base_url}/latest.json"

    written = [
        _write_text(output_dir / "latest.json", render_manifest_json(manifest)),
        _write_text(output_dir / "latest.md", render_cli_markdown(manifest, manifest_url)),
    ]
    for agent in agents:
        written.append(
            _write_text(
                output_dir / "skills" / agent / "SKILL.md",
                render_skill_markdown(manifest, agent, manifest_url),
            )
        )
    return written


def _iter_commands(group: click.Group, prefix: tuple[str, ...] = ()) -> list[tuple[tuple[str, ...], click.Command]]:
    commands: list[tuple[tuple[str, ...], click.Command]] = []
    for name in sorted(group.commands):
        command = group.commands[name]
        path = prefix + (name,)
        if isinstance(command, click.Group):
            commands.extend(_iter_commands(command, path))
        else:
            commands.append((path, command))
    return commands


def _command_manifest(command: tuple[str, ...], click_command: click.Command) -> dict[str, Any]:
    arguments = [_parameter_manifest(param) for param in click_command.params if isinstance(param, click.Argument)]
    options = [_parameter_manifest(param) for param in click_command.params if isinstance(param, click.Option)]
    summary = click_command.help or _fallback_summary(command)
    return {
        "name": command[-1],
        "path": list(command),
        "operation_id": "_".join(command).replace("-", "_"),
        "summary": summary,
        "usage": _usage(command, arguments, options),
        "arguments": arguments,
        "options": options,
        "returns": _returns_summary(click_command),
    }


def _parameter_manifest(param: click.Parameter) -> dict[str, Any]:
    item: dict[str, Any] = {
        "name": param.name,
        "kind": "argument" if isinstance(param, click.Argument) else "option",
        "required": bool(getattr(param, "required", False)),
        "type": _parameter_type(param),
        "nargs": param.nargs,
    }
    if isinstance(param, click.Option):
        item.update(
            {
                "opts": list(param.opts),
                "secondary_opts": list(param.secondary_opts),
                "default": _json_default(param.default),
                "help": param.help or "",
                "is_flag": param.is_flag,
                "is_bool_flag": param.is_bool_flag,
            }
        )
    return item


def _parameter_type(param: click.Parameter) -> str:
    param_type = getattr(param, "type", None)
    if param_type.__class__.__name__ == "TyperPath":
        return "PATH"
    return str(param_type)


def _usage(command: tuple[str, ...], arguments: list[dict[str, Any]], options: list[dict[str, Any]]) -> str:
    parts = ["scenespark", *command]
    for argument in arguments:
        parts.append(f"<{argument['name'].replace('_', '-')}>")
    for option in options:
        opt = _primary_opt(option)
        value_name = option["name"].replace("_", "-").upper()
        if option["required"]:
            parts.extend([opt, f"<{value_name}>"])
        elif option["is_bool_flag"] and option["secondary_opts"]:
            parts.append(f"[{opt}/{option['secondary_opts'][0]}]")
        elif option["is_flag"]:
            parts.append(f"[{opt}]")
        else:
            parts.append(f"[{opt} <{value_name}>]")
    return " ".join(parts)


def _primary_opt(option: dict[str, Any]) -> str:
    long_opts = [opt for opt in option["opts"] if opt.startswith("--")]
    return long_opts[0] if long_opts else option["opts"][0]


def _returns_summary(click_command: click.Command) -> dict[str, str]:
    callback_name = getattr(click_command.callback, "__name__", "")
    if callback_name.startswith(("delete", "restore", "purge")) or callback_name.endswith(("_delete", "_restore", "_purge")):
        return {"stdout": "Plain-text status message."}
    return {"stdout": "JSON or plain-text command output. See command help for details."}


def _fallback_summary(command: tuple[str, ...]) -> str:
    if len(command) == 1:
        return f"Run the {command[0]} operation."

    resource, action = command[-2], command[-1]
    resource_names = {
        "background": "global background scene",
        "character": "global character",
        "episode": "episode",
        "project": "project",
        "scene": "scene",
        "series": "series",
        "skill": "reusable generation skill",
    }
    resource_name = resource_names.get(resource, resource.replace("-", " "))
    actions = {
        "create": f"Create a {resource_name}.",
        "list": f"List {resource_name} records.",
        "show": f"Show one {resource_name}.",
        "update": f"Update a {resource_name}.",
        "delete": f"Soft-delete a {resource_name}.",
        "restore": f"Restore a soft-deleted {resource_name}.",
        "purge": f"Permanently purge a {resource_name}.",
        "upload": f"Upload a media resource for a {resource_name}.",
        "attach-character": "Attach a character to a scene.",
        "attach-background": "Attach a background scene to a scene.",
        "media": "Search indexed media metadata.",
        "script": "Search indexed script and scene text.",
    }
    return actions.get(action, f"Run the {resource} {action} operation.")


def _json_default(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)


def _command_markdown(command: dict[str, Any]) -> list[str]:
    lines = [
        f"### `{' '.join(command['path'])}`",
        "",
        command["summary"] or "No description provided.",
        "",
        "```bash",
        command["usage"],
        "```",
        "",
    ]
    if command["arguments"]:
        lines.extend(["Arguments:", ""])
        for argument in command["arguments"]:
            lines.append(f"- `{argument['name']}` `{argument['type']}` required={str(argument['required']).lower()}")
        lines.append("")
    if command["options"]:
        lines.extend(["Options:", ""])
        for option in command["options"]:
            default = "" if option["default"] is None else f" default=`{option['default']}`"
            help_text = f" {option['help']}" if option["help"] else ""
            opts = ", ".join(option["opts"] + option["secondary_opts"])
            lines.append(
                f"- `{opts}` `{option['type']}` required={str(option['required']).lower()}{default}{help_text}"
            )
        lines.append("")
    return lines


def _write_text(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path
