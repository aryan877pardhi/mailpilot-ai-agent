
from app.agents.supervisor_agent import supervisor_agent

subject = "Damaged Product - Refund Request"

body = """
Hi, my name is Rahul Sharma.
My order ID is ORD12345.
I received a damaged laptop and want a refund.
Please help me.
"""

result = supervisor_agent(subject, body)

print("\nMAILPILOT SUPERVISOR AGENT")
print("=" * 45)

print("Success:", result["success"])
print("Selected Agent:", result["route"])
print("Analysis:", result["analysis"])
print("Message:", result["message"])
