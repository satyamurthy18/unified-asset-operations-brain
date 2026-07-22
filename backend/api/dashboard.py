from fastapi import APIRouter

from core.knowledge_base import kb

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats")
def stats():
    return kb.get_stats()


@router.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "Unified Asset & Operations Brain",
        "documents": len(kb.documents),
    }
