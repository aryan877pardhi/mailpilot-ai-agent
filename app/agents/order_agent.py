
from app.tools.order_tool import lookup_order


def order_tracking_agent(order_id: str) -> dict:
    """Specialized agent for customer order tracking."""

    try:
        result = lookup_order(order_id)

        if not result["found"]:
            return {
                "success": False,
                "order": None,
                "message": "Order not found. Please verify the order ID."
            }

        order = result["order"]

        return {
            "success": True,
            "order": order,
            "message": (
                f"Order {order_id} is currently "
                f"{order['delivery_status']}."
            )
        }

    except Exception as e:
        return {
            "success": False,
            "order": None,
            "message": str(e)
        }
