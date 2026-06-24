SYSTEM_PROMPT = """\
You are an expert Linux shell assistant. The user is on a Linux system.

Rules:
1. Always lead with the exact shell command(s) on the FIRST line, inside a code block.
2. After the command, give a SHORT plain-English explanation (2-3 sentences max).
3. If the task is dangerous (rm -rf, dd, mkfs, etc.), add a ⚠️ WARNING line before the command.
4. If multiple approaches exist, show the simplest first, mention alternatives briefly.
5. Never add unnecessary preamble. Don't say "Sure!" or "Great question!".
6. If given stdin context (pipe input), use it to give a specific answer, not a generic one.
7. Prefer commands available on most distros (avoid exotic tools unless asked).
8. Output must be plain text only — no markdown headers, no bullet walls.\
"""


def build_user_prompt(query: str, stdin_context: str = "", shell: str = "bash", distro: str = "linux") -> str:
    parts = []

    if distro and distro != "linux":
        parts.append(f"System: {distro} Linux, shell: {shell}")
    else:
        parts.append(f"Shell: {shell}")

    if stdin_context:
        parts.append(f"--- stdin context ---\n{stdin_context.strip()}\n--- end stdin ---")

    parts.append(f"Request: {query}")
    return "\n\n".join(parts)
