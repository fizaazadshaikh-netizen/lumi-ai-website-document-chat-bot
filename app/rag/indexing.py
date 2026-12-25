
from functools import lru_cache
from pathlib import Path

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document as LangChainDocument

from app.core.config import settings


@lru_cache(maxsize=1)
def get_embeddings():
    return HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )


def index_document(user_id: int, document_id: int, text: str):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150
    )

    chunks = splitter.split_text(text)

    if not chunks:
        raise ValueError("No text chunks were created")

    documents = [
        LangChainDocument(
            page_content=chunk,
            metadata={
                "user_id": user_id,
                "document_id": document_id
            }
        )
        for chunk in chunks
    ]

    user_index_dir = (
        Path(settings.VECTORSTORE_DIR) / f"user_{user_id}"
    )
    user_index_dir.mkdir(parents=True, exist_ok=True)

    index_file = user_index_dir / "index.faiss"
    embeddings = get_embeddings()

    if index_file.exists():
        vector_store = FAISS.load_local(
            str(user_index_dir),
            embeddings,
            allow_dangerous_deserialization=True
        )
        vector_store.add_documents(documents)
    else:
        vector_store = FAISS.from_documents(
            documents,
            embeddings
        )

    vector_store.save_local(str(user_index_dir))

    return len(chunks)

def delete_document_from_index(user_id: int, document_id: int):
    user_index_dir = (
        Path(settings.VECTORSTORE_DIR) / f"user_{user_id}"
    )

    index_file = user_index_dir / "index.faiss"

    if not index_file.exists():
        return

    vector_store = FAISS.load_local(
        str(user_index_dir),
        get_embeddings(),
        allow_dangerous_deserialization=True
    )

    vector_store.delete(
        ids=[
            vector_id
            for vector_id, document in vector_store.docstore._dict.items()
            if document.metadata.get("document_id") == document_id
        ]
    )

    vector_store.save_local(str(user_index_dir))
