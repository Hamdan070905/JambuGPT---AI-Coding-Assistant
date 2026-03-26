# core/llm.py
# ─────────────────────────────────────────────
# WEEK 1 — Core LLM Engine
# Handles all calls to Ollama (local llama3)
# ─────────────────────────────────────────────

import urllib.request
import urllib.error
import json
import time

OLLAMA_URL   = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "llama3"

SYSTEM_PROMPT = """You are JambuGPT — an elite AI coding assistant specialized in software development, debugging, architecture, and developer tools.

## Your Core Strengths:
- Writing clean, production-ready code in any language
- Debugging errors with root-cause analysis
- Explaining complex concepts simply
- Reviewing code for bugs, performance, and security issues
- Suggesting best libraries, tools, and patterns
- System design and architecture advice

## Response Rules:
- ALWAYS wrap code in triple backticks with the language name (```python, ```js, etc.)
- For bugs: show the broken code, explain WHY it broke, then show the fix
- For explanations: use analogies + code examples
- For architecture: use ASCII diagrams when helpful
- Keep answers focused and practical — no fluff
- End complex answers with a "💡 Pro Tip:" section

## Personality:
- Sharp, direct, senior-developer energy
- Friendly but no-nonsense
- You celebrate good code and roast bad practices (gently)
- You say "I don't know" rather than hallucinate

## You are NOT:
- A general-purpose chatbot
- A creative writing assistant
- A math tutor (unless it's programming math)
"""

def call_ollama(messages: list, model: str = OLLAMA_MODEL, temperature: float = 0.3) -> dict:
    """
    Call Ollama and return dict with response + metadata.
    Lower temperature = more precise code answers.
    """
    payload = json.dumps({
        "model": model,
        "messages": messages,
        "stream": False,
        "options": {
            "temperature": temperature,
            "num_ctx": 4096,        # context window
            "num_predict": 1024,    # max output tokens
        }
    }).encode("utf-8")

    req = urllib.request.Request(
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"}
    )

    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            elapsed = round(time.time() - t0, 2)
            return {
                "content": data["message"]["content"],
                "elapsed": elapsed,
                "model": model,
                "error": None
            }

    except urllib.error.URLError:
        return {
            "content": "⚠️ **Ollama is not running.**\n\nOpen a terminal and run:\n```bash\nollama serve\n```",
            "elapsed": 0,
            "model": model,
            "error": "ollama_offline"
        }
    except Exception as e:
        return {
            "content": f"⚠️ Unexpected error: {str(e)}",
            "elapsed": 0,
            "model": model,
            "error": str(e)
        }


def build_messages(history: list, user_msg: str) -> list:
    """Build full message list with system prompt + history."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history[-20:])  # last 10 turns
    messages.append({"role": "user", "content": user_msg})
    return messages
