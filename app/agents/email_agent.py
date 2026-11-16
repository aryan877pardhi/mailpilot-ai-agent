
from typing import TypedDict, Optional

from langgraph.graph import StateGraph, START, END
from app.services.rag_service import retrieve_policy
from app.services.email_analyzer import analyze_email, EmailAnalysis
from app.services.response_generator import generate_customer_reply
from app.tools.order_tool import lookup_order
from app.tools.refund_tool import check_refund_eligibility

class EmailState(TypedDict):
    subject: str
    body: str
    analysis: Optional[dict]
    order_details: Optional[dict]
    generated_reply: str
    status: str
    error: str
    policy_context: str
    refund_decision: Optional[dict]


def classify_email(state: EmailState):
    try:
        analysis = analyze_email(state["subject"], state["body"])

        return {
            "analysis": analysis.model_dump(),
            "status": "classified",
            "error": ""
        }

    except Exception as e:
        return {
            "status": "failed",
            "error": str(e)
        }


def route_email(state: EmailState):
    if state.get("status") == "failed":
        return "error"

    analysis = state["analysis"]

    if analysis["email_type"] == "support_request":
        if analysis.get("order_id"):
            return "lookup_order"

        return "generate_reply"

    return "other"


def order_lookup_node(state: EmailState):
    order_id = state["analysis"].get("order_id")

    result = lookup_order(order_id)

    return {
        "order_details": result
    }
def refund_eligibility_node(state: EmailState):
    order_details = state.get("order_details")

    if not order_details or not order_details.get("found"):
        result = {
            "eligible_for_review": False,
            "decision": "escalate",
            "reason": "Order could not be verified."
        }
    else:
        result = check_refund_eligibility(
            order_details["order"]
        )

    return {
        "refund_decision": result
    }
def retrieve_policy_node(state: EmailState):
    analysis = state["analysis"]

    query = (
        f"{analysis['intent']} "
        f"{analysis['issue_summary']} "
        f"{analysis['required_action']}"
    )

    results = retrieve_policy(query)

    return {
        "policy_context": "\n\n".join(
            item["content"] for item in results
        )
    }

def generate_reply(state: EmailState):
    analysis = EmailAnalysis(**state["analysis"])

    order_details = state.get("order_details")
    policy_context = state.get("policy_context", "")
    refund_decision = state.get("refund_decision", {})

    prompt_context = f"""
CUSTOMER EMAIL:
{state["body"]}

ORDER INFORMATION:
{order_details}

REFUND ELIGIBILITY DECISION:
{refund_decision}

COMPANY REFUND POLICY:
{policy_context}

INSTRUCTIONS:
1. Use the provided order information and policy.
2. Explain the preliminary eligibility decision accurately.
3. Never promise or approve a refund.
4. Only a human can authorize a refund.
5. Do not invent requirements, deadlines, or facts.
6. If information is missing, ask the customer or escalate.
7. Write a polite and professional response.
8. Do not include placeholders such as [Your Name].
"""

    reply = generate_customer_reply(analysis, prompt_context)

    return {
        "generated_reply": reply,
        "status": "waiting_for_approval"
    }

def handle_other_email(state: EmailState):
    return {
        "generated_reply": "",
        "status": "non_support_email"
    }


def handle_error(state: EmailState):
    return {
        "status": "failed"
    }


workflow = StateGraph(EmailState)

workflow.add_node("classify", classify_email)
workflow.add_node("lookup_order", order_lookup_node)
workflow.add_node("generate_reply", generate_reply)
workflow.add_node("other_email", handle_other_email)
workflow.add_node("error", handle_error)
workflow.add_node("retrieve_policy", retrieve_policy_node)
workflow.add_edge(START, "classify")
workflow.add_node(
    "refund_eligibility",
    refund_eligibility_node
)
workflow.add_conditional_edges(
    "classify",
    route_email,
    {
        "lookup_order": "lookup_order",
        "generate_reply": "retrieve_policy",
        "other": "other_email",
        "error": "error"
    }
)

workflow.add_edge("lookup_order", "refund_eligibility")
workflow.add_edge("refund_eligibility", "retrieve_policy")
workflow.add_edge("retrieve_policy", "generate_reply")
workflow.add_edge("generate_reply", END)
workflow.add_edge("other_email", END)
workflow.add_edge("error", END)

email_agent = workflow.compile()


def process_email(subject: str, body: str):
    initial_state = {
        "subject": subject,
        "body": body,
        "analysis": None,
        "order_details": None,
        "generated_reply": "",
        "status": "started",
        "error": "",
        "refund_decision": None,
        "policy_context": ""
    }

    return email_agent.invoke(initial_state)
