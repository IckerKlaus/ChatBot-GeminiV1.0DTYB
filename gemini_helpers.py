import os
import re
import time

from dotenv import find_dotenv, load_dotenv
from google import genai
from google.genai import errors as genai_errors
from google.genai import types

_ = load_dotenv(find_dotenv())

MODEL_FALLBACKS = [
    "gemini-2.0-flash-lite",
    "gemini-2.5-flash",
    "gemini-1.5-flash",
    "gemini-2.0-flash",
]
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", MODEL_FALLBACKS[0])
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

if not api_key:
    raise ValueError(
        "No API key found. Set GEMINI_API_KEY (or GOOGLE_API_KEY) in your .env file."
    )

client = genai.Client(api_key=api_key)


def _to_gemini_contents(messages):
    """Convert role/content messages to Gemini contents and system instruction."""
    system_parts = []
    contents = []

    for msg in messages:
        role = msg.get("role", "").strip().lower()
        content = msg.get("content", "")

        if role == "system":
            system_parts.append(content)
            continue

        if role == "assistant":
            gemini_role = "model"
        else:
            gemini_role = "user"

        contents.append(types.Content(role=gemini_role, parts=[types.Part(text=content)]))

    system_instruction = "\n\n".join(system_parts).strip() or None
    return contents, system_instruction


def get_completion(prompt, model=DEFAULT_MODEL):
    messages = [{"role": "user", "content": prompt}]
    return get_completion_from_messages(messages, model=model, temperature=0)


def _models_to_try(model):
    if model:
        return [model] + [m for m in MODEL_FALLBACKS if m != model]
    return list(MODEL_FALLBACKS)


def _format_api_error(exc):
    if isinstance(exc, genai_errors.ClientError) and getattr(exc, "code", None) == 429:
        return (
            "**Cuota de Gemini agotada (429).** Espera 1–2 minutos e intenta de nuevo. "
            "Revisa tu uso en https://ai.dev/rate-limit . "
            "También puedes poner en `.env` otro modelo, por ejemplo: "
            "`GEMINI_MODEL=gemini-2.0-flash-lite`"
        )
    return f"**Error al contactar Gemini:** {exc}"


def _generate_with_model(model, contents, system_instruction, temperature):
    return client.models.generate_content(
        model=model,
        contents=contents,
        config=types.GenerateContentConfig(
            temperature=temperature,
            system_instruction=system_instruction,
        ),
    )


def get_completion_from_messages(messages, model=None, temperature=0):
    contents, system_instruction = _to_gemini_contents(messages)
    models = _models_to_try(model or DEFAULT_MODEL)
    last_error = None

    for current_model in models:
        for attempt in range(2):
            try:
                response = _generate_with_model(
                    current_model, contents, system_instruction, temperature
                )
                return (response.text or "").strip()
            except genai_errors.ClientError as exc:
                last_error = exc
                if getattr(exc, "code", None) != 429:
                    raise
                retry_match = re.search(r"retry in ([\d.]+)s", str(exc).lower())
                if retry_match and attempt == 0:
                    time.sleep(min(float(retry_match.group(1)), 30))
                    continue
                break

    if last_error is not None:
        raise last_error
    raise RuntimeError("No Gemini model available.")
