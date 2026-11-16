
from app.services.unified_response import generate_unified_response


subject = "Application login problem"

body = """
Hello, I cannot log in to my account.
The application keeps showing an internal server error.
Please help me.
"""

analysis = {
    "email_type": "support_request",
    "intent": "technical_support",
    "priority": "high",
    "customer_name": None,
    "issue_summary": "Customer cannot log in due to an internal server error."
}

agent_result = {
    "success": True,
    "analysis": """
    Issue: Login / Authentication
    Error: Internal Server Error
    Escalation Required: Yes
    """
}

reply = generate_unified_response(
    subject=subject,
    body=body,
    route="technical_support_agent",
    analysis=analysis,
    agent_result=agent_result
)

print("\n========== GENERATED CUSTOMER REPLY ==========\n")
print(reply)
print("\n==============================================")
