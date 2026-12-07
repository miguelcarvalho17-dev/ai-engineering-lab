from llm import complete

SYSTEM = "You are a concise assistant. Answer in 1-3 sentences."

history = []

while True:
    history.append({"role": "user", "content": input("you> ")})
    reply = complete(SYSTEM, history)
    history.append({"role": "assistant", "content": reply})
    print("bot>", reply)
