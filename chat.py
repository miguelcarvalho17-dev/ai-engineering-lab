from ollama import chat

MODEL = "qwen3:0.6b"
SYSTEM = "You are a concise assistant. Answer in 1-3 sentences."


def complete(system: str, history: list[dict], max_tokens: int = 1000) -> str:
    """Send the conversation to the model. Return the reply text."""
    messages = [{"role": "system", "content": system}] + history
    response = chat(model=MODEL, messages=messages, think=False,
                    options={"num_predict": max_tokens})
    print(f"   [{response.prompt_eval_count} in / {response.eval_count} out"
          f" · {response.done_reason}]")
    return response.message.content


history = []

while True:
    history.append({"role": "user", "content": input("you> ")})
    reply = complete(SYSTEM, history)
    history.append({"role": "assistant", "content": reply})
    print("bot>", reply)
