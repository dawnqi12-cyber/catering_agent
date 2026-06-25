from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.app import models  # noqa: F401 - register SQLAlchemy models before create_all
from backend.app.api.routes_agent import router as agent_router
from backend.app.api.routes_dashboard import router as dashboard_router
from backend.app.api.routes_plans import router as plans_router
from backend.app.api.routes_tasks import router as tasks_router
from backend.app.core.config import settings
from backend.app.core.database import Base, SessionLocal, engine
from backend.app.db.mock_data import seed_mock_data


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_mock_data(db)
    yield


app = FastAPI(title=settings.app_name, lifespan=lifespan)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


@app.get("/api/health")
def api_health_check() -> dict[str, str]:
    return {"status": "ok", "service": settings.app_name}


app.include_router(dashboard_router, prefix="/api/dashboard", tags=["dashboard"])
app.include_router(agent_router, prefix="/api/agent", tags=["agent"])
app.include_router(plans_router, prefix="/api", tags=["plans"])
app.include_router(tasks_router, prefix="/api/tasks", tags=["tasks"])
