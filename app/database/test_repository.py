
from app.database.email_repository import (
    save_email,
    save_analysis,
    save_agent_log,
    save_approval,
)

test_email = {
    "id": "MAILPILOT_TEST_001",
    "thread_id": "THREAD_TEST_001",
    "sender": "test@example.com",
    "subject": "Database integration test",
    "body": "This is a synthetic test email.",
    "date": "2026-11-03",
}

analysis = {
    "email_type": "support_request",
    "intent": "refund",
    "priority": "high",
    "customer_name": "Test Customer",
    "order_id": "TEST123",
    "issue_summary": "Synthetic database test",
    "required_action": "Manual review",
}

email_id = save_email(test_email)

save_analysis(email_id, analysis)

save_agent_log(
    email_id=email_id,
    agent_name="refund_agent",
    status="completed",
    output_summary="Synthetic test execution",
)

save_approval(
    email_id=email_id,
    decision="approved",
    edited_reply="This is a test reply.",
)

print("Repository test completed successfully.")
print("Test email database ID:", email_id)
