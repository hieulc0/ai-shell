import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_PROJECT_ROOT / ".env")

_DEFAULTS = {
    "model": "llama-3.3-70b-versatile",
    "max_tokens": 512,
    "temperature": 0.2,
    "timeout": 10,
    "default_explain": False,
    "shell": "",
}


def _config_path() -> Path:
    config_dir = os.environ.get("AI_SHELL_CONFIG_DIR", "~/.config/ai-shell")
    return Path(config_dir).expanduser() / "config.json"


def load_config() -> dict:
    cfg = dict(_DEFAULTS)

    saved = _load_saved_config()
    if saved:
        cfg.update(saved)

    cfg["api_key"] = (
        os.environ.get("GROQ_API_KEY")
        or (saved.get("api_key", "") if saved else "")
    )
    cfg["model"] = os.environ.get("AI_SHELL_MODEL") or cfg["model"]
    cfg["max_tokens"] = int(os.environ.get("AI_SHELL_MAX_TOKENS") or cfg["max_tokens"])
    cfg["temperature"] = float(os.environ.get("AI_SHELL_TEMPERATURE") or cfg["temperature"])
    cfg["timeout"] = int(os.environ.get("AI_SHELL_TIMEOUT") or cfg["timeout"])
    cfg["default_explain"] = (
        os.environ.get("AI_SHELL_EXPLAIN_DEFAULT", "").lower() == "true"
        or cfg["default_explain"]
    )
    cfg["shell"] = os.environ.get("AI_SHELL_SHELL") or cfg["shell"] or _detect_shell()

    return cfg


def _load_saved_config() -> dict:
    path = _config_path()
    if path.exists():
        try:
            with open(path) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            pass
    return {}


def _detect_shell() -> str:
    shell_bin = os.environ.get("SHELL", "")
    name = Path(shell_bin).name
    return name if name in ("bash", "zsh", "fish") else "bash"


def _detect_distro() -> str:
    try:
        with open("/etc/os-release") as f:
            for line in f:
                if line.startswith("ID="):
                    return line.split("=", 1)[1].strip().strip('"')
    except OSError:
        pass
    return "linux"


def get_distro() -> str:
    return _detect_distro()


def run_setup_wizard():
    from rich.console import Console
    console = Console()

    console.print("\n[bold cyan]Welcome to AI Shell Assistant![/bold cyan]")
    console.print("This wizard will save your Groq API key so you never need to enter it again.\n")

    path = _config_path()
    existing = _load_saved_config()

    api_key = ""
    while not api_key.startswith("gsk_"):
        api_key = input("Enter your Groq API key (get one free at console.groq.com): ").strip()
        if not api_key.startswith("gsk_"):
            console.print("[red]Key must start with gsk_ — try again.[/red]")

    existing["api_key"] = api_key
    existing.setdefault("model", _DEFAULTS["model"])
    existing.setdefault("default_explain", _DEFAULTS["default_explain"])
    existing.setdefault("shell", _detect_shell())

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w") as f:
        json.dump(existing, f, indent=2)
    console.print(f"[green]Saved to {path}[/green]")

    shell = _detect_shell()
    rc_file = Path.home() / (".bashrc" if shell != "zsh" else ".zshrc")
    answer = input(f"Append export to {rc_file}? [y/N] ").strip().lower()
    if answer == "y":
        with open(rc_file, "a") as f:
            f.write(f'\nexport GROQ_API_KEY="{api_key}"\n')
        console.print(f"[green]Added to {rc_file}[/green]")

    console.print("\n[bold green]Setup complete! Try: ai \"show disk usage\"[/bold green]\n")
    sys.exit(0)
