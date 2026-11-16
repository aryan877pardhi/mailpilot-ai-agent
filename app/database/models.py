
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    JSON,
)

from sqlalchemy.orm import relationship

from app.database.database import Base


def utc_now():
    return datetime.now(timezone.utc)


# --------------------------------------------------
# 1. Emails table
# --------------------------------------------------

class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)

    gmail_message_id = Column(String(255), unique=True, nullable=False, index=True)
    gmail_thread_id = Column(String(255), nullable=False, index=True)

    sender = Column(String(500))
    subject = Column(String(1000))
    body = Column(Text)

    received_at = Column(String(255))

    processing_status = Column(
        String(50),
        default="received",
        nullable=False
    )

    created_at = Column(DateTime(timezone=True), default=utc_now)

    analysis = relationship(
        "EmailAnalysis",
        back_populates="email",
        uselist=False,
        cascade="all, delete-orphan"
    )

    approvals = relationship(
        "Approval",
        back_populates="email",
        cascade="all, delete-orphan"
    )

    sent_record = relationship(
        "SentEmail",
        back_populates="email",
        uselist=False
    )

    agent_logs = relationship(
        "AgentLog",
        back_populates="email",
        cascade="all, delete-orphan"
    )


# --------------------------------------------------
# 2. Email Analysis table
# --------------------------------------------------

class EmailAnalysis(Base):
    __tablename__ = "email_analysis"

    id = Column(Integer, primary_key=True, index=True)

    email_id = Column(
        Integer,
        ForeignKey("emails.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    email_type = Column(String(100))
    intent = Column(String(100))
    priority = Column(String(50))

    customer_name = Column(String(255))
    order_id = Column(String(100))

    issue_summary = Column(Text)
    required_action = Column(Text)

    analysis_data = Column(JSON)

    created_at = Column(DateTime(timezone=True), default=utc_now)

    email = relationship("Email", back_populates="analysis")


# --------------------------------------------------
# 3. Agent Logs table
# --------------------------------------------------

class AgentLog(Base):
    __tablename__ = "agent_logs"

    id = Column(Integer, primary_key=True, index=True)

    email_id = Column(
        Integer,
        ForeignKey("emails.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    workflow_run_id = Column(String(100), nullable=True, index=True)

    agent_name = Column(String(150), nullable=False)
    status = Column(String(100))

    input_summary = Column(Text)
    output_summary = Column(Text)
    error_message = Column(Text)

    created_at = Column(DateTime(timezone=True), default=utc_now)

    email = relationship("Email", back_populates="agent_logs")


# --------------------------------------------------
# 4. Approvals table
# --------------------------------------------------

class Approval(Base):
    __tablename__ = "approvals"

    id = Column(Integer, primary_key=True, index=True)

    email_id = Column(
        Integer,
        ForeignKey("emails.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    decision = Column(String(50), nullable=False)
    edited_reply = Column(Text)

    decided_at = Column(DateTime(timezone=True), default=utc_now)

    email = relationship("Email", back_populates="approvals")


# --------------------------------------------------
# 5. Sent Emails table
# --------------------------------------------------

class SentEmail(Base):
    __tablename__ = "sent_emails"

    id = Column(Integer, primary_key=True, index=True)

    email_id = Column(
        Integer,
        ForeignKey("emails.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    original_gmail_message_id = Column(
        String(255),
        unique=True,
        nullable=False
    )

    gmail_sent_message_id = Column(
        String(255),
        unique=True
    )

    gmail_thread_id = Column(String(255))

    recipient = Column(String(500))
    subject = Column(String(1000))

    status = Column(
        String(50),
        default="pending",
        nullable=False
    )

    error_message = Column(Text)

    created_at = Column(DateTime(timezone=True), default=utc_now)
    sent_at = Column(DateTime(timezone=True))

    email = relationship("Email", back_populates="sent_record")
