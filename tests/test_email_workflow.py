
import unittest
from unittest.mock import patch

from app.services.email_workflow import approve_and_send


class EmailWorkflowTests(unittest.TestCase):

    def setUp(self):
        self.email = {
            "id": "test-gmail-123",
            "thread_id": "test-thread-123",
            "sender": "customer@example.com",
            "subject": "Test email",
        }

        self.email_id = 101
        self.reply = "This is a fictional test reply."

    @patch("app.services.email_workflow.mark_send_failure")
    @patch("app.services.email_workflow.mark_send_success")
    @patch("app.services.email_workflow.send_reply")
    @patch("app.services.email_workflow.claim_send")
    def test_successful_send(
        self, mock_claim, mock_send, mock_success, mock_failure
    ):
        mock_send.return_value = {
            "message_id": "sent-123",
            "thread_id": "test-thread-123",
            "recipient": "customer@example.com",
        }

        result = approve_and_send(
            self.email_id, self.email, self.reply
        )

        self.assertEqual(result["status"], "sent")
        self.assertEqual(result["message_id"], "sent-123")
        mock_claim.assert_called_once()
        mock_send.assert_called_once()
        mock_success.assert_called_once()
        mock_failure.assert_not_called()

    @patch("app.services.email_workflow.mark_send_failure")
    @patch("app.services.email_workflow.mark_send_success")
    @patch("app.services.email_workflow.send_reply")
    @patch("app.services.email_workflow.claim_send")
    def test_gmail_exception_marks_unknown(
        self, mock_claim, mock_send, mock_success, mock_failure
    ):
        mock_send.side_effect = RuntimeError("Gmail timeout")

        result = approve_and_send(
            self.email_id, self.email, self.reply
        )

        self.assertEqual(result["status"], "unknown")
        mock_failure.assert_called_once()

        self.assertTrue(
            mock_failure.call_args.kwargs["uncertain"]
        )

        mock_success.assert_not_called()

    @patch("app.services.email_workflow.mark_send_failure")
    @patch("app.services.email_workflow.mark_send_success")
    @patch("app.services.email_workflow.send_reply")
    @patch("app.services.email_workflow.claim_send")
    def test_database_confirmation_failure_marks_unknown(
        self, mock_claim, mock_send, mock_success, mock_failure
    ):
        mock_send.return_value = {
            "message_id": "sent-123",
            "thread_id": "test-thread-123",
            "recipient": "customer@example.com",
        }

        mock_success.side_effect = RuntimeError(
            "PostgreSQL unavailable"
        )

        result = approve_and_send(
            self.email_id, self.email, self.reply
        )

        self.assertEqual(result["status"], "unknown")
        mock_failure.assert_called_once()

        self.assertTrue(
            mock_failure.call_args.kwargs["uncertain"]
        )

    @patch("app.services.email_workflow.mark_send_failure")
    @patch("app.services.email_workflow.mark_send_success")
    @patch("app.services.email_workflow.send_reply")
    @patch("app.services.email_workflow.claim_send")
    def test_both_database_updates_fail(
        self, mock_claim, mock_send, mock_success, mock_failure
    ):
        mock_send.return_value = {
            "message_id": "sent-123",
            "thread_id": "test-thread-123",
            "recipient": "customer@example.com",
        }

        mock_success.side_effect = RuntimeError(
            "PostgreSQL unavailable"
        )

        mock_failure.side_effect = RuntimeError(
            "Database still unavailable"
        )

        with self.assertRaisesRegex(
            RuntimeError, "Manual verification required"
        ):
            approve_and_send(
                self.email_id, self.email, self.reply
            )

    @patch("app.services.email_workflow.send_reply")
    @patch("app.services.email_workflow.claim_send")
    def test_reservation_failure_prevents_gmail_send(
        self, mock_claim, mock_send
    ):
        mock_claim.side_effect = ValueError(
            "Sending blocked. Existing send status: sent."
        )

        with self.assertRaisesRegex(ValueError, "Sending blocked"):
            approve_and_send(
                self.email_id, self.email, self.reply
            )

        mock_send.assert_not_called()

    @patch("app.services.email_workflow.claim_send")
    @patch("app.services.email_workflow.send_reply")
    def test_empty_reply_is_rejected(
        self, mock_send, mock_claim
    ):
        with self.assertRaisesRegex(ValueError, "Reply cannot be empty"):
            approve_and_send(
                self.email_id, self.email, "   "
            )

        mock_claim.assert_not_called()
        mock_send.assert_not_called()

    @patch("app.services.email_workflow.mark_send_failure")
    @patch("app.services.email_workflow.mark_send_success")
    @patch("app.services.email_workflow.send_reply")
    @patch("app.services.email_workflow.claim_send")
    def test_incomplete_gmail_response_marks_unknown(
        self, mock_claim, mock_send, mock_success, mock_failure
    ):
        mock_send.return_value = {
            "thread_id": "test-thread-123",
            "recipient": "customer@example.com",
        }

        result = approve_and_send(
            self.email_id, self.email, self.reply
        )

        self.assertEqual(result["status"], "unknown")
        mock_success.assert_not_called()
        mock_failure.assert_called_once()
        self.assertTrue(
            mock_failure.call_args.kwargs["uncertain"]
        )
if __name__ == "__main__":
    unittest.main(verbosity=2)
