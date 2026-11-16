
from app.services.email_analyzer import analyze_email

subject = "Refund required for my order"

body = """
Hello Support,

My name is Rahul Sharma.

I ordered a laptop with order ID ORD12345.
The product arrived damaged.

I want a refund as soon as possible.

Please help me.
"""

result = analyze_email(subject, body)

print("\nMAILPILOT EMAIL ANALYSIS")
print("=" * 45)

print(result.model_dump_json(indent=4))
