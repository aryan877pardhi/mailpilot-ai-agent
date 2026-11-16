
from app.database.email_repository import get_agent_logs

logs = get_agent_logs(email_id=4)

print("\nMAILPILOT AGENT EXECUTION HISTORY")
print("-" * 45)

for log in logs:
    print("Agent:", log["agent_name"])
    print("Status:", log["status"])
    print("Created:", log["created_at"])
    print("-" * 45)

print("Total agent executions:", len(logs))
