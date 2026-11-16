
from app.agents.technical_support_agent import technical_support_agent

subject = "Unable to log into my account"

body = """
Hello Support Team,

I am unable to log into my account.
After entering my credentials, the application
shows an internal server error.

Please help me resolve this issue.

Thanks.
"""

result = technical_support_agent(subject, body)

print("\nMAILPILOT TECHNICAL SUPPORT AGENT")
print("=" * 45)
print("Success:", result["success"])
print("Analysis:", result["analysis"])
