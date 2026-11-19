from uuid import UUID

from pydantic import BaseModel


class DocumentCreate(BaseModel):
    title: str
    description: str | None = None


class DocumentResponse(BaseModel):
    id: UUID 
    title: str
    status: str  
    filename: str
    description: str | None = None

    class Config:
        from_attributes = True


class DocumentUpdate(BaseModel):
    title: str
    filename: str
    description: str | None = None