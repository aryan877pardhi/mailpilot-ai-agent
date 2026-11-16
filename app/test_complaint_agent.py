
from app.agents.complaint_agent import complaint_resolution_agent

subject = "Very disappointed with damaged product"

body = """
I ordered a laptop, but it arrived damaged.
I am very disappointed with your service.
Please resolve this issue immediately.
"""

result = complaint_resolution_agent(subject, body)

print("\nMAILPILOT COMPLAINT AGENT")
print("=" * 45)
print("Success:", result["success"])
print("Analysis:", result["analysis"])
