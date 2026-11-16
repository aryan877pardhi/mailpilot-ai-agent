
from app.services.llm_service import generate_response

print("1. MailPilot started...", flush=True)

prompt = """
A customer asks where their order is.
Write a short, polite response asking for their order ID.
"""

print("2. Sending request to Groq...", flush=True)

try:
    answer = generate_response(prompt)

    print("3. Groq response received!", flush=True)
    print("=" * 40)
    print(repr(answer), flush=True)
    print("=" * 40)

except Exception as e:
    print("ERROR OCCURRED:", repr(e), flush=True)
