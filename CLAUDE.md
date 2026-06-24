# AI Shell Assistant — Project Spec for Claude Code

## Project overview

Build a CLI tool called `ai` — an AI-powered shell assistant that runs on Linux 24/7.
The user types natural language, gets a shell command back instantly, and can optionally
run it with one keypress. Powered by Groq API (free tier, LLaMA 3.3 70B).

---

## Goals

- Feel as fast as typing a command (Groq inference is sub-300ms)
- Works standalone AND as a pipe target
- Safe: never executes anything without explicit user confirmation
- Zero config after initial setup (API key stored once)

---

## Tech stack

| Layer | Choice | Reason |
|---|---|---|
| Language | **Python 3.10+** | Official Groq SDK exists, rich library, fast to iterate |
| LLM API | Groq (`groq` SDK) | Free tier, ~200ms latency, LLaMA 3.3 70B |
| CLI parsing | `argparse` | stdlib, zero extra deps |
| Highlighting | `rich` | Syntax-highlighted command output in 2 lines |
| Config | `~/.config/ai-shell/config.json` | Stores API key + preferences |

> **Why Python over Rust:** Groq API calls take 150–400ms. Python startup adds ~100ms.
> That delta is invisible to the user. The official `groq` SDK and `rich` library save
> days of work. Build in Python, ship fast, use it daily.

---

## File structure

```
ai-shell/
├── CLAUDE.md             ← this file
├── .env.example          ← all supported env vars with defaults documented
├── .env                  ← created by user, gitignored, never committed
├── .gitignore            ← must include .env
├── README.md
├── install.sh            ← installs to /usr/local/bin/ai
├── uninstall.sh
├── requirements.txt
├── ai_shell/
│   ├── __init__.py
│   ├── main.py           ← entry point, CLI arg parsing
│   ├── groq_client.py    ← Groq API wrapper
│   ├── prompts.py        ← system prompt + prompt builder
│   ├── executor.py       ← safe command runner with confirm
│   └── config.py         ← load/save config, API key setup
└── tests/
    ├── test_prompts.py
    └── test_executor.py
```

---

## CLI interface

```bash
# Basic usage
ai "find all files modified in the last 24 hours"

# Verbose: show command + explanation
ai --explain "how do I check which port a process is using"

# Auto-run mode: asks for confirmation before executing
ai --run "show disk usage sorted by size"

# Pipe mode: pass context via stdin
cat error.log | ai "what does this error mean and how do I fix it"

# One-shot pipe (no interactive prompt)
journalctl -n 50 | ai --explain "any errors here?"

# Setup wizard (first run)
ai --setup
```

---

## System prompt (in `prompts.py`)

```
You are an expert Linux shell assistant. The user is on a Linux system.

Rules:
1. Always lead with the exact shell command(s) on the FIRST line, inside a code block.
2. After the command, give a SHORT plain-English explanation (2-3 sentences max).
3. If the task is dangerous (rm -rf, dd, mkfs, etc.), add a ⚠️ WARNING line before the command.
4. If multiple approaches exist, show the simplest first, mention alternatives briefly.
5. Never add unnecessary preamble. Don't say "Sure!" or "Great question!".
6. If given stdin context (pipe input), use it to give a specific answer, not a generic one.
7. Prefer commands available on most distros (avoid exotic tools unless asked).
8. Output must be plain text only — no markdown headers, no bullet walls.
```

---

## `groq_client.py` — key behaviour

- Model: `llama-3.3-70b-versatile`
- Temperature: `0.2` (low — we want deterministic shell commands)
- Max tokens: `512` (commands are short)
- Stream: `True` — stream tokens to terminal for perceived speed
- Timeout: `10s` — fail fast if network is down
- Error handling:
  - No API key → print setup instructions, exit 1
  - Rate limit → print "Groq rate limit hit, try again in a moment", exit 1
  - Network error → print "Cannot reach Groq API — check your connection", exit 1

