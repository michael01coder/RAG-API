import uuid

from app.db.database import Base
from sqlalchemy import Column, String, DateTime, Integer, text, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship


class DocumentModel(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))
    title = Column(String(255), nullable=False)
    status = Column(String(50), server_default="PENDING", nullable=False)
    filename = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    chunks = relationship("DocumentChunkModel", back_populates="document", cascade="all, delete-orphan", passive_deletes=True)