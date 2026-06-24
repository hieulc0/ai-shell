import re
import subprocess
import sys

from rich.console import Console
from rich.syntax import Syntax

console = Console()

_BLOCKLIST = [
    r"rm\s+-rf\s+/(?=[\s;|&]|$)",
    r"(?:^|[|;&])\s*(?:sudo\s+)?mkfs\b",
    r"\bdd\s+if=",
    r":\(\)\s*\{.*:\|:.*\}",
]
_BLOCK_PATTERNS = [re.compile(p, re.MULTILINE) for p in _BLOCKLIST]


def _extract_command(response: str) -> str:
    lines = response.strip().splitlines()
    in_block = False
    cmd_lines = []
    for line in lines:
        if line.strip().startswith("```"):
            if in_block:
                break
            in_block = True
            continue
        if in_block:
            cmd_lines.append(line)
    if cmd_lines:
        return "\n".join(cmd_lines).strip()
    first = lines[0].strip() if lines else ""
    return first.strip("`")


def _is_blocked(cmd: str) -> bool:
    for pattern in _BLOCK_PATTERNS:
        if pattern.search(cmd):
            return True
    return False


def run_with_confirmation(response: str):
    cmd = _extract_command(response)
    if not cmd:
        console.print("[yellow]Could not extract a command to run.[/yellow]")
        return

    console.print("\n[bold]Suggested command:[/bold]")
    syntax = Syntax(cmd, "bash", theme="monokai", word_wrap=True)
    console.print(syntax)

    if _is_blocked(cmd):
        console.print(
            "\n[bold red]⛔ Safety block:[/bold red] This command matches a dangerous pattern "
            "and will not be executed."
        )
        return

    try:
        answer = input("\nRun this? [y/N] ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        console.print("\n[yellow]Aborted.[/yellow]")
        return

    if answer != "y":
        console.print("[yellow]Not running.[/yellow]")
        return

    console.print(f"\n[dim]$ {cmd}[/dim]")
    result = subprocess.run(cmd, shell=True)
    console.print(f"\n[dim]Exit code: {result.returncode}[/dim]")
