import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from ai_shell.executor import _extract_command, _is_blocked


def test_extract_command_from_code_block():
    response = "```bash\nls -la\n```\nLists all files."
    assert _extract_command(response) == "ls -la"


def test_extract_command_no_block():
    response = "ls -la\nLists all files in the directory."
    assert _extract_command(response) == "ls -la"


def test_extract_multiline_command():
    response = "```bash\nfind . -name '*.py' \\\n  -mtime -1\n```"
    cmd = _extract_command(response)
    assert "find" in cmd


def test_blocklist_rm_rf_root():
    assert _is_blocked("rm -rf /") is True
    assert _is_blocked("sudo rm -rf /home") is False


def test_blocklist_mkfs():
    assert _is_blocked("mkfs.ext4 /dev/sda1") is True
    assert _is_blocked("echo mkfs") is False


def test_blocklist_dd():
    assert _is_blocked("dd if=/dev/zero of=/dev/sda") is True
    assert _is_blocked("dd of=/dev/null") is False


def test_blocklist_fork_bomb():
    assert _is_blocked(":(){ :|:& };:") is True


def test_safe_commands_not_blocked():
    safe = [
        "ls -la",
        "ps aux --sort=-%mem | head -11",
        "find . -mtime -1",
        "df -h | sort -k5 -rh",
    ]
    for cmd in safe:
        assert _is_blocked(cmd) is False, f"Safe command incorrectly blocked: {cmd}"


if __name__ == "__main__":
    test_extract_command_from_code_block()
    test_extract_command_no_block()
    test_extract_multiline_command()
    test_blocklist_rm_rf_root()
    test_blocklist_mkfs()
    test_blocklist_dd()
    test_blocklist_fork_bomb()
    test_safe_commands_not_blocked()
    print("All executor tests passed.")
