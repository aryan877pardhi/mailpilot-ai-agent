from uuid import uuid4
from typing import TypedDict, Optional, Any

from langgraph.graph import StateGraph, START, END

from app.agents.supervisor_agent import supervisor_agent
from app.agents.email_agent import process_email
from app.agents.order_agent import order_tracking_agent
from app.agents.complaint_agent import complaint_resolution_agent
from app.agents.technical_support_agent import technical_support_agent
from app.agents.knowledge_agent import knowledge_agent

from app.services.unified_response import generate_unified_response
from app.database.email_repository import save_agent_log


class MultiAgentState(TypedDict, total=False):
    subject: str
    body: str
    email_id: Optional[int]
    route: str
    analysis: dict
    agent_result: Any
    customer_reply: str
    status: str
    error: Optional[str]
    workflow_run_id:str


def log_agent(state, agent_name, status, output_summary="", error=None):
    """Save an agent execution record without crashing the workflow."""
    email_id = state.get("email_id")

    if email_id is None:
        return

    try:
        save_agent_log(
            email_id=email_id,
            agent_name=agent_name,
            status=status,
            output_summary=str(output_summary)[:2000],
            error_message=str(error)[:2000] if error else None,
            workflow_run_id=state.get("workflow_run_id"),
        )
    except Exception as log_error:
        # Logging failure should not hide the original agent result.
        print(f"Database logging failed for {agent_name}: {log_error}")


# 1. Supervisor
def supervisor_node(state: MultiAgentState):
    try:
        result = supervisor_agent(
            subject=state["subject"],
            body=state["body"]
        )

        if not result["success"]:
            message = result.get("message", "Supervisor failed")
            log_agent(state, "supervisor", "failed", error=message)
            return {"status": "failed", "error": message}

        log_agent(
            state,
            "supervisor",
            "completed",
            output_summary=f"Selected route: {result['route']}"
        )

        return {
            "route": result["route"],
            "analysis": result["analysis"],
            "status": "supervisor_completed"
        }

    except Exception as e:
        log_agent(state, "supervisor", "failed", error=e)
        return {"status": "failed", "error": str(e)}


# 2. Refund agent
def refund_node(state: MultiAgentState):
    try:
        result = process_email(
            subject=state["subject"],
            body=state["body"]
        )

        log_agent(
            state, "refund_agent", "completed",
            output_summary=result
        )

        return {
            "agent_result": result,
            "status": result.get("status", "agent_executed")
        }

    except Exception as e:
        log_agent(state, "refund_agent", "failed", error=e)
        return {"status": "failed", "error": str(e)}


# 3. Order tracking agent
def order_tracking_node(state: MultiAgentState):
    try:
        order_id = state.get("analysis", {}).get("order_id")

        if not order_id:
            result = {"message": "Order ID is missing"}
            log_agent(
                state, "order_tracking_agent",
                "needs_review", output_summary=result
            )
            return {
                "status": "waiting_for_human_review",
                "agent_result": result
            }

        result = order_tracking_agent(order_id)

        log_agent(
            state, "order_tracking_agent", "completed",
            output_summary=result
        )

        return {
            "agent_result": result,
            "status": "agent_executed"
        }

    except Exception as e:
        log_agent(state, "order_tracking_agent", "failed", error=e)
        return {"status": "failed", "error": str(e)}


# 4. Complaint agent
def complaint_node(state: MultiAgentState):
    try:
        result = complaint_resolution_agent(
            subject=state["subject"],
            body=state["body"]
        )

        log_agent(
            state, "complaint_agent", "completed",
            output_summary=result
        )

        return {
            "agent_result": result,
            "status": "agent_executed"
        }

    except Exception as e:
        log_agent(state, "complaint_agent", "failed", error=e)
        return {"status": "failed", "error": str(e)}


