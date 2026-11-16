from app.services.email_analyzer import analyze_email
from app.services.response_generator import generate_customer_reply

subject = "Damaged laptop refund request"

body = """
Hi, my name is Rahul Sharma.
My order ID is ORD12345.
I received a damaged laptop and want a refund.
Please help me.
"""

analysis = analyze_email(subject, body)

reply = generate_customer_reply(analysis, body)

print("\nCUSTOMER EMAIL ANALYSIS")
print(analysis.model_dump_json(indent=2))

print("\nAI GENERATED CUSTOMER REPLY")
print("=" * 50)
print(reply)