
from app.services.gmail_service import fetch_emails

emails = fetch_emails(
    max_results=10,
    label_name="Mailpilot-test"
)

print("MAILPILOT TEST INBOX")
print("=" * 40)
print("Emails found:", len(emails))

for index, email in enumerate(emails, start=1):
    print(f"\nEMAIL {index}")
    print("Subject:", email["subject"])
    print("Sender:", email["sender"])
    print("Message ID:", email["id"])
    print("Body length:", len(email["body"]))
