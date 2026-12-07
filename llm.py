"""The provider seam: all provider-specific code lives here and nowhere else.

Pick the provider with PROVIDER=gemini (default) or PROVIDER=ollama, in the
environment or in .env. Callers only use complete() and complete_structured().
"""
import logging
import os
import time
from pathlib import Path

from pydantic import BaseModel, ValidationError

log = logging.getLogger(__name__)


def _load_dotenv(path: str = ".env") -> None:
    p = Path(__file__).parent / path
    if p.exists():
        for line in p.read_text().splitlines():
            k, _, v = line.partition("=")
            if k.strip() and not k.startswith("#"):
                os.environ.setdefault(k.strip(), v.strip().strip("\"'"))


_load_dotenv()
PROVIDER = os.environ.get("PROVIDER", "gemini")
MODELS = {"ollama": "qwen3:0.6b", "gemini": "gemini-3.5-flash-lite"}
MODEL = os.environ.get("MODEL", MODELS[PROVIDER])

if PROVIDER == "ollama":
    from ollama import chat as _ollama_chat
elif PROVIDER == "gemini":
    from google import genai
    from google.genai import types
    _gemini = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
else:
    raise ValueError(f"unknown PROVIDER {PROVIDER!r} (use 'ollama' or 'gemini')")


_last_call = 0.0


def _throttle(min_interval: float = 4.5) -> None:
    """Free tier allows 15 requests/minute per model: space calls out."""
    global _last_call
    time.sleep(max(0.0, _last_call + min_interval - time.monotonic()))
    _last_call = time.monotonic()


def _raw(system: str, history: list[dict], max_tokens: int | None = None,
         schema: type[BaseModel] | None = None, temperature: float | None = None) -> str:
    """One provider call. history = [{'role': 'user'|'assistant', 'content': str}]."""
    if PROVIDER == "ollama":
        options = {}
        if max_tokens is not None:
            options["num_predict"] = max_tokens
        if temperature is not None:
            options["temperature"] = temperature
        r = _ollama_chat(
            model=MODEL, think=False, options=options,
            messages=[{"role": "system", "content": system}] + history,
            format=schema.model_json_schema() if schema else None)
        print(f"   [{r.prompt_eval_count} in / {r.eval_count} out · {r.done_reason}]")
        return r.message.content

    contents = [types.Content(role="model" if m["role"] == "assistant" else "user",
                              parts=[types.Part(text=m["content"])]) for m in history]
    config = types.GenerateContentConfig(
        system_instruction=system, max_output_tokens=max_tokens, temperature=temperature,
        response_mime_type="application/json" if schema else None,
        response_schema=schema)
    _throttle()
    r = _gemini.models.generate_content(model=MODEL, contents=contents, config=config)
    u, reason = r.usage_metadata, r.candidates[0].finish_reason
    print(f"   [{u.prompt_token_count} in / {u.candidates_token_count} out · {reason.name}]")
    if not r.text:
        raise RuntimeError(f"empty reply, finish_reason={reason.name}")
    return r.text


def complete(system: str, history: list[dict], max_tokens: int = 1000) -> str:
    """Send the conversation to the model. Return the reply text."""
    return _raw(system, history, max_tokens=max_tokens)


def complete_structured[T: BaseModel](system: str, user: str, schema: type[T],
                                      retries: int = 2) -> T:
    """One stateless call whose reply is constrained to `schema` and validated.

    If validation fails, call again (at most `retries` more times), logging
    each failure. Raises the last ValidationError if every attempt fails.
    """
    for attempt in range(1 + retries):
        text = _raw(system, [{"role": "user", "content": user}],
                    schema=schema, temperature=0)         # level 2: constrain
        try:
            return schema.model_validate_json(text)       # level 3: validate
        except ValidationError as err:
            log.warning("attempt %d/%d failed validation: %s",
                        attempt + 1, 1 + retries, err)
            last = err
    raise last
