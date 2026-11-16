from app.services.llm_service import generate_response


def generate_customer_reply(analysis, email_body: str) -> str:

    prompt = f"""
    You are MailPilot, a professional customer support assistant.

    Customer email:
    {email_body}

    Extracted information:
    Customer name: {analysis.customer_name}
    Order ID: {analysis.order_id}
    Issue: {analysis.issue_summary}
    Intent: {analysis.intent}
    Required action: {analysis.required_action}

    Instructions:
    1. Write a polite and empathetic response.
    2. Acknowledge the customer's problem.
    3. Never claim that a refund has been approved or processed.
    4. Never invent order details or company policies.
    5. Explain that the order and refund eligibility need verification.
    6. Ask for missing information if necessary.
    7. Keep the response concise and professional.
    8. Return only the email reply, without a subject line.
    """

    return generate_response(prompt)