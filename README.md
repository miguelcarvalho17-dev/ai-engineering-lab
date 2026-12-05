# ai-engineering-lab

Hands-on AI engineering experiments.

## MiniChat

A minimal terminal chatbot (`chat.py`) running a local model via [Ollama](https://ollama.com).

```bash
ollama pull qwen3:0.6b
python -m venv .venv && source .venv/bin/activate
pip install ollama
python chat.py
```

See [REQUIREMENTS.md](REQUIREMENTS.md) for what each lesson requires and what has been done so far.
