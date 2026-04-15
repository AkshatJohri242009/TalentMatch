from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.core.config import settings
from app.core.database import Base, engine
from app.services.mock_data import load_or_generate_mock_candidates

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    load_or_generate_mock_candidates()


@app.get("/health")
def health():
    return {"status": "ok", "service": settings.app_name}


@app.get("/health/details")
def health_details():
    return {
        "status": "ok",
        "service": settings.app_name,
        "database_url": settings.database_url.split("://")[0],
        "cors_origins": settings.cors_origins,
    }


app.include_router(router)
