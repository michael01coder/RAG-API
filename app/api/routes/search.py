import uuid
from typing import Optional

from fastapi import APIRouter, Depends, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.chunk import DocumentChunkModel
from app.models.document import DocumentModel
from app.services.embedding import EmbeddingService

router = APIRouter(prefix="/search", tags=["Semantic Search"])

class SearchRequest(BaseModel):
    query: str = Field(..., min_length=2, description="The natural language search query")
    limit: int = Field(5, gt=1, le=20, description="Number of top matching chunks to return")
    document_ids: Optional[list[uuid.UUID]] = Field(  # noqa: UP045
        None,
        description="Optional list of document UUIDs to restrict search results",
    )
    min_similarity: Optional[float] = Field(  # noqa: UP045
        None,
        ge=0.0,
        le=1.0,
        description="Optional minimum cosine similarity score (0.0 to 1.0)",
    )

class SearchResultItem(BaseModel):
    chunk_id: str
    document_id: str
    document_title: str
    chunk_index: int
    content: str
    similarity_score: float

    class Config:
        from_attributes = True

@router.post("/", response_model=list[SearchResultItem], status_code=status.HTTP_200_OK)
def semantic_search(search_payload: SearchRequest, db: Session = Depends(get_db)):  # noqa: B008
    # ggenerate a vector embedding for the incoming search query string
    query_vector = EmbeddingService.generate_embedding(search_payload.query)

    results =(
        db.query(
            DocumentChunkModel,
            DocumentModel.title.label("document_title"),
            # calculate cosine distance using pgvector operator
            DocumentChunkModel.embedding.cosine_distance(query_vector).label("distance")
        )
        .join(DocumentModel, DocumentChunkModel.document_id == DocumentModel.id)
        .order_by(DocumentChunkModel.embedding.cosine_distance(query_vector))
        .limit(search_payload.limit)
        .all()
    )

    formatted_results = []
    for chunk, doc_title, distance in results:
        similarity_score = max(0.0, float(1.0 - distance))

        formatted_results.append(
            SearchResultItem(
                chunk_id=str(chunk.id),
                document_id=str(chunk.document_id),
                document_title=doc_title,
                chunk_index=chunk.chunk_index,
                content=str(chunk.content),
                similarity_score=round(similarity_score, 4),
            )
        )

    return formatted_results