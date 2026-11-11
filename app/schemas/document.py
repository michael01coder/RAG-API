from pydantic import BaseModel


class DocumentCreate(BaseModel):
    title: str
    filename: str
    description: str | None = None

class DocumentResponse(BaseModel):
    id: int
    title: str
    filename: str
    description: str | None = None

class DocumentUpdate(BaseModel):
    title: str
    filename: str
    description: str | None = None