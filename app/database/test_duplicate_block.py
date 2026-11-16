from app.database.email_repository import claim_send

try:
    claim_send(
        email_id=3,
        original_gmail_message_id="1a1a118eec8184ef",
        gmail_thread_id="1a198b7764debf72",
        recipient="aryanpardhi877@gmail.com",
        subject="MailPilot Duplicate Protection Test",
    )

    print("ERROR: Duplicate send was not blocked.")

except ValueError as e:
    print("SUCCESS:", e)