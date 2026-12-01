import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT
from agent.tools import tool_definitions

def _ollama_tools():
    return [{"type": "function", "function": {
        "name": t["name"], "description": t["description"], "parameters": t["parameters"]
    }} for t in tool_definitions()]

def chat_with_tools(messages):
    payload = {"model": OLLAMA_MODEL, "messages": messages, "tools": _ollama_tools(),
               "stream": False, "options": {"temperature": 0.2}}
    req = Request(f"{OLLAMA_BASE_URL}/api/chat", data=json.dumps(payload).encode(),
                  headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urlopen(req, timeout=OLLAMA_TIMEOUT) as response:
            return json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ollama HTTP {exc.code}: {detail}") from exc
    except URLError as exc:
        raise RuntimeError("Tidak dapat menghubungi Ollama. Pastikan Ollama berjalan di localhost:11434.") from exc

def extract_tool_calls(response):
    calls = []
    for item in (response.get("message") or {}).get("tool_calls") or []:
        fn = item.get("function") or {}
        if fn.get("name"):
            calls.append((fn["name"], fn.get("arguments") or {}))
    return calls
