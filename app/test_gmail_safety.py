
import sys
from pathlib import Path

# Add MailPilot project root to Python path
PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.services.gmail_service import (
    get_gmail_service,
    fetch_emails,
    send_reply,
)

tests = [
    ("Gmail connection", get_gmail_service),
    ("Gmail fetch", fetch_emails),
    (
        "Gmail send",
        lambda: send_reply(
            {
                "id": "demo",
                "thread_id": "demo",
                "sender": "test@example.com",
                "subject": "Test",
            },
            "Test reply",
        ),
    ),
]

for name, function in tests:
    try:
        function()
        print(f"{name}: NOT BLOCKED")
    except RuntimeError as error:
        print(f"{name}: BLOCKED - {error}")
