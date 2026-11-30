from fastapi import HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.models.chunk import DocumentChunkModel
from app.models.document import DocumentModel
from app.services.chunker import TextChunkerService
from app.services.embedding import EmbeddingService
from app.services.parser import DocumentParserService


class DocumentPipelineService:
    @staticmethod
    async def process_document_upload(
        file: UploadFile,
        title: str,
        description: str | None,
        db: Session
    ) -> DocumentModel:

        filename = file.filename or "unknow_file"
        new_doc = DocumentModel(
            title=title,
            filename=filename,
            description=description,
            status="PENDING"
        )
        db.add(new_doc)
        db.commit()
        db.refresh(new_doc)

        try:
            raw_text = await DocumentParserService.parse_pdf(file)

            if not raw_text.strip():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="The uploaded file contains no extractable text."
                )

            text_chunks = TextChunkerService.chunk_text(raw_text)

            if not text_chunks:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Failed to generate text chunks from the document."
                )

            embeddings = EmbeddingService.generate_embeddings_batch(text_chunks)

            for index, (chunk_content, vector) in enumerate(zip(text_chunks, embeddings, strict=False)):
                chunk_model = DocumentChunkModel(
                    document_id=new_doc.id,
                    chunk_index=index,
                    content=chunk_content,
                    embedding=vector
                )
                db.add(chunk_model)

            new_doc.status = "COMPLETED"
            db.commit()
            db.refresh(new_doc)

            return new_doc

        except Exception as e:
            new_doc.status = "FAILED"
            db.commit()

            if isinstance(e, HTTPException):
                raise 
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Document processing pipeline failed: {e!s}"
            )