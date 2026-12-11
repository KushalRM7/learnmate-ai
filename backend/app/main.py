"""LEARNMATE AI FastAPI Application Entrypoint."""

from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import Base, engine
from app.routers import analytics, assessments, lessons, materials, speech, students
from app.services.llm_provider import llm_provider


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    settings.upload_path.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(
    title="LEARNMATE AI API",
    description="Multilingual, Voice-First, Visual AI Personal Learning Platform — LEARN WITHOUT FEAR.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(students.router)
app.include_router(materials.router)
app.include_router(lessons.router)
app.include_router(assessments.router)
app.include_router(analytics.router)
app.include_router(speech.router)


@app.get("/api/health")
def health_check():
    return {
        "status": "ok",
        "app_name": settings.app_name,
        "tagline": "LEARN WITHOUT FEAR.",
        "ai_provider": llm_provider.provider_name,
        "is_fallback_ai": not llm_provider.is_live_gemini,
        "database_backend": "sqlite" if settings.database_url.startswith("sqlite") else "postgresql",
    }


def _resolve_static_dir() -> Path | None:
    candidates = []
    if settings.static_dir:
        candidates.append(Path(settings.static_dir))
    candidates.append(Path(__file__).resolve().parent.parent / "static")
    candidates.append(Path(__file__).resolve().parent.parent.parent / "frontend" / "dist")
    for cand in candidates:
        if cand.exists() and (cand / "index.html").exists():
            return cand
    return None


_static_dir = _resolve_static_dir()
if _static_dir is not None:
    assets_dir = _static_dir / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(status_code=404, detail="API endpoint not found")
        resolved_root = _static_dir.resolve()
        target = (_static_dir / full_path).resolve()
        if full_path and target.is_relative_to(resolved_root) and target.is_file():
            return FileResponse(str(target))
        return FileResponse(str(_static_dir / "index.html"))