# 5. Technical support agent
def technical_support_node(state: MultiAgentState):
    try:
        result = technical_support_agent(
            subject=state["subject"],
            body=state["body"]
        )

        log_agent(
            state, "technical_support_agent", "completed",
            output_summary=result
        )

        return {
            "agent_result": result,
            "status": "agent_executed"
        }

    except Exception as e:
        log_agent(state, "technical_support_agent", "failed", error=e)
        return {"status": "failed", "error": str(e)}


# 6. Knowledge agent
def knowledge_node(state: MultiAgentState):
    try:
        result = knowledge_agent(state["body"])

        log_agent(
            state, "knowledge_agent", "completed",
            output_summary=result
        )

        return {
            "agent_result": result,
            "status": "agent_executed"
        }

    except Exception as e:
        log_agent(state, "knowledge_agent", "failed", error=e)
        return {"status": "failed", "error": str(e)}


# 7. Human review fallback
def human_review_node(state: MultiAgentState):
    log_agent(
        state, "human_review", "needs_review",
        output_summary=state.get("error", "Manual review required")
    )

    return {
        "status": "waiting_for_human_review",
        "agent_result": {
            "message": "This email needs manual review."
        }
    }


# 8. Unified customer response
def response_node(state: MultiAgentState):
    try:
        agent_result = state.get("agent_result", {})

        if (
            state.get("route") == "refund_agent"
            and isinstance(agent_result, dict)
            and agent_result.get("generated_reply")
        ):
            reply = agent_result["generated_reply"]
        else:
            reply = generate_unified_response(
                subject=state["subject"],
                body=state["body"],
                route=state["route"],
                analysis=state.get("analysis", {}),
                agent_result=agent_result
            )

        log_agent(
            state, "response_generator", "completed",
            output_summary="Customer reply generated"
        )

        return {
            "customer_reply": reply,
            "status": "waiting_for_approval"
        }

    except Exception as e:
        log_agent(state, "response_generator", "failed", error=e)

        return {
            "customer_reply": "",
            "status": "response_generation_failed_needs_review",
            "error": str(e)
        }


# 9. Supervisor routing
def route_to_agent(state: MultiAgentState):
    if state.get("status") == "failed":
        return "human_review"

    route = state.get("route", "human_review")

    allowed_routes = {
        "refund_agent": "refund",
        "order_tracking_agent": "order_tracking",
        "complaint_agent": "complaint",
        "technical_support_agent": "technical_support",
        "knowledge_agent": "knowledge",
    }

    return allowed_routes.get(route, "human_review")


# 10. Build graph
def build_multi_agent_graph():
    graph = StateGraph(MultiAgentState)

    graph.add_node("supervisor", supervisor_node)
    graph.add_node("refund", refund_node)
    graph.add_node("order_tracking", order_tracking_node)
    graph.add_node("complaint", complaint_node)
    graph.add_node("technical_support", technical_support_node)
    graph.add_node("knowledge", knowledge_node)
    graph.add_node("human_review", human_review_node)
    graph.add_node("generate_response", response_node)

    graph.add_edge(START, "supervisor")

    graph.add_conditional_edges(
        "supervisor",
        route_to_agent,
        {
            "refund": "refund",
            "order_tracking": "order_tracking",
            "complaint": "complaint",
            "technical_support": "technical_support",
            "knowledge": "knowledge",
            "human_review": "human_review",
        }
    )

    for node in [
        "refund",
        "order_tracking",
        "complaint",
        "technical_support",
        "knowledge",
    ]:
        graph.add_edge(node, "generate_response")

    graph.add_edge("generate_response", END)
    graph.add_edge("human_review", END)

    return graph.compile()


multi_agent_graph = build_multi_agent_graph()


def run_multi_agent_system(
    subject: str,
    body: str,
    email_id: Optional[int] = None
):
    workflow_run_id = str(uuid4())
    return multi_agent_graph.invoke({
        "subject": subject,
        "body": body,
        "email_id": email_id,
        "workflow_run_id":workflow_run_id,
        "status": "started",
        "error": None
    })
