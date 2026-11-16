
from app.services.rag_service import retrieve_policy
from app.services.llm_service import generate_response


def knowledge_agent(question: str) -> dict:
    """Answer customer questions using company knowledge."""

    try:
        documents = retrieve_policy(question)

        if not documents:
            return {
                "success": True,
                "answer": None,
                "escalation_required": True,
                "message": "No relevant company policy was found."
            }

        context = "\n\n".join(
            document["content"] for document in documents
        )

        prompt = f"""
You are MailPilot's FAQ and Knowledge Agent.

CUSTOMER QUESTION:
{question}

RETRIEVED COMPANY POLICY:
{context}

INSTRUCTIONS:
1. Answer using only the retrieved policy.
2. Never invent company policies.
3. If the information is insufficient, say so.
4. Keep the answer simple and professional.
5. Do not promise refunds or exceptions.

Return:
Answer:
Escalation Required: Yes or No
"""

        answer = generate_response(prompt)

        return {
            "success": True,
            "answer": answer,
            "sources": [
                document["source"] for document in documents
            ]
        }

    except Exception as e:
        return {
            "success": False,
            "answer": None,
            "error": str(e)
        }
