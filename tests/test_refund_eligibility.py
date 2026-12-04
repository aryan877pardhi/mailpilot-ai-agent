import unittest
from datetime import date, timedelta

from app.tools.refund_tool import check_refund_eligibility


class TestRefundEligibility(unittest.TestCase):

    def make_order(self, delivery_status="delivered", delivery_date=None):
        return {
            "order_id": "TEST001",
            "delivery_status": delivery_status,
            "delivery_date": delivery_date
        }

    def test_delivered_within_7_days(self):
        order = self.make_order(
            delivery_date=(date.today() - timedelta(days=2)).isoformat()
        )
        result = check_refund_eligibility(order)

        self.assertTrue(result["eligible_for_review"])
        self.assertEqual(result["decision"], "human_review_required")

    def test_delivered_exactly_7_days_ago(self):
        order = self.make_order(
            delivery_date=(date.today() - timedelta(days=7)).isoformat()
        )
        result = check_refund_eligibility(order)

        self.assertTrue(result["eligible_for_review"])
        self.assertEqual(result["decision"], "human_review_required")

    def test_delivered_more_than_7_days_ago(self):
        order = self.make_order(
            delivery_date=(date.today() - timedelta(days=8)).isoformat()
        )
        result = check_refund_eligibility(order)

        self.assertFalse(result["eligible_for_review"])
        self.assertEqual(result["decision"], "escalate")

    def test_order_not_delivered(self):
        order = self.make_order(
            delivery_status="shipped",
            delivery_date=None
        )
        result = check_refund_eligibility(order)

        self.assertEqual(result["decision"], "escalate")

    def test_missing_order(self):
        result = check_refund_eligibility({})

        self.assertEqual(result["decision"], "escalate")

    def test_missing_delivery_date(self):
        order = self.make_order(delivery_date=None)
        result = check_refund_eligibility(order)

        self.assertEqual(result["decision"], "escalate")

    def test_invalid_delivery_date(self):
        order = self.make_order(delivery_date="invalid-date")
        result = check_refund_eligibility(order)

        self.assertEqual(result["decision"], "escalate")

    def test_future_delivery_date(self):
        order = self.make_order(
            delivery_date=(date.today() + timedelta(days=1)).isoformat()
        )
        result = check_refund_eligibility(order)

        self.assertEqual(result["decision"], "escalate")


if __name__ == "__main__":
    unittest.main(verbosity=2)
