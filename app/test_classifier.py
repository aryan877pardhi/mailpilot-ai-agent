
from app.agents.email_classifier import email_classifier_agent

subject = "Damaged Product - Refund Request"

body = """
Hi, my name is Rahul Sharma.
My order ID is ORD12345.
I received a damaged laptop and want a refund.
Please help me.
"""

result = email_classifier_agent(subject, body)

print("\nMAILPILOT EMAIL CLASSIFIER")
print("=" * 40)
print("Success:", result["success"])
print("Analysis:", result["analysis"])
print("Message:", result["message"])
