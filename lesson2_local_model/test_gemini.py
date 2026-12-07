"""Connection test: python -m lesson2_local_model.test_gemini   (reads GEMINI_API_KEY from .env)"""
import os

os.environ["PROVIDER"] = "gemini"
import llm  # noqa: E402  (loads .env)
from google import genai  # noqa: E402

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
models = [m.name for m in client.models.list() if "generateContent" in (m.supported_actions or [])]
print("models available:", len(models))
print("flash-ish:", [m for m in models if "flash" in m][:8])
