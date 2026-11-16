
from datetime import datetime, timezone


DEMO_EMAILS = [
    {
        "id": "demo-msg-001",
        "thread_id": "demo-thread-001",
        "sender": "rahul.sharma@example.com",
        "subject": "Damaged Product - Refund Request",
        "date": datetime.now(timezone.utc).isoformat(),
        "body": """Hi MailPilot Support,

My name is Rahul Sharma.

My order ID is ORD12345.

I received a damaged laptop and would like to request a refund.

Please look into this issue and let me know the next steps.

Thank you,
Rahul Sharma""",
    },
    {
        "id": "demo-msg-002",
        "thread_id": "demo-thread-002",
        "sender": "priya.mehta@example.com",
        "subject": "Where is my order?",
        "date": datetime.now(timezone.utc).isoformat(),
        "body": """Hello,

My name is Priya Mehta.

My order ID is ORD67890.

I placed an order recently but have not received a delivery update.

Could you please help me check its status?

Regards,
Priya""",
    },
    {
        "id": "demo-msg-003",
        "thread_id": "demo-thread-003",
        "sender": "support.user@example.com",
        "subject": "Product is not working",
        "date": datetime.now(timezone.utc).isoformat(),
        "body": """Hello Support Team,

I received my product, but it is not working properly.

I have tried restarting it, but the problem continues.

Please help me with troubleshooting.

Thank you.""",
    },
]


def fetch_demo_emails():
    """Return safe synthetic emails for the public demonstration."""
    return [email.copy() for email in DEMO_EMAILS]
