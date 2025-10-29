from dotenv import load_dotenv
import os

load_dotenv()
API_KEY = os.getenv("groq_api")

from groq import Groq

import streamlit as st

client = Groq(
    api_key=API_KEY
)
print("Client initialized.", client)

while True:  
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": input("Enter your prompt: "),
            }
        ],
        model="openai/gpt-oss-120b",
        temperature=1,
        max_completion_tokens=2500,
        top_p=1,
        stream=True,
        stop=None
    )
    for chunk in chat_completion:
            print(chunk.choices[0].delta.content or "", end="")
        