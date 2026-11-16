
from app.services.email_analyzer import analyze_email


def email_classifier_agent(subject: str, body: str) -> dict:
    """
    Specialized agent for understanding customer emails.
    """

    try:
        analysis = analyze_email(subject, body)

        return {
            "success": True,
            "analysis": analysis.model_dump(),
            "message": "Email classified successfully"
        }

    except Exception as e:
        return {
            "success": False,
            "analysis": None,
            "message": str(e)
        }
