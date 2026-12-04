import unittest
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database.database import Base
from app.database.models import Email, SentEmail
from app.database import email_repository


class DuplicateSendProtectionTests(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        cls.TestSession = sessionmaker(
            bind=cls.engine,
            expire_on_commit=False,
        )
        Base.metadata.create_all(bind=cls.engine)

    @classmethod
    def tearDownClass(cls):
        Base.metadata.drop_all(bind=cls.engine)
        cls.engine.dispose()

    def setUp(self):
        self.session = self.TestSession()
        self.original_session_factory = email_repository.SessionLocal
        email_repository.SessionLocal = self.TestSession

        unique_id = uuid4().hex
        self.message_id = f"test-{unique_id}"
        self.thread_id = f"thread-{unique_id}"

        self.email = Email(
            gmail_message_id=self.message_id,
            gmail_thread_id=self.thread_id,
            sender="customer@example.com",
            subject="Test refund request",
            body="Fictional test email.",
        )
        self.session.add(self.email)
        self.session.commit()
        self.email_id = self.email.id
        self.session.close()

    def tearDown(self):
        email_repository.SessionLocal = self.original_session_factory

        cleanup = self.TestSession()
        cleanup.query(SentEmail).filter_by(
            email_id=self.email_id
        ).delete()
        cleanup.query(Email).filter_by(
            id=self.email_id
        ).delete()
        cleanup.commit()
        cleanup.close()

    def claim(self, message_id=None):
        return email_repository.claim_send(
            email_id=self.email_id,
            original_gmail_message_id=message_id or self.message_id,
            gmail_thread_id=self.thread_id,
            recipient="customer@example.com",
            subject="Re: Test refund request",
        )

    def set_existing_status(self, status):
        db = self.TestSession()
        db.add(SentEmail(
            email_id=self.email_id,
            original_gmail_message_id=self.message_id,
            gmail_thread_id=self.thread_id,
            recipient="customer@example.com",
            subject="Re: Test refund request",
            status=status,
        ))
        db.commit()
        db.close()

    def test_first_reservation_succeeds(self):
        self.assertTrue(self.claim())

        db = self.TestSession()
        record = db.query(SentEmail).filter_by(
            email_id=self.email_id
        ).one()
        email = db.query(Email).filter_by(id=self.email_id).one()

        self.assertEqual(record.status, "sending")
        self.assertEqual(email.processing_status, "sending")
        db.close()

    def test_duplicate_reservation_is_blocked(self):
        self.claim()

        with self.assertRaisesRegex(ValueError, "Sending blocked"):
            self.claim()

    def test_sending_status_blocks_retry(self):
        self.set_existing_status("sending")
        with self.assertRaisesRegex(ValueError, "Sending blocked"):
            self.claim()

    def test_sent_status_blocks_retry(self):
        self.set_existing_status("sent")
        with self.assertRaisesRegex(ValueError, "Sending blocked"):
            self.claim()

    def test_unknown_status_blocks_retry(self):
        self.set_existing_status("unknown")
        with self.assertRaisesRegex(ValueError, "Sending blocked"):
            self.claim()

    def test_failed_status_allows_explicit_retry(self):
        self.set_existing_status("failed")
        self.assertTrue(self.claim())

        db = self.TestSession()
        record = db.query(SentEmail).filter_by(
            email_id=self.email_id
        ).one()
        self.assertEqual(record.status, "sending")
        self.assertIsNone(record.error_message)
        db.close()

    def test_mismatched_gmail_message_id_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "does not match"):
            self.claim("wrong-message-id")

    def test_missing_email_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Email record not found"):
            email_repository.claim_send(
                email_id=999999999,
                original_gmail_message_id="missing-message",
                gmail_thread_id="missing-thread",
                recipient="customer@example.com",
                subject="Test",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
