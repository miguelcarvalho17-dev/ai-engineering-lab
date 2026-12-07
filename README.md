# ai-engineering-lab

Hands-on AI engineering experiments, one folder per lesson of *Becoming an AI Engineer*. What each lesson requires and what has been measured is in [REQUIREMENTS.md](REQUIREMENTS.md).

| Folder | Lesson | What's in it |
|---|---|---|
| [lesson1_stateless_function](lesson1_stateless_function) | 1 · The LLM is a stateless function | the original terminal chatbot |
| [lesson2_local_model](lesson2_local_model) | 2 · Run it free on your Mac | chatbot on the provider seam, Gemini connection test |
| [lesson3_structured_output](lesson3_structured_output) | 3 · Make the model return data, not prose | job-posting extractor and its evals |
| [`llm.py`](llm.py) | shared | the provider seam: `complete()` and `complete_structured()` for Gemini or Ollama |

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install ollama google-genai pydantic
```

Run everything from the repo root with `python -m <folder>.<script>`.

**Provider.** Gemini (free tier) is the default. Put `GEMINI_API_KEY=...` in `.env` (git-ignored). For the local model instead, run `ollama pull qwen3:0.6b` and set `PROVIDER=ollama`, in `.env` or per command.
