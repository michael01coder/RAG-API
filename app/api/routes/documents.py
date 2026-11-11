from fastapi import APIRouter, HTTPException, status

from app.schemas.document import DocumentCreate, DocumentResponse, DocumentUpdate

router = APIRouter()

documents = []

@router.post(
    "/documents", 
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def create_document(document: DocumentCreate):

    new_document = {
        "id": max(
            (doc["id"] for doc in documents),
            default=0
        ) + 1,
        "title": document.title,
        "filename": document.filename,
        "description": document.description
    }

    documents.append(new_document)

    return new_document

@router.get("/documents", response_model=list[DocumentResponse])
def get_documents():
    return documents

@router.get("/documents/{document_id}", response_model=DocumentResponse)
def get_document(document_id: int):

    for document in documents:
        if document["id"] == document_id:
            return document

    raise HTTPException(
        status_code=404,
        detail="Document not found"
    )

@router.put("/documents/{document_id}", response_model=DocumentResponse)
def update_document(document_id: int, updated_document: DocumentUpdate):
    for document in documents:
        if document["id"] == document_id:

            document["title"] = updated_document.title
            document["filename"] = updated_document.filename
            document["description"] = updated_document.description

            return document

    raise HTTPException(
        status_code=404,
        detail="Document not found"
    )

@router.delete("/documents/{document_id}")
def delete_document(document_id: int):

    for index, document in enumerate(documents):
        if document["id"] == document_id:

            documents.pop(index)

            return {
                "message": "Document deleted successfully"
            }

    raise HTTPException(
        status_code=404,
        detail="Document not found"
    )