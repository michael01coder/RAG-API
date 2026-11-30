import uuid
from typing import Optional

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.answer import AnswerResponse, AnswerService

router = APIRouter(prefix="/ask", tags=["RAG Question Answering"])


class AskRequest(BaseModel):  
    query: str = Field(..., min_length=2, description="The question to answer from ingested documents")
    limit: int = Field(4, ge=1, le=20, description="Number of top matching chunks to pass as context")
    document_ids: Optional[list[uuid.UUID]] = Field(
        None,
        description="Optional list of document UUIDs to restrict answer sources",
    )
    min_similarity: Optional[float] = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Optional minimum cosine similarity score (0.0 to 1.0)",
    )


@router.post("/", response_model=AnswerResponse, status_code=status.HTTP_200_OK)
def ask_question(ask_payload: AskRequest, db: Session = Depends(get_db)):
    return AnswerService.generate_answer(  
        db=db,
        query=ask_payload.query,
        limit=ask_payload.limit,
        document_ids=ask_payload.document_ids,
        min_similarity=ask_payload.min_similarity,
    )