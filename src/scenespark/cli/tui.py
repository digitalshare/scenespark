from __future__ import annotations

import curses
import shlex
from dataclasses import dataclass
from typing import Callable

from scenespark.core.providers import provider_options
from scenespark.core.repository import Repository


LOGO = [
    "      ...: ..:  ...",
    "   ..::::::::::::::..",
    " .:::::::.::.:::::::. ",
    "   ''::'  ..  '::''",
    "       .::::.",
    "      .::  ::.",
    "       '::::'",
    "        .::.",
    "       .::::.",
    "      .::  ::.",
    "       '::::'",
]

HELP_COMMANDS = [
    ("browse", "Browse installed skills"),
    ("search <query>", "Filter skills by name, category, or description"),
    ("<cli command>", "Run any scenespark CLI command, e.g. /project list"),
    ("add <name> [category]", "Create a skill"),
    ("enable <id>", "Enable a skill"),
    ("disable <id>", "Disable a skill"),
    ("delete <id>", "Archive a skill"),
    ("restore <id>", "Restore an archived skill"),
    ("help", "Show this command list"),
    ("quit", "Exit the TUI"),
]

CLI_COMMANDS = {
    "init": (),
    "config": (),
    "tui": (),
    "provider": ("list", "show", "set", "set-key"),
    "project": ("create", "list", "show", "update", "delete", "restore", "purge"),
    "series": ("create", "list", "show", "update", "delete", "restore", "purge"),
    "episode": ("create", "list", "show", "update", "delete", "restore", "purge"),
    "scene": ("create", "list", "show", "update", "delete", "restore", "purge", "attach-character", "attach-background"),
    "character": ("create", "list", "show", "update", "delete", "restore", "purge", "upload"),
    "background": ("create", "list", "show", "update", "delete", "restore", "purge", "upload"),
    "skill": ("create", "list", "show", "update", "enable", "disable", "delete", "restore", "purge"),
    "docs": ("export", "build-public"),
    "generate": (),
    "import-script": (),
    "search": ("media", "script"),
}

TUI_COMMANDS = (
    "skills",
    "browse",
    "help",
    "home",
    "clear",
    "add",
    "enable",
    "disable",
    "delete",
    "restore",
    "quit",
    "exit",
)


@dataclass
class TuiState:
    view: str = "home"
    query: str = ""
    message: str = "Welcome to scenespark Agent! Type /skills or /help for commands."
    include_deleted: bool = False
    command_output: str = ""


def short(text: object, width: int) -> str:
    value = str(text or "")
    if width <= 1:
        return ""
    if len(value) <= width:
        return value
    return value[: max(0, width - 1)] + "..."


def skill_rows(repo: Repository, query: str = "", include_deleted: bool = False) -> list[dict]:
    rows = repo.list("skills", include_deleted)
    if not query:
        return rows
    needle = query.lower()
    return [
        row
        for row in rows
        if needle in row["name"].lower()
        or needle in row["category"].lower()
        or needle in row["description"].lower()
        or needle in row["command"].lower()
    ]


def command_suggestions(raw: str, limit: int = 6) -> list[str]:
    if not raw.startswith("/"):
        return []
    text = raw[1:]
    trailing_space = text.endswith(" ")
    parts = text.split()
    root_options = sorted(set(TUI_COMMANDS) | set(CLI_COMMANDS))

    if not parts:
        return [f"/{option}" for option in root_options[:limit]]

    if len(parts) == 1 and not trailing_space:
        prefix = parts[0]
        return [f"/{option}" for option in root_options if option.startswith(prefix)][:limit]

    root = parts[0]
    subcommands = CLI_COMMANDS.get(root, ())
    if not subcommands:
        return []

    if len(parts) == 1 and trailing_space:
        return [f"/{root} {subcommand}" for subcommand in subcommands[:limit]]

    if len(parts) == 2 and not trailing_space:
        prefix = parts[1]
        return [f"/{root} {subcommand}" for subcommand in subcommands if subcommand.startswith(prefix)][:limit]

    return []


def autocomplete_command(raw: str) -> str:
    suggestions = command_suggestions(raw, limit=1)
    if not suggestions:
        return raw
    suggestion = suggestions[0]
    return suggestion if suggestion.endswith(" ") else f"{suggestion} "


def wrap_output(output: str, width: int, max_lines: int) -> list[str]:
    if not output:
        return []
    lines = ["Command Output:"]
    for line in output.strip().splitlines():
        if not line:
            lines.append("")
            continue
        while line:
            lines.append(short(line, width))
            line = line[max(1, width - 1) :]
            if len(lines) >= max_lines:
                return lines
    return lines[:max_lines]


