from fastapi import FastAPI

from app.api.routes import documents, health

app = FastAPI(
    title="Documind API",
    description="AI-powered Document Assistant",
    version="1.0.0"
)

app.include_router(health.router)
app.include_router(documents.router)