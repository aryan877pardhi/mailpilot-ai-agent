
from app.services.gmail_service import fetch_emails, send_reply

emails = fetch_emails(
    max_results=10,
    label_name="Mailpilot-test"
)

if not emails:
    print("No test emails found.")
    raise SystemExit

email = emails[0]

print("Selected email:", email["subject"])
print("Recipient:", email["sender"])

confirmation = input(
    "Type SEND to send a test reply to this recipient: "
)

if confirmation != "SEND":
    print("Sending cancelled.")
    raise SystemExit

result = send_reply(
    original_email=email,
    reply_body="Hello, this is a test reply from MailPilot."
)

print("Email sent successfully!")
print("Message ID:", result["message_id"])
print("Thread ID:", result["thread_id"])
