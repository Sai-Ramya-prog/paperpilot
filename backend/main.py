import sys
import os

# ── Add backend to path ───────────────────────────────────────────────────────
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from api.chat_routes import router as chat_router
from api.upload_routes import router as upload_router
from retrieval.qdrant_client import get_collection_stats


# ── Lifespan ──────────────────────────────────────────────────────────────────

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Runs on startup and shutdown.
    Startup  → print collection stats
    Shutdown → cleanup if needed
    """
    # Startup
    print("\n🚀 PaperPilot API Starting...")
    print("=" * 50)

    stats = get_collection_stats()
    print(f"  📦 Qdrant Collection : {stats['collection']}")
    print(f"  📊 Total Chunks        : {stats['total_chunks']}")

    if stats["total_chunks"] == 0:
        print("\n  ⚠️  Knowledge base is empty!")
        print("  ℹ️  Run: python scripts/ingest_papers.py")

    print("\n✅ PaperPilot API Ready!\n")

    yield

    # Shutdown
    print("\n🛑 PaperPilot API Shutting down...")


# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    title       = "PaperPilot API",
    description = "Research guidance assistant for ML beginners using RAG",
    version     = "1.0.0",
    lifespan    = lifespan
)


# ── CORS ──────────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["http://localhost:5173","https://paperpilot.vercel.app","https://paperpilot-fawn.vercel.app"],  # React dev server
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"]
)


# ── Routers ───────────────────────────────────────────────────────────────────

app.include_router(chat_router)
app.include_router(upload_router)


# ── Health Check ──────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "app"    : "PaperPilot",
        "status" : "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health():
    """
    Health check endpoint.
    Returns ChromaDB stats.
    """
    stats = get_collection_stats()
    return {
        "status"      : "healthy",
        "qdrant"    : stats,
    }


# ── Run ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host    = "0.0.0.0",
        port    = 8000,
        reload  = True
    )