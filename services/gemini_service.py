import json
from google import genai
from google.genai import types
from config import GEMINI_API_KEY, GEMINI_MODEL
from agent.tools import tool_definitions

def _client():
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY belum diatur. Salin .env.example menjadi .env dan isi API key.")
    return genai.Client(api_key=GEMINI_API_KEY)

def generate_with_tools(contents, system_instruction):
    client = _client()
    declarations = [
        types.FunctionDeclaration(
            name=item["name"],
            description=item["description"],
            parameters=item["parameters"]
        ) for item in tool_definitions()
    ]
    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        tools=[types.Tool(function_declarations=declarations)],
        temperature=0.2
    )
    return client.models.generate_content(
        model=GEMINI_MODEL, contents=contents, config=config
    )

def function_calls(response):
    calls = []
    if not response.candidates:
        return calls
    for part in response.candidates[0].content.parts:
        if getattr(part, "function_call", None):
            fc = part.function_call
            calls.append((fc.name, dict(fc.args or {})))
    return calls

def response_content(response):
    if not response.candidates:
        return ""
    return response.candidates[0].content
