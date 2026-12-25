
from pathlib import Path
from uuid import uuid4
import logging

from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException,
    status
)
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.config import settings
from app.models.user import User
from app.models.document import Document
from app.schemas.document import DocumentResponse
from app.api.dependencies import get_current_user
from app.services.document_service import (
    extract_text,
    SUPPORTED_EXTENSIONS
)
from app.rag.indexing import (
    index_document,
    delete_document_from_index
)


router = APIRouter(
    prefix="/api/documents",
    tags=["Documents"]
)


@router.post(
    "/upload",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
async def upload_document(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if not filename or extension not in SUPPORTED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format"
        )

    upload_dir = Path(settings.UPLOAD_DIR) / str(current_user.id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    saved_path = upload_dir / f"{uuid4().hex}{extension}"

    max_size = settings.MAX_FILE_SIZE
    total_size = 0

    try:
        with saved_path.open("wb") as destination:
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > max_size:
                    raise HTTPException(
                        status_code=413,
                        detail="File exceeds the 20 MB upload limit"
                    )

                destination.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty"
            )

        extracted_text = extract_text(
            str(saved_path),
            extension
        )

        if not extracted_text.strip():
            raise HTTPException(
                status_code=422,
                detail="No readable text found in the document"
            )

        document = Document(
            user_id=current_user.id,
            filename=filename,
            file_path=str(saved_path),
            file_type=extension,
            status="extracted",
            extracted_text=extracted_text
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        try:
            chunk_count = index_document(
                user_id=current_user.id,
                document_id=document.id,
                text=extracted_text
            )

            document.status = "indexed"
            db.commit()
            db.refresh(document)

            logging.info(
                "Document %s indexed with %s chunks",
                document.id,
                chunk_count
            )

        except Exception:
            logging.exception(
                "Failed to index document %s",
                document.id
            )

            document.status = "indexing_failed"
            db.commit()
            db.refresh(document)

        return document

    except HTTPException:
        saved_path.unlink(missing_ok=True)
        raise

    except Exception:
        db.rollback()
        saved_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=422,
            detail="Could not process this document"
        )

    finally:
        await file.close()


@router.get(
    "/",
    response_model=list[DocumentResponse]
)
def list_documents(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return (
        db.query(Document)
        .filter(Document.user_id == current_user.id)
        .order_by(Document.created_at.desc())
        .all()
    )


@router.post("/{document_id}/index")
def create_document_index(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.user_id == current_user.id
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if not document.extracted_text:
        raise HTTPException(
            status_code=400,
            detail="Document has no extracted text"
        )

    if document.status == "indexed":
        raise HTTPException(
            status_code=409,
            detail="Document is already indexed"
        )

    try:
        chunk_count = index_document(
            user_id=current_user.id,
            document_id=document.id,
            text=document.extracted_text
        )

        document.status = "indexed"
        db.commit()

        return {
            "message": "Document indexed successfully",
            "document_id": document.id,
            "chunks_created": chunk_count,
            "status": document.status
        }

    except Exception:
        db.rollback()
        logging.exception(
            "Manual indexing failed for document %s",
            document.id
        )

        raise HTTPException(
            status_code=500,
            detail="Document indexing failed"
        )

@router.get(
    "/{document_id}",
    response_model=DocumentResponse
)
def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.user_id == current_user.id
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return document


@router.delete("/{document_id}")
def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    document = (
        db.query(Document)
        .filter(
            Document.id == document_id,
            Document.user_id == current_user.id
        )
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    try:
        delete_document_from_index(
            user_id=current_user.id,
            document_id=document.id
        )

        if document.file_type != ".url":
            Path(document.file_path).unlink(missing_ok=True)

        db.delete(document)
        db.commit()

        return {
            "message": "Document deleted successfully",
            "document_id": document_id
        }

    except Exception:
        db.rollback()
        logging.exception(
            "Document deletion failed: %s",
            document_id
        )

        raise HTTPException(
            status_code=500,
            detail="Could not delete document"
        )
