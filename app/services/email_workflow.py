
from app.database.email_repository import (
    claim_send,
    mark_send_success,
    mark_send_failure,
)
from app.services.gmail_service import send_reply


def approve_and_send(
    email_id: int,
    original_email: dict,
    edited_reply: str,
):
    """
    Reserve an approved email, send its reply, and record the result.

    Returns:
        dict: Final send status and message details.
    """

    if not original_email:
        raise ValueError("Original email is required.")

    if not edited_reply or not edited_reply.strip():
        raise ValueError("Reply cannot be empty.")

    required_fields = ("id", "thread_id", "sender", "subject")

    for field in required_fields:
        if not original_email.get(field):
            raise ValueError(f"Original email is missing: {field}")

    message_id = original_email["id"]

    # Step 1: Reserve the email before sending.
    claim_send(
        email_id=email_id,
        original_gmail_message_id=message_id,
        gmail_thread_id=original_email["thread_id"],
        recipient=original_email["sender"],
        subject=original_email["subject"],
    )

    # Step 2: Send the reply.
    try:
        result = send_reply(
            original_email=original_email,
            reply_body=edited_reply,
        )

    except Exception as send_error:
        try:
            mark_send_failure(
                original_gmail_message_id=message_id,
                error_message=str(send_error),
                uncertain=True,
            )
        except Exception as status_error:
            raise RuntimeError(
                "Send outcome is uncertain and database status "
                f"could not be updated: {status_error}"
            ) from send_error

        return {
            "status": "unknown",
            "message": (
                "Delivery could not be confirmed. "
                "Check Gmail Sent before retrying."
            ),
        }

    # Step 3: Gmail returned success. Record it in PostgreSQL.
    try:
        if not isinstance(result, dict) or not result.get("message_id"):
            raise ValueError(
                "Gmail returned an incomplete response. "
                "Delivery cannot be confirmed."
            )

        mark_send_success(
            original_gmail_message_id=message_id,
            gmail_sent_message_id=result["message_id"],
        )

    except Exception as db_error:
        # Gmail may already have sent the email.
        try:
            mark_send_failure(
                original_gmail_message_id=message_id,
                error_message=(
                    "Gmail send may have succeeded, but database "
                    f"confirmation failed: {db_error}"
                ),
                uncertain=True,
            )
        except Exception as status_error:
            raise RuntimeError(
                "Gmail may have sent the reply, but the database "
                "could not record the uncertain status. "
                f"Manual verification required: {status_error}"
            ) from db_error

        return {
            "status": "unknown",
            "message": (
                "Gmail may have sent the reply, but database "
                "confirmation failed. Check Gmail Sent before retrying."
            ),
        }

    return {
        "status": "sent",
        "message_id": result["message_id"],
        "thread_id": result.get("thread_id"),
        "recipient": result.get("recipient"),
    }
