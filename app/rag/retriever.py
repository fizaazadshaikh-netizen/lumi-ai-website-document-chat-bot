from pathlib import Path

from langchain_community.vectorstores import FAISS

from app.core.config import settings
from app.rag.indexing import get_embeddings


def retrieve_relevant_chunks(
    user_id: int,
    question: str,
    k: int = 4
):
    user_index_dir = Path(settings.VECTORSTORE_DIR) / f"user_{user_id}"
    index_file = user_index_dir / "index.faiss"

    if not index_file.exists():
        return []

    vector_store = FAISS.load_local(
        str(user_index_dir),
        get_embeddings(),
        allow_dangerous_deserialization=True
    )

    results = vector_store.similarity_search(question, k=k)

    return [
        {
            "content": result.page_content,
            "document_id": result.metadata.get("document_id")
        }
        for result in results
    ]
