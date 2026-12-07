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
| R1 | Terminal chat loop: read user input, print the model's reply, repeat | ✅ | `while True` loop with `you>` / `bot>` prompts in `lesson1_stateless_function/chat.py` |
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
| L2-R4 | Port the Lesson 1 chatbot to Ollama, written from memory | ✅ | Done early in `lesson1_stateless_function/chat.py` during Lesson 1 |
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

## Lesson 3 · Make the model return data, not prose

**Goal:** a job-posting extractor that turns any posting into typed data (title, company, seniority, remote, skills, salary), with numbers measuring how reliable it is.

**Key idea:** three levels of reliability — (1) *ask nicely* in the prompt: guarantees nothing; (2) *constrain* with a JSON schema (`format=` in Ollama): the output always parses and has the right shape; (3) *validate* into a Pydantic model: code only ever sees typed objects. **A schema guarantees the shape, not the truth** — so optional fields are `X | None`, giving the model an honest way to say "not stated" instead of inventing a value.

### Functional requirements

| # | Requirement | Status | Notes |
|---|-------------|--------|-------|
| L3-R1 | `JobPosting` Pydantic model; `remote` and `salary` nullable, `seniority` a `Literal` with `"unknown"` | ✅ | `lesson3_structured_output/extract.py` |
| L3-R2 | `extract(posting) -> JobPosting`: one stateless call (system prompt + one posting, no history), schema via `format=`, `temperature=0`, validated with `model_validate_json` | ✅ | `extract.py` → `complete_structured()` |
| L3-R3 | Add `complete_structured(system, user, schema)` to the provider seam next to `complete()` | ✅ | Seam moved from the old `chat.py` into the shared `llm.py` so `lesson2_local_model/chat.py` and `lesson3_structured_output/extract.py` share it |
| L3-R4 | Retry on validation failure (at most twice) and log each failure | ✅ | `retries=2`, `logging.warning` per failed attempt. Note: at `temperature=0` a retry often repeats the same output |
| L3-R5 | Commit, and note level 1 vs level 2 numbers in the README | 🟡 | Numbers in README; not committed yet |

### Hands-on experiments (`python -m lesson3_structured_output.eval_extract`, `qwen3:0.6b`)

