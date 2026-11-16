
from app.services.llm_service import generate_response


def complaint_resolution_agent(subject: str, body: str) -> dict:
    """Analyze and recommend resolution for customer complaints."""

    prompt = f"""
You are a professional customer complaint resolution agent.

Analyze this customer email.

Subject: {subject}
Email: {body}

Return your response in this exact structure:

Sentiment: Positive, Neutral, or Negative
Urgency: Low, Medium, High, or Urgent
Complaint: Short summary
Recommended Action: Suggested next step
Escalation Required: Yes or No

Rules:
- Be empathetic.
- Never promise refunds or compensation.
- Escalate serious complaints.
- Do not invent customer or order information.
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
