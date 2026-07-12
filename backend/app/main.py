"""AI Product Strategy Intelligence Platform — API entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import feedback, health
from app.core.config import get_settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    if get_settings().auto_create_tables:
        # Dev convenience; production would use Alembic migrations.
        from app.db.session import get_engine
        from app.models import Base

        Base.metadata.create_all(get_engine())
    yield


app = FastAPI(
    title="AI Product Strategy Intelligence Platform",
    description=(
        "Product intelligence system: customer signals → AI theme analysis → "
        "product opportunities → RICE/WSJF prioritization."
    ),
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js dev server (Milestone 4)
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(feedback.router)
