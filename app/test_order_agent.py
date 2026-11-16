
from app.agents.order_agent import order_tracking_agent

result = order_tracking_agent("ORD12346")

print("\nMAILPILOT ORDER TRACKING AGENT")
print("=" * 45)
print("Success:", result["success"])
print("Order:", result["order"])
print("Message:", result["message"])
