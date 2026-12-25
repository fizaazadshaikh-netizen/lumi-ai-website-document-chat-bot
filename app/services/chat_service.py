

from sqlalchemy.orm import Session

from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from app.core.config import settings
from app.models.conversation import Conversation, Message
from app.rag.retriever import retrieve_relevant_chunks
from datetime import datetime, timezone

def generate_answer(
    db: Session,
    user_id: int,
    question: str,
    conversation_id: int | None = None
):
    if conversation_id is None:
        conversation = Conversation(
            user_id=user_id,
            title=question[:60]
        )
        conversation.updated_at = datetime.now(timezone.utc)
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    else:
        conversation = (
            db.query(Conversation)
            .filter(
                Conversation.id == conversation_id,
                Conversation.user_id == user_id
            )
            .first()
        )

        if not conversation:
            raise ValueError("Conversation not found")

    previous_messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.desc(), Message.id.desc())
        .limit(10)
        .all()
    )

    previous_messages.reverse()

    db.add(
        Message(
            conversation_id=conversation.id,
            role="user",
            content=question
        )
    )
    db.commit()

    relevant_chunks = retrieve_relevant_chunks(
        user_id=user_id,
        question=question,
        k=4
    )

    context_parts = []
    sources = []

    for chunk in relevant_chunks:
        document_id = chunk["document_id"]

        context_parts.append(
            f"Document ID: {document_id}\n"
            f"Content: {chunk['content']}"
        )

        if document_id not in sources:
            sources.append(document_id)

    context = "\n\n".join(context_parts)

    if not relevant_chunks:
        answer = (
            "I couldn't find relevant information in your uploaded "
            "documents to answer that question."
        )

    else:
        messages = [
            SystemMessage(
                content=(
                    "You are a document question-answering assistant. "
                    "Answer using only the provided document context. "
                    "Use conversation history to understand follow-up "
                    "questions, but do not treat it as factual evidence. "
                    "Do not invent facts or use outside knowledge. "
                    "If the answer is not in the document context, "
                    "clearly say so."
                )
            )
        ]

        for previous in previous_messages:
            if previous.role == "user":
                messages.append(
                    HumanMessage(content=previous.content)
                )
            elif previous.role == "assistant":
                messages.append(
                    AIMessage(content=previous.content)
                )

        messages.append(
            HumanMessage(
                content=(
                    f"Document context:\n{context}\n\n"
                    f"Current question:\n{question}"
                )
            )
        )

        llm = ChatGroq(
            groq_api_key=settings.GROQ_API_KEY,
            model=settings.GROQ_MODEL,
            temperature=0.2
        )

        response = llm.invoke(messages)
        answer = response.content

    db.add(
        Message(
            conversation_id=conversation.id,
            role="assistant",
            content=str(answer)
        )
    )

    conversation.updated_at = datetime.now(timezone.utc)
    db.commit()

    return {
        "conversation_id": conversation.id,
        "answer": answer,
        "sources": sources
    }