| # | Experiment | Status |
|---|------------|--------|
| L3-E1 | **Level 1 baseline:** "Return ONLY JSON…" 10 times, count outputs that parse with exactly the right keys | ✅ **0/10.** Every reply was wrapped in a ```` ```json ```` fence, so `json.loads` failed. Inside the fence the types were also wrong: `remote: "fully remote"`, `skills` as one string, `seniority: "5+ years"` |
| L3-E2 | **Level 2+3:** `complete_structured(..., retries=0)` 10 times, count calls that validate | ✅ **10/10** |
| L3-E3 | **Truth test:** remove the salary line. Nullable field, then required `salary: str` | ✅ `str \| None` → `None` (honest). `str` → `"unknown"` (didn't invent a figure this time, but was forced to put *some* string there — code can no longer tell "not stated" apart from a real value) |
| L3-E5 | **Same eval on Gemini** (`PROVIDER=gemini python -m lesson3_structured_output.eval_extract`, `gemini-3.5-flash-lite`) | ✅ Level 1: **3/10 and 1/10** in two runs (default temperature, so it varies). Level 2+3: **10/10**. Truth test identical to qwen (`None` / `"unknown"`). Sample extraction was correct on all fields: `seniority: "senior"`, `title` without the company, skills as names |
| L3-E4 | **Real data:** 3–5 real postings, check every field by hand | 🟡 1 of 3–5 done: `postings/real-deus-dynamics.txt` (git-ignored, local only) (DEUS, Dynamics 365 / Power Platform, Porto, hybrid). **Gemini:** title, company, salary (`null`, correct) and skills good; missed OAuth2/Entra ID, Service Bus, MCP; `seniority: "senior"` for "Medior/Senior" (schema can't express a range); `remote: false` for "Hybrid" (loses the hybrid detail). **qwen3:0.6b:** title was the page header, not the role; skills were whole sentences, cut off after 8; `seniority: "unknown"`; **`salary` was an invented sentence** even though the field was nullable. Next: add 2–4 more postings |
| L3-E6 | **Schema change from E4 and rerun:** `remote: bool \| None` → `work_mode: "remote"\|"hybrid"\|"onsite"\|None`; `seniority` → a list (`['mid','senior']` for "Medior/Senior", `[]` if not stated); `Field(description=...)` on `title`, `seniority`, `skills` | ✅ **Gemini:** all fields now right: `work_mode: "hybrid"`, `seniority: ["mid","senior"]`, 24 short skills incl. OAuth2, Entra ID, Service Bus, MCP, PCF; only certifications (AB-620…) and CI/CD missed; `salary: null`. **qwen3:0.6b:** `work_mode: "hybrid"` fixed, but it ignored the field descriptions (title still the page header, skills still sentences), `seniority: ["senior","senior"]`, `salary` invented again. Sample eval unchanged: both 10/10 at level 2+3. qwen's truth test now returned `'unknown'` for the nullable salary where it returned `None` before: the same model flips on small schema changes, which is why single runs prove little |
| L3-E7 | **Fake postings with ground truth** (`python -m lesson3_structured_output.eval_postings`): 3 postings in `lesson3_structured_output/postings/` built from the DEUS structure with invented details: A junior/remote/salary stated, B senior-lead/on-site/no salary (only a "competitive package"), C a trap with no seniority, work mode or salary (only a €800 learning budget). 5 scalar fields + skills recall each | ✅ **Gemini 15/15** scalar fields, skills 25/25 found, 0 sentence-like. **qwen3:0.6b 9/15:** invented `seniority: ["senior","senior"]` on A and C, `work_mode: "remote"` on the trap, `salary: "unknown"` string on B and C, and put the learning budget/insurance into A's salary; skills 17/25, 3 sentence-like on A. Caveat: the fake postings state things plainly, so this is an easier test than real postings |

**Valid ≠ correct, already on the sample:** the validated output for the sample had `seniority: "unknown"` although the title says *Senior*, `title` included the company name, and `skills` were whole phrases ("5+ years of Python experience") rather than skill names. All three pass the schema; only checking by hand catches them.

### Deviation from the lesson

Still `qwen3:0.6b` instead of `llama3.2:3b`, so `think=False` is passed on every call (including the level 1 baseline) to keep the reasoning step out of the reply.

## Planned · Google Gemini API (free tier) as a second provider

**Why:** a stronger model than `qwen3:0.6b`, still €0. Lesson 2 suggests it as the free upgrade path, and the `complete()` seam makes it a second implementation of one function rather than a rewrite.

**Status:** ✅ built 2026-12-07 (was: considered 2026-12-05). Gemini is now the default provider; `PROVIDER=ollama python -m lesson2_local_model.chat` switches back to the local model. Model: `gemini-3.5-flash-lite` (`gemini-2.5-flash-lite` returns 404 for new users). Key in `.env` as `GEMINI_API_KEY`; `PROVIDER` and `MODEL` can go there too.

**What was built:** `llm.py` now has one private `_raw()` that branches on `PROVIDER`; `complete()` and `complete_structured()` are provider-independent on top of it. Gemini structured output uses `response_mime_type="application/json"` + `response_schema=<Pydantic model>`. Empty replies raise with the `finish_reason`. Free tier is 15 requests/min per model, so Gemini calls are spaced 4.5 s apart (`_throttle`). `lesson2_local_model/test_gemini.py` is the connection check.

### What changes inside `complete()` (nothing else should)

| Concept | Ollama (now) | Gemini (`google-genai` SDK) |
|---------|--------------|-----------------------------|
| Standing instructions | first message with `role: "system"` | `config=GenerateContentConfig(system_instruction=...)` |
| Conversation | `messages=` with `user` / `assistant` | `contents=` with roles `user` / **`model`** (map `assistant` → `model`), text inside `parts` |
| Output cap | `options={"num_predict": N}` | `GenerateContentConfig(max_output_tokens=N)` |
| Reply text | `response.message.content` | `response.text` |
| Why it stopped | `done_reason` (`stop` / `length`) | `candidates[0].finish_reason` (`STOP` / `MAX_TOKENS`) |
| Token counts | `prompt_eval_count` / `eval_count` | `usage_metadata` (field names to confirm in the SDK docs) |

### Things to check before building

- **Limits change often.** Exact free-tier models and rate limits (per minute / per day, per project) are shown in Google AI Studio; check there, not in blog posts.
- **API key.** Create one in AI Studio and keep it in `.env` (already in `.gitignore`); never commit it.
- **Thinking models and small caps.** With a tiny `max_output_tokens`, thinking models can return empty text with `MAX_TOKENS`. Check `finish_reason` before trusting `response.text`.
- **Privacy.** Read the free-tier terms on how prompts may be used; don't send anything private through the free tier.
- **Choosing the provider.** Pick the implementation with one setting (for example a `PROVIDER` env var), so the chat loop stays unchanged.
