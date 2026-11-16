
from datetime import datetime, timezone

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database.database import SessionLocal
from app.database.models import (
    Email,
    EmailAnalysis,
    AgentLog,
    Approval,
    SentEmail,
)


def save_email(email_data: dict):
    """Save an incoming Gmail email or return its existing record."""
    db: Session = SessionLocal()

    try:
        existing = db.query(Email).filter_by(
            gmail_message_id=email_data["id"]
        ).first()

        if existing:
            return existing.id

        email = Email(
            gmail_message_id=email_data["id"],
            gmail_thread_id=email_data["thread_id"],
            sender=email_data.get("sender"),
            subject=email_data.get("subject"),
            body=email_data.get("body"),
            received_at=email_data.get("date"),
            processing_status="received",
        )

        db.add(email)
        db.commit()
        db.refresh(email)
        return email.id

    except IntegrityError:
        db.rollback()

        existing = db.query(Email).filter_by(
            gmail_message_id=email_data["id"]
        ).first()

        if existing:
            return existing.id
        raise

    finally:
        db.close()


def save_analysis(email_id: int, analysis: dict):
    """Save AI classification and extracted information."""
    db = SessionLocal()

    try:
        record = db.query(EmailAnalysis).filter_by(
            email_id=email_id
        ).first()

        if record is None:
            record = EmailAnalysis(email_id=email_id)
            db.add(record)

        record.email_type = analysis.get("email_type")
        record.intent = analysis.get("intent")
        record.priority = analysis.get("priority")
        record.customer_name = analysis.get("customer_name")
        record.order_id = analysis.get("order_id")
        record.issue_summary = analysis.get("issue_summary")
        record.required_action = analysis.get("required_action")
        record.analysis_data = analysis

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()



def save_agent_log(
    email_id: int,
    agent_name: str,
    status: str,
    output_summary: str = "",
    error_message: str = None,
    workflow_run_id: str = None,
):
    """Record an AI agent execution."""
    db = SessionLocal()

    try:
        log = AgentLog(
            email_id=email_id,
            agent_name=agent_name,
            status=status,
            output_summary=output_summary,
            error_message=error_message,
            workflow_run_id=workflow_run_id,
        )

        db.add(log)
        db.commit()
        db.refresh(log)

        return log.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()



def save_approval(
    email_id: int,
    decision: str,
    edited_reply: str,
):
    """Create or update the human approval record for an email."""

    if decision not in ("approved", "rejected"):
        raise ValueError("Invalid approval decision.")

    db = SessionLocal()

    try:
        approval = (
            db.query(Approval)
            .filter_by(email_id=email_id)
            .order_by(Approval.id.desc())
            .first()
        )

        if approval is None:
            approval = Approval(
                email_id=email_id,
                decision=decision,
                edited_reply=edited_reply,
            )
            db.add(approval)
        else:
            approval.decision = decision
            approval.edited_reply = edited_reply
            approval.decided_at = datetime.now(timezone.utc)

        db.commit()

        return approval.id

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()



