
# Mock order database for MailPilot

ORDERS = {
    "ORD12345": {
        "order_id": "ORD12345",
        "customer_name": "Rahul Sharma",
        "product": "Laptop",
        "delivery_status": "Delivered",
        "condition": "Customer reported damaged",
        "refund_status": "Pending verification",
        "delivery_date": "2026-10-30",
        "amount": 55000,
        "payment_status": "Paid"
    },
    "ORD12346": {
        "order_id": "ORD12346",
        "customer_name": "Priya Verma",
        "product": "Smartphone",
        "delivery_status": "Shipped",
        "condition": "Not reported",
        "refund_status": "Not requested",
        "amount": 25000,
        "payment_status": "Paid"
    }
}


def lookup_order(order_id: str) -> dict:
    """
    Look up an order using its order ID.
    Returns order details or an error message.
    """

    order = ORDERS.get(order_id.strip().upper())

    if not order:
        return {
            "found": False,
            "message": f"No order found with ID {order_id}"
        }

    return {
        "found": True,
        "order": order
    }
