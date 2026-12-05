# MiniChat — Requirements

Requirements for MiniChat, collected lesson by lesson, with what has been done so far.

Status: ✅ done · 🟡 partly done · ⬜ not done yet

## Lesson 1 · The LLM is a stateless function

**Goal:** a ~20-line terminal chatbot that remembers the conversation, plus a clear picture of *why* it remembers.

**Key idea:** the model remembers nothing between calls. "Memory" is the app keeping a history list and resending all of it every turn. That means:

- cost grows every turn (each turn pays again for all earlier turns as input tokens),
- the history has a ceiling (it must fit in the model's context window),
- the app controls what the model "knows" (it can drop, summarise or inject history; RAG and agents build on this).

### Functional requirements

| # | Requirement | Status | Notes |
|---|-------------|--------|-------|
| R1 | Terminal chat loop: read user input, print the model's reply, repeat | ✅ | `while True` loop with `you>` / `bot>` prompts in `chat.py` |
| R2 | Keep a `history` list as the only memory, and resend the whole history on every call | ✅ | `messages=history` on every `ollama.chat` call |
| R3 | Append both the user turn and the assistant turn to `history` | ✅ | |
| R4 | Standing instructions in a system prompt ("concise assistant, 1–3 sentences") | ✅ | Sent as the first `system` message in `history` (Ollama style) instead of a separate `system` parameter (Anthropic style) |
| R5 | Print token usage and stop reason after each reply | ✅ | Prints `prompt_eval_count` in / `eval_count` out · `done_reason` |
| R6 | Cap reply length with an output-token limit | ⬜ | Lesson uses `max_tokens`; with Ollama this would be `options={"num_predict": N}`. Not set yet |
| R7 | Append the full assistant message (all content blocks), not just the text | 🟡 | Only the text is stored. Fine for now because thinking is off (`think=False`) and there are no tools; revisit in the agents lesson |

### Hands-on experiments

| # | Experiment | Status |
|---|------------|--------|
| E1 | **Watch the bill grow:** chat 4–5 turns and see input tokens climb | ⬜ not recorded |
| E2 | **Break it on purpose:** tell it your name, change `messages=history` to `messages=history[-1:]`, ask "What's my name?" | ⬜ not recorded |
| E3 | **Force a truncation:** set a tiny output cap (~20 tokens), ask for a long answer, check the stop reason | ⬜ needs R6 first |

### Deviation from the lesson

The lesson builds the bot on the Anthropic Messages API (`anthropic` SDK, `ANTHROPIC_API_KEY`). MiniChat runs a local model instead (`qwen3:0.6b` through Ollama), which is the setup from Lesson 2 ("run it free on your Mac"). The concepts are the same; the field names differ:

| Anthropic Messages API | Ollama `chat` |
|------------------------|---------------|
| `system=` parameter | `{"role": "system", ...}` as the first message |
| `max_tokens` | `options={"num_predict": N}` |
| `response.content` (list of blocks) | `response.message.content` (string) |
| `usage.input_tokens` / `usage.output_tokens` | `prompt_eval_count` / `eval_count` |
| `stop_reason` (`end_turn`, `max_tokens`) | `done_reason` (`stop`, `length`) |

## Lesson 2 · Same idea, different provider: run it free on your Mac

**Goal:** the Lesson 1 chatbot running entirely on the Mac (no API key, no bill), plus a `complete()` function reused in every later lesson.

**Key idea:** the concepts are provider-independent; only the field names change. Keep all provider-specific code behind **one function** so the rest of the app never knows which model it talks to. Switching models (cost, quality, new release, outage) then becomes a one-function change.

### Functional requirements

| # | Requirement | Status | Notes |
|---|-------------|--------|-------|
| L2-R1 | Install Ollama and run the local server | ✅ | Homebrew install at `/opt/homebrew/bin/ollama` |
| L2-R2 | Pull a small local model and try it in the terminal (`ollama run`) | ✅ | Uses `qwen3:0.6b` (522 MB) instead of the lesson's `llama3.2:3b` (2.0 GB) — see deviation below |
| L2-R3 | Install the Python client (`pip install ollama`) | ✅ | `ollama` 0.6.5 in `.venv` |
| L2-R4 | Port the Lesson 1 chatbot to Ollama, written from memory | ✅ | Done early in `chat.py` during Lesson 1 |
| L2-R5 | Cap reply length with `options={"num_predict": N}` | ✅ | Set inside `complete()` from its `max_tokens` argument (default 1000) |
| L2-R6 | Refactor behind `complete(system, history, max_tokens=1000) -> str`; the chat loop only appends to `history` and calls `complete()` | ✅ | All Ollama-specific code (model, system message, `think=False`, `num_predict`, usage print) lives in `complete()`; `history` holds only user/assistant turns |

### Hands-on experiments

| # | Experiment | Status |
|---|------------|--------|
| L2-E1 | Chat 5 turns and watch `prompt_eval_count` grow | ✅ 42 → 66 → 120 → 143 → 180 input tokens; turn 5 still knew the name |
| L2-E2 | Tell it your name, then send only `[history[0], history[-1]]` and ask for your name | ✅ Sent system + last message (40 in): replied "My name is [insert name]" — forgot it |
| L2-E3 | Set `num_predict` to 20, ask for a long answer, check `done_reason` (expect `length`) | ✅ Stopped at exactly 20 out · `length` |

### Deviation from the lesson

The lesson uses `llama3.2:3b`. MiniChat uses `qwen3:0.6b`: smaller and faster on an 8 GB M1, but less capable, and it needs `think=False` to skip its reasoning step. The `complete()` seam (L2-R6) is what makes swapping to `llama3.2:3b` — or later Claude or Gemini — a one-line change.
