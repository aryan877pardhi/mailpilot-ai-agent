
from pathlib import Path

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document


BASE_DIR = Path(__file__).resolve().parents[2]
POLICY_FILE = BASE_DIR / "knowledge_base" / "refund_policy.txt"

# Local embedding model
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)


def create_policy_vector_store():
    if not POLICY_FILE.exists():
        raise FileNotFoundError(f"Policy file not found: {POLICY_FILE}")

    policy_text = POLICY_FILE.read_text(encoding="utf-8")

    document = Document(
        page_content=policy_text,
        metadata={"source": "refund_policy.txt"}
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents([document])

    vector_store = FAISS.from_documents(
        chunks,
        embeddings
    )

    return vector_store


def retrieve_policy(query: str, k: int = 3):
    vector_store = create_policy_vector_store()

    results = vector_store.similarity_search(
        query,
        k=k
    )

    return [
        {
            "content": result.page_content,
            "source": result.metadata.get("source")
        }
        for result in results
    ]
