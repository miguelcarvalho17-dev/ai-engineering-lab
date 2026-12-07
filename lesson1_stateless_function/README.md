# Lesson 1 · The LLM is a stateless function

**Lesson:** *Becoming an AI Engineer, Lesson 1.* Requirements and results: [REQUIREMENTS.md](../REQUIREMENTS.md#lesson-1--the-llm-is-a-stateless-function).

`chat.py` is the original ~20-line chatbot, kept as it was: it talks to Ollama directly and keeps a `history` list as its only memory, resending all of it every turn.

```bash
python -m lesson1_stateless_function.chat
```

Needs Ollama running with `qwen3:0.6b` pulled. The provider-independent version of this same loop is in [lesson2_local_model](../lesson2_local_model).
