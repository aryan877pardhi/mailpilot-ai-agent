
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("GROQ_MODEL","openai/gpt-oss-120b")

if not API_KEY:
    raise ValueError("GROQ_API_KEY missing in .env")

if not MODEL:
    raise ValueError("GROQ_MODEL missing in .env")

client = Groq(api_key=API_KEY)


def generate_response(prompt: str) -> str:
    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are MailPilot, a professional customer "
                    "support AI assistant. Be accurate, concise "
                    "and helpful. Never invent customer or order data."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,
        max_tokens=1000
    )

    return response.choices[0].message.content or ""
