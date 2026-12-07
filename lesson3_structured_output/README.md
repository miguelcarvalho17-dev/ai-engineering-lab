# Lesson 3 · Make the model return data, not prose

**Lesson:** *Becoming an AI Engineer, Lesson 3.* Requirements and results: [REQUIREMENTS.md](../REQUIREMENTS.md#lesson-3--make-the-model-return-data-not-prose).

- `extract.py`: `JobPosting` schema and `extract()`, built on `complete_structured()` in [`llm.py`](../llm.py) (JSON schema + Pydantic validation + up to 2 retries).
- `eval_extract.py`: the reliability count, level 1 ("ask nicely") vs level 2+3, plus the salary truth test.
- `eval_postings.py`: checks the extractor against hand-written ground truth on the fake postings in `postings/`.
- `postings/fake-*.txt`: invented postings with known answers. Put real postings you want to try in `postings/real-*.txt`; they are git-ignored.

```bash
python -m lesson3_structured_output.extract                       # built-in sample
python -m lesson3_structured_output.extract postings/real-x.txt   # your own posting
python -m lesson3_structured_output.eval_extract 10
python -m lesson3_structured_output.eval_postings
```

Add `PROVIDER=ollama` in front of any command to use the local model.

| Result (10 runs, sample posting) | `qwen3:0.6b` | `gemini-3.5-flash-lite` |
|---|---|---|
| Level 1: "Return ONLY JSON…" | 0/10 | 1–3/10 |
| Level 2+3: schema + validation | 10/10 | 10/10 |

| Fake postings, 15 scalar fields | `qwen3:0.6b` | `gemini-3.5-flash-lite` |
|---|---|---|
| Correct | 9/15 | 15/15 |
