
from app.services.rag_service import retrieve_policy

results = retrieve_policy(
    "What evidence is required for a damaged product refund?"
)

print("\nMAILPILOT POLICY RETRIEVAL")
print("=" * 45)

for result in results:
    print("\nSource:", result["source"])
    print("Policy:", result["content"])
