from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
def health_check(): 
    return {
        "status": "healthy",
        "application": "Documind",
        "message": "Backend is running"
    }