
from pathlib import Path
from urllib.parse import urlparse
import logging
import time

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.api.dependencies import get_current_user
from app.core.config import settings
from app.models.user import User
from app.models.document import Document
from app.schemas.url import URLRequest
from app.schemas.document import DocumentResponse
from app.services.url_service import extract_url_text
from app.rag.indexing import index_document


router = APIRouter(
    prefix="/api/urls",
    tags=["URL Ingestion"]
)


@router.post(
    "/ingest",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def ingest_url(
    request: URLRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    start = time.perf_counter()
    url = str(request.url)

    try:
        logging.info("URL ingestion started")

        extracted_text = extract_url_text(url)
        logging.info(
            "Text extraction completed in %.2f seconds. Characters: %d",
            time.perf_counter() - start,
            len(extracted_text)
        )

        if not extracted_text.strip():
            raise ValueError("No readable content found on website")

        parsed_url = urlparse(url)

        filename = (
            parsed_url.netloc + parsed_url.path
        ).strip("/")[:255] or parsed_url.netloc

        document = Document(
            user_id=current_user.id,
            filename=filename,
            file_path=url,
            file_type=".url",
            status="extracted",
            extracted_text=extracted_text
        )

        db.add(document)
        db.commit()
        db.refresh(document)

        logging.info(
            "Database save completed in %.2f seconds",
            time.perf_counter() - start
        )

        try:
            index_document(
                user_id=current_user.id,
                document_id=document.id,
                text=extracted_text
            )

            logging.info(
                "FAISS indexing completed in %.2f seconds",
                time.perf_counter() - start
            )

            document.status = "indexed"
            db.commit()
            db.refresh(document)

        except Exception:
            logging.exception(
                "URL indexing failed for document %s",
                document.id
            )

            document.status = "indexing_failed"
            db.commit()
            db.refresh(document)

        logging.info(
            "URL ingestion finished in %.2f seconds",
            time.perf_counter() - start
        )

        return document

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        logging.exception("URL ingestion failed")

        raise HTTPException(
            status_code=422,
            detail="Could not process the supplied URL"
        )