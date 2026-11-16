
from app.services.llm_service import generate_response


def technical_support_agent(subject: str, body: str) -> dict:
    """Analyze and suggest solutions for technical support emails."""

    prompt = f"""
You are a professional technical support AI agent.

Analyze this customer email.

Subject: {subject}
Email: {body}

Provide:

Issue Category:
Issue Summary:
Possible Cause:
Recommended Troubleshooting Steps:
Escalation Required: Yes or No

Rules:
- Give clear and simple troubleshooting steps.
- Never invent account information.
- Never ask customers to share passwords or OTPs.
- Do not claim that an issue is fixed without verification.
- Escalate issues that cannot be resolved safely.
"""

    try:
        result = generate_response(prompt)

        return {
            "success": True,
            "analysis": result
        }

    except Exception as e:
        return {
            "success": False,
            "analysis": None,
            "error": str(e)
        }
