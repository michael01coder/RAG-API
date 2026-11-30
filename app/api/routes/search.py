import uuid
from typing import Optional

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.search_service import (
    RetrievedChunk,
    SearchService,
)

router = APIRouter(prefix="/search", tags=["Semantic Search"])


class SearchRequest(BaseModel):
    query: str = Field(..., min_length=2, description="The natural language search query")
    limit: int = Field(5, ge=1, le=20, description="Number of top matching chunks to return")
    document_ids: Optional[list[uuid.UUID]] = Field(
        None,
        description="Optional list of document UUIDs to restrict search results",
    )
    min_similarity: Optional[float] = Field(
        None,
        ge=0.0,
        le=1.0,
        description="Optional minimum cosine similarity score (0.0 to 1.0)",
    )


class SearchResultItem(RetrievedChunk):  
    class Config:
        from_attributes = True


@router.post("/", response_model=list[SearchResultItem], status_code=status.HTTP_200_OK)
def semantic_search(search_payload: SearchRequest, db: Session = Depends(get_db)):
    return SearchService.search_chunks(  
        db=db,
        query=search_payload.query,
        limit=search_payload.limit,
        document_ids=search_payload.document_ids,
        min_similarity=search_payload.min_similarity,
    )