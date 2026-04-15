# TalentMatch AI

Production-ready MVP SaaS scaffold for AI-powered candidate matching.

## Stack
- Backend: FastAPI + SQLAlchemy + PostgreSQL
- Vector search: FAISS
- Frontend: React + Vite

## Features
- Resume upload and parsing for PDF/DOCX/DOC/TXT (`/upload-resume`)
- Candidate storage in SQLite (default) or PostgreSQL
- Semantic search using FAISS with NumPy fallback on Windows (`/search`)
- Weighted matching engine (`/match`)
- Mock ATS and email ingestion (`/sync-ats`, `/ingest-email`)
- Resume reprocessing and freshness updates (`/reprocess-resumes`)
- Health endpoints (`/health`, `/health/details`)

## Backend setup
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Default database is local SQLite (`backend/talentmatch.db`) so backend runs immediately.

To use PostgreSQL instead, set:
```bash
set DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/talentmatch
```

Optional backend environment variables:
```bash
set CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
set MAX_TOP_K=50
```

Production server command:
```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Frontend setup
```bash
cd frontend
copy .env.example .env
npm install
npm run dev
```

Frontend reads backend URL from `VITE_API_BASE_URL` (defaults to `http://127.0.0.1:8000`).