---

## `executor.py` — safe run mode

When `--run` flag is used:
1. Display the suggested command with `rich` syntax highlighting
2. Prompt: `Run this? [y/N] `
3. Default is NO (user must explicitly type `y`)
4. If confirmed: run via `subprocess.run(cmd, shell=True)`
5. Print stdout/stderr live
6. Print exit code at the end
7. Never run if the command contains: `rm -rf /`, `mkfs`, `dd if=`, `:(){ :|:& };:` (fork bomb pattern)
   — instead print a safety block message

---

## `config.py` — setup wizard and env loading

Load config in this priority order (highest wins):
1. Environment variables already exported in shell (`$GROQ_API_KEY`)
2. `.env` file in project root — load with `python-dotenv`
3. `~/.config/ai-shell/config.json` saved by setup wizard
4. Hardcoded defaults (model, timeout, temperature)

Add `python-dotenv` to `requirements.txt`.

On first run (no config file found):
1. Print a welcome banner
2. Prompt: `Enter your Groq API key (get one free at console.groq.com): `
3. Validate key format (starts with `gsk_`)
4. Save to `~/.config/ai-shell/config.json`
5. Optionally append `export GROQ_API_KEY=...` to `~/.bashrc` or `~/.zshrc`

Config file schema:
```json
{
  "api_key": "gsk_...",
  "model": "llama-3.3-70b-versatile",
  "default_explain": false,
  "shell": "bash"
}
```

---

## `install.sh`

```bash
#!/usr/bin/env bash
# 1. pip install -r requirements.txt
# 2. Copy ai_shell/ to /usr/local/lib/ai-shell/
# 3. Create /usr/local/bin/ai as a wrapper:
#      #!/usr/bin/env bash
#      exec python3 /usr/local/lib/ai-shell/main.py "$@"
# 4. chmod +x /usr/local/bin/ai
# 5. Print: "Done! Run `ai --setup` to add your Groq API key."
```

---

## `requirements.txt`

```
groq>=0.9.0
rich>=13.0.0
```

---

## Expected output examples

**Normal mode:**
```
$ ai "show top 10 processes by memory"
ps aux --sort=-%mem | head -11

Shows all running processes sorted by memory usage (highest first),
limited to the top 10 results plus the header line.
```

**Explain mode:**
```
$ ai --explain "how do I check which process is using port 8080"
ss -tlnp | grep :8080
  # or
lsof -i :8080

ss (socket statistics) lists all TCP listening ports with process names.
lsof lists open files including network sockets. Either command shows
the PID and process name holding port 8080. Requires sudo if the process
belongs to another user.
```

**Pipe mode:**
```
$ cat /var/log/nginx/error.log | ai "why is nginx failing?"
[reads log, gives specific answer based on actual error lines]
```

---

## Nice-to-have (implement if time allows)

- `--history` flag: show last 20 queries stored in `~/.config/ai-shell/history.jsonl`
- Shell detection: auto-detect bash/zsh/fish and tailor command syntax
- `ai --update` to pull latest version from git
- Distro detection: read `/etc/os-release`, add to system prompt context
  so commands are apt/pacman/dnf aware

---

## Opening prompt — paste this to Claude Code to start

```
Read CLAUDE.md fully before doing anything.

Build the complete `ai-shell` project in Python exactly as specified:
- Scaffold the full file structure (ai_shell/, tests/, install.sh, uninstall.sh, README.md)
- Implement every module: main.py, groq_client.py, prompts.py, executor.py, config.py
- Use streaming output from Groq so responses feel instant
- The --run safety blocklist must be implemented and tested before you finish
- After building, run this smoke test and show me the output:
    echo "what shell am I using" | python3 ai_shell/main.py "explain this"
- If the smoke test passes, run install.sh and confirm `ai --help` works

Do not ask clarifying questions — everything you need is in CLAUDE.md.
Start with the file structure, then implement module by module.
```
