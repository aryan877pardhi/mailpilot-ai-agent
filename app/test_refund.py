
from app.tools.order_tool import lookup_order
from app.tools.refund_tool import check_refund_eligibility

order_result = lookup_order("ORD12345")

if order_result["found"]:
    result = check_refund_eligibility(order_result["order"])

    print("\nMAILPILOT REFUND ELIGIBILITY")
    print("=" * 40)
    print(result)
else:
    print("Order not found.")
