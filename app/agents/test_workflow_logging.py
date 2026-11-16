from app.database.email_repository import save_email
from app.agents.multi_agent_graph import run_multi_agent_system

email_data = {
    "id": "MAILPILOT_WORKFLOW_LOG_TEST_001",
    "thread_id": "MAILPILOT_WORKFLOW_LOG_THREAD_001",
    "sender": "test@example.com",
    "subject": "Damaged Product - Refund Request",
    "body": """
    Hi, my name is Rahul Sharma.
    My order ID is ORD12345.
    I received a damaged laptop and want a refund.
    Please help me.
    """,
    "date": "2026-11-06"
}

email_id = save_email(email_data)

print("Testing workflow with database email ID:", email_id)

result = run_multi_agent_system(
    subject=email_data["subject"],
    body=email_data["body"],
    email_id=email_id
)

print("Selected route:", result.get("route"))
print("Workflow status:", result.get("status"))
print("Workflow test completed.")