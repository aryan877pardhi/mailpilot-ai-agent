
from app.database.email_repository import (
    claim_send,
    get_sent_status,
)

email_id = 2
gmail_message_id = "1a198b7ed659e0a8"

# First reservation should succeed
claim_send(
    email_id=email_id,
    original_gmail_message_id=gmail_message_id,
    gmail_thread_id="1a198b7764debf72",
    recipient="aryanpardhi877@gmail.com",
    subject="Damaged Product - Refund Request",
)

print("First reservation:", get_sent_status(gmail_message_id))

# Second reservation should be blocked
try:
    claim_send(
        email_id=email_id,
        original_gmail_message_id=gmail_message_id,
        gmail_thread_id="1a198b7764debf72",
        recipient="your-test-email@example.com",
        subject="Damaged Product - Refund Request",
    )
    print("ERROR: Duplicate reservation was not blocked.")

except ValueError as e:
    print("Duplicate protection:", e)
