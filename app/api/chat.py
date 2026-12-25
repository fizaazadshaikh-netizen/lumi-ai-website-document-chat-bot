
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_user
from app.db.database import get_db
from app.models.user import User
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chat_service import generate_answer


router = APIRouter(
    prefix="/api/chat",
    tags=["Chat"]
)


@router.post(
    "/",
    response_model=ChatResponse
)
def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        return generate_answer(
            db=db,
            user_id=current_user.id,
            question=request.question,
            conversation_id=request.conversation_id
        )

    except ValueError:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )
