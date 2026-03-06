from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from gdg_app.config import settings
from gdg_app.database import create_tables
from gdg_app.routers import calendar, documents, health, repository
from gdg_app.services.template_creator import ensure_templates_exist


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    settings.GENERATED_DOCS_DIR.mkdir(parents=True, exist_ok=True)
    create_tables()
    ensure_templates_exist()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(documents.router)
app.include_router(repository.router)
app.include_router(calendar.router)
