import logging
from contextlib import asynccontextmanager
from uuid import UUID

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import get_settings
from routers.chat import router as chat_router
from routers.content import router as content_router
from routers.learning_path import router as learning_path_router
from routers.playlist import router as playlist_router
from routers.profile import router as profile_router
from routers.voice import router as voice_router
from services.embedding_service import get_embedding_service
from services.ollama_service import ollama_service
from services.vector_service import vector_service

logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_embedding_service().initialize()
    await vector_service.initialize()
    await ollama_service.ensure_model()
    yield


app = FastAPI(title="Personal AI Content Curator", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(chat_router, prefix="/api")
app.include_router(content_router, prefix="/api")
app.include_router(playlist_router, prefix="/api")
app.include_router(learning_path_router, prefix="/api")
app.include_router(profile_router, prefix="/api")
app.include_router(voice_router, prefix="/api")


@app.get("/health")
async def health():
    return {"status": "ok", "ollama_model": settings.OLLAMA_MODEL, "qdrant": settings.QDRANT_HOST}


@app.middleware("http")
async def validate_session_id(request: Request, call_next):
    sid = request.path_params.get("session_id") if request.path_params else None
    if sid:
        try:
            UUID(sid)
        except Exception:
            return JSONResponse(status_code=422, content={"detail": "Invalid session_id UUID"})
    return await call_next(request)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled error: %s", exc)
    return JSONResponse(status_code=500, content={"error": "Internal server error"})


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(status_code=422, content={"error": "Validation error", "detail": exc.errors()})
