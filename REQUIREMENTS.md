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
