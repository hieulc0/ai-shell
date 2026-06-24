import sys

from rich.console import Console

console = Console()


def stream_response(query: str, stdin_context: str, cfg: dict) -> str:
    api_key = cfg.get("api_key", "")
    if not api_key:
        console.print(
            "[red]No Groq API key found.[/red]\n"
            "Run [bold]ai --setup[/bold] or set [bold]GROQ_API_KEY[/bold] in your environment."
        )
        sys.exit(1)

    from groq import Groq, RateLimitError, APIConnectionError, APIStatusError
    from ai_shell.prompts import SYSTEM_PROMPT, build_user_prompt

    user_msg = build_user_prompt(
        query,
        stdin_context=stdin_context,
        shell=cfg.get("shell", "bash"),
        distro=cfg.get("distro", "linux"),
    )

    client = Groq(api_key=api_key, timeout=cfg.get("timeout", 10))

    try:
        stream = client.chat.completions.create(
            model=cfg.get("model", "llama-3.3-70b-versatile"),
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg},
            ],
            temperature=cfg.get("temperature", 0.2),
            max_tokens=cfg.get("max_tokens", 512),
            stream=True,
        )

        full_text = []
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                print(delta, end="", flush=True)
                full_text.append(delta)
        print()
        return "".join(full_text)

    except RateLimitError:
        console.print("\n[red]Groq rate limit hit, try again in a moment[/red]")
        sys.exit(1)
    except APIConnectionError:
        console.print("\n[red]Cannot reach Groq API — check your connection[/red]")
        sys.exit(1)
    except APIStatusError as e:
        console.print(f"\n[red]Groq API error: {e.status_code} — {e.message}[/red]")
        sys.exit(1)
