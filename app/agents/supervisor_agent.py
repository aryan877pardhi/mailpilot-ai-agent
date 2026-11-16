

from app.agents.email_classifier import email_classifier_agent


def supervisor_agent(subject: str, body: str) -> dict:
    """
    Supervisor Agent:
    Classifies incoming emails and selects
    the appropriate specialized agent.
    """

    result = email_classifier_agent(subject, body)

    if not result["success"]:
        return {
            "success": False,
            "route": "error",
            "analysis": None,
            "message": result["message"]
        }

    analysis = result["analysis"]

    email_type = analysis.get("email_type")
    intent = analysis.get("intent")

    # Route based on the customer's primary intent.
    if intent == "complaint":
        route = "complaint_agent"

    elif intent == "refund":
        route = "refund_agent"

    elif intent == "order_tracking":
        route = "order_tracking_agent"

    elif intent == "technical_support":
        route = "technical_support_agent"

    elif intent == "general_query":
        route = "knowledge_agent"

    else:
        route = "human_review"

    return {
        "success": True,
        "route": route,
        "analysis": analysis,
        "message": f"Supervisor selected {route}"
    }
