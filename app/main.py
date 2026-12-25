from fastapi import FastAPI
from app.api.chat import router as chat_router

from app.api.auth import router as auth_router
from app.api.documents import router as documents_router

from app.db.database import Base, engine

from app.models.user import User
from app.models.document import Document
from app.models.conversation import Conversation, Message
from app.api.conversations import router as conversations_router
from app.api.urls import router as urls_router

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Document RAG Chatbot",
    description="Multi-user document and URL-based RAG chatbot using Groq.",
    version="1.0.0"
)

app.include_router(auth_router)
app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(conversations_router)
app.include_router(urls_router)
@app.get("/")
def home():
    return {
        "message": "Document RAG Chatbot API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }