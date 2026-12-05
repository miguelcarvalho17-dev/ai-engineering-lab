import ollama

MODEL = "qwen3:0.6b"                 # runs locally via the Ollama server
history = [                             # ← the ONLY memory there is
    {"role": "system", "content": "You are a concise assistant. Answer in 1-3 sentences."},
]

while True:
    history.append({"role": "user", "content": input("you> ")})

    response = ollama.chat(
        model=MODEL,
        messages=history,               # resend everything, every turn
        think=False,                    # skip qwen3's reasoning step: faster, shorter
    )

    reply = response.message.content
    history.append({"role": "assistant", "content": reply})

    print("bot>", reply)
    print(f"   [{response.prompt_eval_count} in / {response.eval_count} out · {response.done_reason}]")
