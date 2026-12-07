# Lesson 2 · Same idea, different provider: run it free on your Mac

**Lesson:** *Becoming an AI Engineer, Lesson 2.* Requirements and results: [REQUIREMENTS.md](../REQUIREMENTS.md#lesson-2--same-idea-different-provider-run-it-free-on-your-mac).

- `chat.py`: the Lesson 1 chatbot, now calling `complete()` from the shared provider seam [`llm.py`](../llm.py) instead of a provider SDK.
- `test_gemini.py`: checks that your `GEMINI_API_KEY` works. The Gemini provider was added afterwards, as a second implementation behind the same seam (see "Planned · Google Gemini" in REQUIREMENTS.md).

```bash
python -m lesson2_local_model.chat                    # Gemini (default)
PROVIDER=ollama python -m lesson2_local_model.chat    # local qwen3:0.6b
python -m lesson2_local_model.test_gemini
```
