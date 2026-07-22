from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from api.legacy import router as legacy_router
from api.chat import router as chat_router
from api.dashboard import router as dashboard_router
from api.documents import router as documents_router
from api.graph import router as graph_router

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"

app = FastAPI(
    title="Unified Asset & Operations Brain",
    description="AI-powered Industrial Knowledge Intelligence Platform",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(legacy_router)
app.include_router(documents_router)
app.include_router(chat_router)
app.include_router(graph_router)
app.include_router(dashboard_router)


@app.get("/health")
def health():
    return {"status": "healthy", "service": "Unified Asset & Operations Brain"}


@app.get("/")
def serve_frontend():
    index = FRONTEND_DIR / "index.html"
    if index.exists():
        return FileResponse(index)
    return {"message": "Unified Asset & Operations Brain API", "status": "running"}


if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")