def claim_send(
    email_id: int,
    original_gmail_message_id: str,
    gmail_thread_id: str,
    recipient: str,
    subject: str,
):
    """
    Reserve a Gmail message for sending before calling Gmail.

    A database row lock prevents concurrent attempts for the same
    email record. Existing sending, sent, and unknown attempts block
    another attempt.
    """
    db = SessionLocal()

    try:
        email = (
            db.query(Email)
            .filter_by(id=email_id)
            .with_for_update()
            .first()
        )

        if email is None:
            raise ValueError("Email record not found.")

        if email.gmail_message_id != original_gmail_message_id:
            raise ValueError("Gmail message ID does not match the email record.")

        existing = db.query(SentEmail).filter(
            (SentEmail.original_gmail_message_id == original_gmail_message_id)
            | (SentEmail.email_id == email_id)
        ).first()

        if existing:
            if existing.status != "failed":
                raise ValueError(
                    f"Sending blocked. Existing send status: {existing.status}. "
                    "Check Gmail Sent before taking further action."
                )

            # A previous attempt is known to have failed.
            # A retry must be an explicit user action.
            existing.status = "sending"
            existing.error_message = None
            existing.gmail_sent_message_id = None
            existing.sent_at = None

        else:
            reservation = SentEmail(
                email_id=email_id,
                original_gmail_message_id=original_gmail_message_id,
                gmail_thread_id=gmail_thread_id,
                recipient=recipient,
                subject=subject,
                status="sending",
            )
            db.add(reservation)

        email.processing_status = "sending"
        db.commit()

        return True

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def mark_send_success(
    original_gmail_message_id: str,
    gmail_sent_message_id: str,
):
    """Record a confirmed successful Gmail send."""
    db = SessionLocal()

    try:
        record = db.query(SentEmail).filter_by(
            original_gmail_message_id=original_gmail_message_id
        ).with_for_update().first()

        if record is None:
            raise ValueError("No sending reservation found.")

        if record.status != "sending":
            raise ValueError(
                f"Cannot mark success from status: {record.status}"
            )

        record.gmail_sent_message_id = gmail_sent_message_id
        record.status = "sent"
        record.sent_at = datetime.now(timezone.utc)
        record.error_message = None

        email = db.query(Email).filter_by(id=record.email_id).first()
        if email:
            email.processing_status = "sent"

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def mark_send_failure(
    original_gmail_message_id: str,
    error_message: str,
    uncertain: bool = False,
):
    """
    Mark a failed or uncertain send.

    Use uncertain=True when Gmail may have accepted the message
    but the application did not receive a reliable confirmation.
    """
    db = SessionLocal()

    try:
        record = db.query(SentEmail).filter_by(
            original_gmail_message_id=original_gmail_message_id
        ).with_for_update().first()

        if record is None:
            raise ValueError("No sending reservation found.")

        if record.status != "sending":
            raise ValueError(
                f"Cannot mark failure from status: {record.status}"
            )

        record.status = "unknown" if uncertain else "failed"
        record.error_message = error_message

        email = db.query(Email).filter_by(id=record.email_id).first()
        if email:
            email.processing_status = record.status

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_sent_status(original_gmail_message_id: str):
    """Retrieve the current send status for a Gmail message."""
    db = SessionLocal()

    try:
        record = db.query(SentEmail).filter_by(
            original_gmail_message_id=original_gmail_message_id
        ).first()

        return record.status if record else None

    finally:
        db.close()


def record_sent_email(
    email_id: int,
    original_gmail_message_id: str,
    gmail_sent_message_id: str,
    gmail_thread_id: str,
    recipient: str,
    subject: str,
):
    """
    Compatibility helper for an existing reservation.

    Do not use this function as a substitute for claim_send().
    """
    db = SessionLocal()

    try:
        record = db.query(SentEmail).filter_by(
            original_gmail_message_id=original_gmail_message_id
        ).with_for_update().first()

        if record is None:
            raise ValueError("No sending reservation found.")

        if record.email_id != email_id or record.status != "sending":
            raise ValueError("Invalid sending reservation.")

        record.gmail_sent_message_id = gmail_sent_message_id
        record.gmail_thread_id = gmail_thread_id
        record.recipient = recipient
        record.subject = subject
        record.status = "sent"
        record.sent_at = datetime.now(timezone.utc)

        email = db.query(Email).filter_by(id=email_id).first()
        if email:
            email.processing_status = "sent"

        db.commit()

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def get_agent_logs(email_id=None, limit=100):
    """Fetch agent execution history from PostgreSQL."""
    from app.database.models import AgentLog

    db = SessionLocal()

    try:
        query = db.query(AgentLog)

        if email_id is not None:
            query = query.filter(AgentLog.email_id == email_id)

        logs = (
            query
            .order_by(AgentLog.created_at.desc())
            .limit(limit)
            .all()
        )

        return [
            {
                "id": log.id,
                "email_id": log.email_id,
                "workflow_run_id": log.workflow_run_id,
                "agent_name": log.agent_name,
                "status": log.status,
                "output_summary": log.output_summary,
                "error_message": log.error_message,
                "created_at": log.created_at,
            }
            for log in logs
        ]

    finally:
        db.close()
