from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.document import DocumentModel
from app.schemas.document import DocumentCreate, DocumentResponse, DocumentUpdate

router = APIRouter(prefix="/documents", tags=["Documents"])

@router.post(
    "/", 
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_document(document: DocumentCreate, db: Session = Depends(get_db)):  # noqa: B008

    new_doc = DocumentModel(
        title=document.title,
        filename=document.filename,
        description=document.description
    )

    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)

    return new_doc

@router.get("/", response_model=list[DocumentResponse])
def get_documents(
    search: Optional[str] = None,  # noqa: UP045
    limit: Optional[int] = Query(None, gt=0),  # noqa: UP045
    db: Session = Depends(get_db)  # noqa: B008
):
    query = db.query(DocumentModel)

    if search:
        search_filter = f"%{search}%"
        query = query.filter(
            (DocumentModel.title.ilike(search_filter)) |
            (DocumentModel.description.ilike(search_filter))
        )

    if limit is not None: 
        query = query.limit(limit)

    return query.all()

@router.get("/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int, db: Session = Depends(get_db)):  # noqa: B008

    document = db.query(DocumentModel).filter(DocumentModel.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return document

@router.put("/{document_id}", response_model=DocumentResponse)
def update_document(document_id: int, updated_document: DocumentUpdate, db: Session = Depends(get_db)):  # noqa: B008

    document = db.query(DocumentModel).filter(DocumentModel.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    document.title = updated_document.title
    document.filename = updated_document.filename
    document.description = updated_document.description

    db.commit()
    db.refresh(document)
    return document

@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, db: Session = Depends(get_db)):  # noqa: B008

    document = db.query(DocumentModel).filter(DocumentModel.id == document_id).first()

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    db.delete(document)
    db.commit()