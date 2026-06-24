import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ai_shell.prompts import SYSTEM_PROMPT, build_user_prompt


def test_system_prompt_contains_rules():
    assert "Always lead with the exact shell command" in SYSTEM_PROMPT
    assert "WARNING" in SYSTEM_PROMPT
    assert "preamble" in SYSTEM_PROMPT


def test_build_user_prompt_basic():
    prompt = build_user_prompt("list files", shell="bash", distro="arch")
    assert "list files" in prompt
    assert "arch" in prompt
    assert "bash" in prompt


def test_build_user_prompt_with_stdin():
    prompt = build_user_prompt("explain this", stdin_context="error: file not found", shell="zsh")
    assert "error: file not found" in prompt
    assert "explain this" in prompt


def test_build_user_prompt_no_stdin():
    prompt = build_user_prompt("show processes", shell="bash")
    assert "stdin" not in prompt.lower() or "---" not in prompt


if __name__ == "__main__":
    test_system_prompt_contains_rules()
    test_build_user_prompt_basic()
    test_build_user_prompt_with_stdin()
    test_build_user_prompt_no_stdin()
    print("All prompt tests passed.")
