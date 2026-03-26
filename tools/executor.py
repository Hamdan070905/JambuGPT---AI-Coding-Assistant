# tools/executor.py
# ─────────────────────────────────────────────
# WEEK 3 — Tool Engine
# Tools: safe code execution + web search
# Test: python tools/executor.py
# ─────────────────────────────────────────────

import sys
import os
import io
import re
import contextlib
import traceback
import json
import urllib.request
import urllib.parse

# ── SAFE CODE EXECUTOR ────────────────────────
BLOCKED = [
    "import os", "import sys", "import subprocess",
    "open(", "__import__", "eval(", "exec(",
    "shutil", "socket", "requests", "urllib",
    "rmdir", "remove", "unlink", "chmod"
]

def is_safe(code: str) -> tuple[bool, str]:
    """Basic safety check before executing code."""
    for block in BLOCKED:
        if block in code:
            return False, f"Blocked pattern detected: `{block}`"
    return True, ""


def execute_python(code: str, timeout: int = 10) -> dict:
    """
    Safely execute Python code and return stdout/stderr.
    Only allows pure computation — no file/network access.
    """
    safe, reason = is_safe(code)
    if not safe:
        return {
            "success": False,
            "output": f"⛔ Code blocked for safety: {reason}",
            "error": reason
        }

    stdout_capture = io.StringIO()
    stderr_capture = io.StringIO()

    try:
        # Restricted globals — no builtins that touch system
        safe_globals = {
            "__builtins__": {
                "print": print,
                "range": range,
                "len": len,
                "list": list,
                "dict": dict,
                "set": set,
                "tuple": tuple,
                "str": str,
                "int": int,
                "float": float,
                "bool": bool,
                "abs": abs,
                "max": max,
                "min": min,
                "sum": sum,
                "sorted": sorted,
                "enumerate": enumerate,
                "zip": zip,
                "map": map,
                "filter": filter,
                "isinstance": isinstance,
                "type": type,
                "repr": repr,
                "round": round,
                "pow": pow,
                "divmod": divmod,
                "hex": hex,
                "bin": bin,
                "oct": oct,
                "ord": ord,
                "chr": chr,
            }
        }

        with contextlib.redirect_stdout(stdout_capture), \
             contextlib.redirect_stderr(stderr_capture):
            exec(compile(code, "<jambugpt>", "exec"), safe_globals)

        output = stdout_capture.getvalue()
        error  = stderr_capture.getvalue()

        return {
            "success": True,
            "output": output or "(no output)",
            "error": error or None
        }

    except Exception as e:
        return {
            "success": False,
            "output": "",
            "error": traceback.format_exc(limit=3)
        }


# ── WEB SEARCH ────────────────────────────────
def web_search(query: str, max_results: int = 5) -> list[dict]:
    """
    Search DuckDuckGo (no API key needed) and return results.
    """
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=max_results))
        return [{"title": r["title"], "url": r["href"], "snippet": r["body"]} for r in results]
    except ImportError:
        # Fallback: DuckDuckGo instant answer API
        try:
            q = urllib.parse.quote(query)
            url = f"https://api.duckduckgo.com/?q={q}&format=json&no_html=1"
            req = urllib.request.Request(url, headers={"User-Agent": "JambuGPT/1.0"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read())
            results = []
            if data.get("AbstractText"):
                results.append({
                    "title": data.get("Heading", query),
                    "url": data.get("AbstractURL", ""),
                    "snippet": data["AbstractText"]
                })
            for r in data.get("RelatedTopics", [])[:max_results]:
                if isinstance(r, dict) and r.get("Text"):
                    results.append({
                        "title": r.get("Text", "")[:60],
                        "url": r.get("FirstURL", ""),
                        "snippet": r.get("Text", "")
                    })
            return results[:max_results]
        except Exception as e:
            return [{"title": "Search failed", "url": "", "snippet": str(e)}]
    except Exception as e:
        return [{"title": "Search failed", "url": "", "snippet": str(e)}]


def format_search_context(results: list[dict]) -> str:
    """Format search results as context for LLM."""
    if not results:
        return "No search results found."
    lines = []
    for i, r in enumerate(results, 1):
        lines.append(f"[{i}] {r['title']}\n{r['snippet']}\nURL: {r['url']}")
    return "\n\n".join(lines)


# ── TOOL DETECTOR ─────────────────────────────
def detect_tool_need(message: str) -> dict:
    """
    Detect if user message needs a tool.
    Returns: {"tool": "code"|"search"|None, "content": extracted}
    """
    msg_lower = message.lower()

    # Code execution triggers
    code_triggers = ["run this", "execute", "what does this output", "test this code", "run:"]
    for trigger in code_triggers:
        if trigger in msg_lower:
            # Extract code block if present
            match = re.search(r"```(?:python)?\n?(.*?)```", message, re.DOTALL)
            if match:
                return {"tool": "code", "content": match.group(1).strip()}

    # Search triggers
    search_triggers = ["latest", "current", "recent", "what is the newest", "search for", "find info on", "look up"]
    for trigger in search_triggers:
        if trigger in msg_lower:
            return {"tool": "search", "content": message}

    return {"tool": None, "content": None}


# ── SELF TEST ─────────────────────────────────
if __name__ == "__main__":
    print("🧪 Testing Tool Engine...\n")

    # Test 1: Code execution
    print("── Test 1: Code Execution ──")
    code = """
nums = [3, 1, 4, 1, 5, 9, 2, 6]
print(f"Sorted: {sorted(nums)}")
print(f"Sum: {sum(nums)}")
print(f"Max: {max(nums)}")
"""
    result = execute_python(code)
    print(f"Success: {result['success']}")
    print(f"Output:\n{result['output']}")

    # Test 2: Blocked code
    print("\n── Test 2: Safety Block ──")
    bad_code = "import os; os.system('dir')"
    result2 = execute_python(bad_code)
    print(f"Blocked correctly: {not result2['success']}")
    print(f"Reason: {result2['output']}")

    # Test 3: Web search
    print("\n── Test 3: Web Search ──")
    results = web_search("Python FastAPI best practices 2024", max_results=3)
    for r in results:
        print(f"  📎 {r['title'][:60]}")

    print("\n✅ Tool Engine working!")
