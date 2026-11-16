
from app.agents.email_agent import process_email

subject = "Damaged laptop refund request"

body = """
Hi, my name is Rahul Sharma.
My order ID is ORD12345.
I received a damaged laptop and want a refund.
Please help me.
"""

result = process_email(subject, body)

print("\nMAILPILOT LANGGRAPH AGENT")
print("=" * 45)

print("Status:", result["status"])
print("Analysis:", result["analysis"])
print("\nOrder Details:")
print(result.get("order_details"))

print("\nRefund Decision:")
print(result.get("refund_decision"))
print("Generated Reply:")
print(result["generated_reply"])

if result["error"]:
    print("Error:", result["error"])
