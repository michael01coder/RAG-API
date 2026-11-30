from fastapi import FastAPI

from app.api.routes import ask, documents, health, search
from app.db.database import Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Documind API",
    description="AI-powered Document Assistant",
    version="1.0.0"
)

app.include_router(health.router)
app.include_router(documents.router)
app.include_router(search.router)
app.include_router(ask.router)