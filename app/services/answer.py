import os
import uuid
from typing import Optional

import httpx
from dotenv import load_dotenv
from fastapi import HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.services.search_service import RetrievedChunk, SearchService

load_dotenv()

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")  
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2:3b")  


class AnswerResponse(BaseModel):  
    query: str
    model: str
    answer: str
    sources: list[RetrievedChunk]


class AnswerService: 
    @staticmethod
    def _build_context(chunks: list[RetrievedChunk]) -> str: 
        formatted_blocks: list[str] = []
        for idx, chunk in enumerate(chunks, start=1):
            formatted_blocks.append(
                f"[Source {idx}] Document: {chunk.document_title} | Chunk #{chunk.chunk_index} | Similarity: {chunk.similarity_score}\n"
                f"{chunk.content}"
            )
        return "\n\n---\n\n".join(formatted_blocks)

    @staticmethod
    def generate_answer(
        db: Session,
        query: str,
        limit: int = 4,
        document_ids: Optional[list[uuid.UUID]] = None,
        min_similarity: Optional[float] = None,
    ) -> AnswerResponse:
        sources = SearchService.search_chunks(  
            db=db,
            query=query,
            limit=limit,
            document_ids=document_ids,
            min_similarity=min_similarity,
        )

        if not sources:  
            return AnswerResponse(
                query=query,
                model=OLLAMA_MODEL,
                answer="I could not find relevant information in the uploaded documents to answer this question.",
                sources=[],
            )

        context_text = AnswerService._build_context(sources)

        system_prompt = (
            "You are Documind, a strict document-grounded assistant. "
            "Answer the user's question using ONLY the provided sources. "
            "Cite sources inline like [Source 1] or [Source 2]. "
            "If the provided sources do not contain enough information to answer, say so clearly and do not make things up."
        )

        user_prompt = (
            f"Question:\n{query}\n\n"
            f"Sources:\n{context_text}"
        )

        payload = {
            "model": OLLAMA_MODEL,
            "stream": False,
            "options": {
                "temperature": 0.2,  
            },
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        try: 
            with httpx.Client(timeout=120.0) as client:
                response = client.post(f"{OLLAMA_BASE_URL}/api/chat", json=payload)
                response.raise_for_status()
                data = response.json()
        except httpx.ConnectError as e:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Could not connect to Ollama at {OLLAMA_BASE_URL}. Make sure Ollama is running.",
            ) from e
        except httpx.TimeoutException as e:
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail=f"Ollama request timed out while using model '{OLLAMA_MODEL}'.",
            ) from e
        except httpx.HTTPStatusError as e:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Ollama returned an error ({e.response.status_code}): {e.response.text}",
            ) from e

        answer_text = (data.get("message") or {}).get("content", "").strip()
        if not answer_text:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Ollama returned an empty response.",
            )

        return AnswerResponse(
            query=query,
            model=OLLAMA_MODEL,
            answer=answer_text,
            sources=sources,
        )