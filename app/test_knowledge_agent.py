
from app.agents.knowledge_agent import knowledge_agent

question = "How many days does a customer have to report a damaged product?"

result = knowledge_agent(question)

print("\nMAILPILOT KNOWLEDGE AGENT")
print("=" * 45)
print("Success:", result["success"])
print("Answer:", result["answer"])
print("Sources:", result.get("sources"))
