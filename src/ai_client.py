from ollama import Client




def generate_reply(messages):

    with Client(
        host="http://localhost:11434",
        timeout=60.0,
    ) as client:
        response = client.chat(
            model="qwen3:4b-instruct",
            messages=messages,
            stream=False,
        )

    reply = (response.message.content or "").strip()

    if not reply:
        raise RuntimeError("The local model returned no text.")

    return reply