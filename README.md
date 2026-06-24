# ai-shell

An AI-powered Linux shell assistant. Type natural language, get a shell command instantly.
Powered by Groq API (free tier, LLaMA 3.3 70B) — sub-300ms responses.

## Install

```bash
git clone <repo>
cd ai-shell
bash install.sh
ai --setup   # enter your Groq API key once
```

Get a free API key at https://console.groq.com

## Usage

```bash
ai "find all files modified in the last 24 hours"
ai --explain "how do I check which port a process is using"
ai --run "show disk usage sorted by size"
cat error.log | ai "what does this error mean and how do I fix it"
ai --history
```

## Environment variables

See `env.example` for all supported variables. Copy to `.env` to use locally.

## Uninstall

```bash
bash uninstall.sh
```