def render_home(repo: Repository, width: int = 100, height: int = 32, state: TuiState | None = None) -> list[str]:
    state = state or TuiState()
    skills = repo.list("skills", include_deleted=True)
    enabled_skills = [skill for skill in skills if skill["enabled"] and skill["deleted_at"] is None]
    providers = ", ".join(option["provider"] for option in provider_options())
    tools = [
        ("project", "create, list, show, update, delete, restore, purge"),
        ("scene", "create, list, attach-character, attach-background"),
        ("provider", providers or "configure generation providers"),
        ("search", "media, script"),
        ("skills", "browse, add, enable, disable, delete, restore"),
    ]

    left_width = min(34, max(24, width // 3))
    right_width = max(20, width - left_width - 3)
    lines: list[str] = []
    for index in range(max(len(LOGO), 17)):
        left = LOGO[index] if index < len(LOGO) else ""
        if index == 1:
            right = "Available Tools"
        elif 2 <= index < 2 + len(tools):
            name, desc = tools[index - 2]
            right = f"{name}: {desc}"
        elif index == 8:
            right = "Available Skills"
        elif 9 <= index < 9 + min(7, len(enabled_skills)):
            skill = enabled_skills[index - 9]
            right = f"{skill['category']}: {skill['name']} - {skill['description'] or skill['command']}"
        elif index == 16:
            right = f"{len(tools)} tools . {len(enabled_skills)} active skills . /skills for commands"
        else:
            right = ""
        lines.append(f"{left:<{left_width}} {short(right, right_width)}")

    lines.append("")
    lines.append(short(state.message, width))
    lines.append("* Tip: /project list runs CLI commands. Press Tab to autocomplete slash commands.")
    remaining = max(0, height - 3 - len(lines))
    lines.extend(wrap_output(state.command_output, width, remaining))
    return lines[: max(1, height - 3)]


def render_skills(repo: Repository, width: int = 100, height: int = 32, state: TuiState | None = None) -> list[str]:
    state = state or TuiState(view="skills")
    rows = skill_rows(repo, state.query, state.include_deleted)
    lines = ["Skills Hub Commands:", ""]
    command_width = 22
    for command, description in HELP_COMMANDS:
        lines.append(f"  {command:<{command_width}} {description}")

    lines.extend(["", "Installed Skills:"])
    if state.query:
        lines.append(f"  filter: {state.query}")
    if not rows:
        lines.append("  No skills found. Try /add storyboard story or /add voiceover audio.")
    else:
        header = f"  {'ID':<4} {'On':<3} {'Category':<16} {'Name':<24} Description"
        lines.append(short(header, width))
        for row in rows[: max(1, height - len(lines) - 4)]:
            on = "Y" if row["enabled"] and row["deleted_at"] is None else "-"
            deleted = " archived" if row["deleted_at"] else ""
            line = f"  {row['id']:<4} {on:<3} {row['category']:<16} {row['name']:<24} {row['description'] or row['command']}{deleted}"
            lines.append(short(line, width))
    remaining = max(0, height - 3 - len(lines))
    lines.extend(wrap_output(state.command_output, width, remaining))
    return lines[: max(1, height - 3)]


def render_lines(repo: Repository, state: TuiState, width: int, height: int) -> list[str]:
    if state.view == "skills":
        return render_skills(repo, width, height, state)
    return render_home(repo, width, height, state)


def seed_default_skills(repo: Repository) -> None:
    if repo.list("skills", include_deleted=True):
        return
    defaults = [
        ("storyboard", "creative", "Break a prompt or script into visual scenes.", "generate storyboard"),
        ("voiceover", "audio", "Prepare narration and voice hints for text to speech.", "generate voiceover"),
        ("image-prompt", "media", "Create consistent text-to-image prompts for scenes.", "generate image prompts"),
        ("video-shot", "media", "Draft text-to-video shot instructions.", "generate video shots"),
    ]
    for name, category, description, command in defaults:
        repo.create_skill(name, category, description, command)


def run_cli_command(repo: Repository, args: list[str]) -> tuple[int, str]:
    from typer.testing import CliRunner

    from scenespark.cli.app import app

    if args and args[0] == "tui":
        return 2, "The TUI is already running."

    runner = CliRunner()
    result = runner.invoke(
        app,
        args,
        env={
            "SCENESPARK_DB": str(repo.settings.database_path),
            "SCENESPARK_WORKSPACE": str(repo.settings.workspace_path),
        },
    )
    output = result.output.strip()
    if result.exception and not output:
        output = str(result.exception)
    return result.exit_code, output


def execute_command(repo: Repository, state: TuiState, raw: str) -> bool:
    command = raw.strip()
    if not command:
        return True
    if command.startswith("/"):
        command = command[1:]
    parts = shlex.split(command)
    if not parts:
        return True
    action = parts[0].lower()
    state.command_output = ""

    try:
        if action in {"q", "quit", "exit"}:
            return False
        if action in {"home", "clear"}:
            state.view = "home"
            state.query = ""
            state.message = "Home"
        elif action in {"help", "skills", "browse"}:
            state.view = "skills"
            state.query = ""
            state.message = "Skills Hub"
        elif action == "search" and (len(parts) == 1 or parts[1] not in {"media", "script"}):
            state.view = "skills"
            state.query = " ".join(parts[1:])
            state.message = f"Filtered skills: {state.query}" if state.query else "Skills Hub"
        elif action == "add":
            if len(parts) < 2:
                state.message = "Usage: /add <name> [category]"
            else:
                name = parts[1]
                category = parts[2] if len(parts) > 2 else "general"
                repo.create_skill(name=name, category=category, description=f"{category} skill", command=name)
                state.view = "skills"
                state.message = f"Added skill: {name}"
        elif action in {"enable", "disable"}:
            skill_id = int(parts[1])
            repo.set_skill_enabled(skill_id, action == "enable")
            state.view = "skills"
            state.message = f"{action.title()}d skill {skill_id}"
        elif action == "delete":
            skill_id = int(parts[1])
            repo.soft_delete("skills", skill_id)
            state.view = "skills"
            state.message = f"Archived skill {skill_id}"
        elif action == "restore":
            skill_id = int(parts[1])
            repo.restore("skills", skill_id)
            state.view = "skills"
            state.message = f"Restored skill {skill_id}"
        else:
            exit_code, output = run_cli_command(repo, parts)
            state.command_output = output or "(no output)"
            state.message = f"Command exited with code {exit_code}" if exit_code else f"Ran: /{command}"
    except (IndexError, ValueError):
        state.message = f"Invalid command: {raw}"
    except Exception as exc:
        state.message = f"Error: {exc}"
    return True


def draw_box(stdscr, y: int, x: int, height: int, width: int, title: str = "") -> None:
    if height < 3 or width < 4:
        return
    stdscr.addstr(y, x, "+" + "-" * (width - 2) + "+", curses.color_pair(2))
    for row in range(1, height - 1):
        stdscr.addstr(y + row, x, "|", curses.color_pair(2))
        stdscr.addstr(y + row, x + width - 1, "|", curses.color_pair(2))
    stdscr.addstr(y + height - 1, x, "+" + "-" * (width - 2) + "+", curses.color_pair(2))
    if title:
        stdscr.addstr(y, x + 2, f" {short(title, width - 6)} ", curses.color_pair(1) | curses.A_BOLD)


def run_curses(repo: Repository, stdscr) -> None:
    curses.curs_set(1)
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_YELLOW, -1)
    curses.init_pair(2, curses.COLOR_MAGENTA, -1)
    curses.init_pair(3, curses.COLOR_CYAN, -1)
    curses.init_pair(4, curses.COLOR_WHITE, -1)
    state = TuiState()
    command = ""

    while True:
        stdscr.erase()
        height, width = stdscr.getmaxyx()
        panel_height = max(8, height - 5)
        draw_box(stdscr, 0, 0, panel_height, width, "scenespark Agent v0.1.0")
        lines = render_lines(repo, state, max(10, width - 4), panel_height - 2)
        for index, line in enumerate(lines[: panel_height - 2], start=1):
            attr = curses.color_pair(1) if "Available" in line or line.startswith("Skills Hub") else curses.color_pair(4)
            if ":" in line and not line.startswith("*"):
                attr = curses.color_pair(3)
            stdscr.addstr(index, 2, short(line, width - 4), attr)

        prompt_y = min(height - 2, panel_height + 1)
        stdscr.hline(prompt_y - 1, 0, "-", max(0, width - 1), curses.color_pair(4))
        suggestions = command_suggestions(command)
        if suggestions and prompt_y >= 2:
            suggestion_text = "  ".join(suggestions)
            stdscr.addstr(prompt_y - 1, 2, short(suggestion_text, width - 4), curses.color_pair(3))
        prompt = f"> {command}"
        stdscr.addstr(prompt_y, 0, short(prompt, width - 1), curses.color_pair(4))
        stdscr.refresh()

        key = stdscr.getch()
        if key in (curses.KEY_ENTER, 10, 13):
            keep_running = execute_command(repo, state, command)
            command = ""
            if not keep_running:
                break
        elif key in (curses.KEY_BACKSPACE, 127, 8):
            command = command[:-1]
        elif key == 9:
            command = autocomplete_command(command)
        elif key == curses.KEY_RESIZE:
            continue
        elif 0 <= key <= 255 and chr(key).isprintable():
            command += chr(key)


def run_tui(repo_factory: Callable[[], Repository] = Repository) -> None:
    repo = repo_factory()
    seed_default_skills(repo)
    curses.wrapper(lambda stdscr: run_curses(repo, stdscr))
