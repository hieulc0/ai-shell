#!/usr/bin/env python3
import argparse
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def main():
    parser = argparse.ArgumentParser(
        prog="ai",
        description="AI-powered Linux shell assistant",
    )
    parser.add_argument("query", nargs="?", help="Natural language request")
    parser.add_argument("--explain", action="store_true", help="Show explanation (default in non-pipe mode)")
    parser.add_argument("--run", action="store_true", help="Prompt to execute the suggested command")
    parser.add_argument("--setup", action="store_true", help="Run the API key setup wizard")
    parser.add_argument("--history", action="store_true", help="Show last 20 queries")

    args = parser.parse_args()

    from ai_shell.config import load_config, run_setup_wizard, get_distro

    if args.setup:
        run_setup_wizard()

    if args.history:
        _show_history()
        return

    if not args.query:
        parser.print_help()
        sys.exit(0)

    cfg = load_config()
    cfg["distro"] = get_distro()

    stdin_context = ""
    if not sys.stdin.isatty():
        stdin_context = sys.stdin.read()

    from ai_shell.groq_client import stream_response
    response = stream_response(args.query, stdin_context, cfg)

    if args.run:
        from ai_shell.executor import run_with_confirmation
        run_with_confirmation(response)

    _save_history(args.query, response)


def _show_history():
    import json
    from pathlib import Path
    import os

    config_dir = os.environ.get("AI_SHELL_CONFIG_DIR", "~/.config/ai-shell")
    history_path = Path(config_dir).expanduser() / "history.jsonl"

    if not history_path.exists():
        print("No history yet.")
        return

    lines = history_path.read_text().splitlines()
    for line in lines[-20:]:
        try:
            entry = json.loads(line)
            print(f"[{entry.get('ts', '?')}] {entry.get('query', '')}")
        except json.JSONDecodeError:
            pass


def _save_history(query: str, response: str):
    import json
    import os
    from datetime import datetime, timezone
    from pathlib import Path

    config_dir = os.environ.get("AI_SHELL_CONFIG_DIR", "~/.config/ai-shell")
    history_path = Path(config_dir).expanduser() / "history.jsonl"
    history_path.parent.mkdir(parents=True, exist_ok=True)

    entry = {
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "query": query,
        "response": response,
    }
    with open(history_path, "a") as f:
        f.write(json.dumps(entry) + "\n")


if __name__ == "__main__":
    main()
