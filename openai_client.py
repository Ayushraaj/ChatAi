import os
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def stream_chat_response(user_message: str):
    stream = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a helpful AI assistant"},
            {"role": "user", "content": user_message}
        ],
        stream=True,
        temperature=0.7
    )

    for chunk in stream:
        if chunk.choices and chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            # Ensure we're sending a clean string
            if content:
                # You can optionally add data: prefix for SSE format
                # yield f"data: {content}\n\n"
                yield content