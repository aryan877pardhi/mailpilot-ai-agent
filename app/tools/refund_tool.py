
from datetime import date


def check_refund_eligibility(order: dict) -> dict:
    """
    Check whether a damaged-product refund request
    meets the initial policy conditions.
    This does not approve or process a refund.
    """

    if not order:
        return {
            "eligible_for_review": False,
            "decision": "escalate",
            "reason": "Order information is missing."
        }

    if order.get("delivery_status", "").lower() != "delivered":
        return {
            "eligible_for_review": False,
            "decision": "escalate",
            "reason": "Order has not been confirmed as delivered."
        }

    delivery_date = order.get("delivery_date")

    if not delivery_date:
        return {
            "eligible_for_review": False,
            "decision": "escalate",
            "reason": "Delivery date is unavailable."
        }

    try:
        delivered_on = date.fromisoformat(delivery_date)
        days_since_delivery = (date.today() - delivered_on).days
    except ValueError:
        return {
            "eligible_for_review": False,
            "decision": "escalate",
            "reason": "Invalid delivery date."
        }

    if days_since_delivery < 0:
        return {
            "eligible_for_review": False,
            "decision": "escalate",
            "reason": "Delivery date is in the future."
        }

    if days_since_delivery > 7:
        return {
            "eligible_for_review": False,
            "decision": "escalate",
            "reason": "The 7-day damaged-product reporting window has passed."
        }

    return {
        "eligible_for_review": True,
        "decision": "human_review_required",
        "reason": "The order meets the initial delivery and reporting-window checks.",
        "days_since_delivery": days_since_delivery
    }
