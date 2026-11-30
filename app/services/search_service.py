import uuid
from typing import Optional

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.models.chunk import DocumentChunkModel
from app.models.document import DocumentModel
from app.services.embedding import EmbeddingService


class RetrievedChunk(BaseModel):  
    chunk_id: str
    document_id: str
    document_title: str
    chunk_index: int
    content: str
    similarity_score: float


class SearchService:  
    @staticmethod
    def search_chunks(
        db: Session,
        query: str,
        limit: int = 5,
        document_ids: Optional[list[uuid.UUID]] = None,
        min_similarity: Optional[float] = None,
    ) -> list[RetrievedChunk]:
        query_vector = EmbeddingService.generate_embedding(query)
        distance_expr = DocumentChunkModel.embedding.cosine_distance(query_vector)

        db_query = (
            db.query(
                DocumentChunkModel,
                DocumentModel.title.label("document_title"),
                distance_expr.label("distance"),
            )
            .join(DocumentModel, DocumentChunkModel.document_id == DocumentModel.id)
            .filter(DocumentChunkModel.embedding.is_not(None))
        )

        if document_ids:
            db_query = db_query.filter(DocumentChunkModel.document_id.in_(document_ids))

        if min_similarity is not None:
            max_distance = 1.0 - min_similarity
            db_query = db_query.filter(distance_expr <= max_distance)

        results = (
            db_query.order_by(distance_expr.asc())
            .limit(limit)
            .all()
        )

        formatted_results: list[RetrievedChunk] = []
        for chunk, doc_title, distance in results:
            similarity_score = max(0.0, min(1.0, float(1.0 - distance)))

            formatted_results.append(
                RetrievedChunk(
                    chunk_id=str(chunk.id),
                    document_id=str(chunk.document_id),
                    document_title=doc_title,
                    chunk_index=chunk.chunk_index,
                    content=str(chunk.content),
                    similarity_score=round(similarity_score, 4),
                )
            )

        return formatted_results