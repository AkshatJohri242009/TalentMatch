import os
from pathlib import Path
from typing import List

from pydantic import BaseModel


class Settings(BaseModel):
    app_name: str = os.getenv("APP_NAME", "TalentMatch AI")
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./talentmatch.db")
    faiss_index_path: str = os.getenv("FAISS_INDEX_PATH", "app/data/candidate.index")
    faiss_meta_path: str = os.getenv("FAISS_META_PATH", "app/data/candidate_meta.npy")
    vector_store_path: str = os.getenv("VECTOR_STORE_PATH", "app/data/candidate_vectors.npy")
    mock_candidates_path: str = os.getenv("MOCK_CANDIDATES_PATH", "app/data/mock_candidates.json")
    cors_origins: List[str] = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
        if origin.strip()
    ]
    default_top_k: int = int(os.getenv("DEFAULT_TOP_K", "10"))
    max_top_k: int = int(os.getenv("MAX_TOP_K", "50"))

    @property
    def backend_root(self) -> Path:
        return Path(__file__).resolve().parents[2]


settings = Settings()
