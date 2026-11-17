from app.db.database import Base
from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.orm import relationship


class DocumentModel(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(255), nullable=False)
    filename = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    chunks = relationship("DocumentChunkModel", back_populates="document", cascade="all, delete-orphan")