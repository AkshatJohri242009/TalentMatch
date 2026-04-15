from datetime import datetime
from uuid import uuid4

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.core.database import get_db
from app.models.entities import Candidate, Experience, Resume, Skill
from app.schemas import MatchRequest, MatchResponse, SearchQuery
from app.services.embedding_service import EmbeddingStore
from app.services.ingestion_service import ingest_candidates
from app.services.matching_engine import score_candidate
from app.services.mock_data import load_or_generate_mock_candidates
from app.services.resume_parser import parse_resume
from app.services.search_service import keyword_and_filter_search, semantic_search

router = APIRouter()
embedding_store = EmbeddingStore()


def _to_result(candidate: Candidate):
    return {
        "candidate_id": candidate.id,
        "candidate_name": candidate.name,
        "skills": [s.name for s in candidate.skills],
        "years_experience": candidate.years_experience,
        "location": candidate.location,
        "experience_summary": candidate.experiences[0].summary if candidate.experiences else "",
        "last_updated": candidate.last_updated,
    }


@router.post("/upload-resume")
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    allowed_extensions = (".pdf", ".doc", ".docx", ".txt")
    safe_file_name = file.filename or f"uploaded-{uuid4().hex}.txt"
    if not safe_file_name.lower().endswith(allowed_extensions):
        raise HTTPException(status_code=400, detail="Unsupported file type. Upload PDF, DOCX, DOC, or TXT.")
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    parsed = parse_resume(safe_file_name, content)
    name = safe_file_name.rsplit(".", 1)[0].replace("_", " ").title()
    unique_email = f"{name.lower().replace(' ', '.')}.{uuid4().hex[:8]}@uploaded.local"
    candidate = Candidate(
        name=name,
        email=unique_email,
        location="Unknown",
        years_experience=parsed["years_experience"],
        education=parsed["education"],
        role_title="Candidate",
        last_updated=datetime.utcnow(),
    )
    db.add(candidate)
    db.flush()

    db.add(
        Resume(
            candidate_id=candidate.id,
            file_name=safe_file_name,
            raw_text=parsed["raw_text"],
            extracted_skills=",".join(parsed["skills"]),
            extracted_education=parsed["education"],
        )
    )
    for skill in parsed["skills"]:
        db.add(Skill(candidate_id=candidate.id, name=skill))
    db.add(
        Experience(
            candidate_id=candidate.id,
            company="Uploaded Resume",
            title="Candidate",
            summary=parsed["raw_text"][:250],
            years=parsed["years_experience"],
        )
    )
    db.commit()
    db.refresh(candidate)
    embedding_store.upsert(candidate.id, parsed["raw_text"])
    return {"message": "Resume uploaded", "candidate_id": candidate.id}


@router.post("/search")
def search_candidates(payload: SearchQuery, db: Session = Depends(get_db)):
    top_k = min(max(payload.top_k, 1), settings.max_top_k)
    if payload.semantic_query:
        candidates = semantic_search(db, embedding_store, payload.semantic_query, top_k)
    else:
        body = payload.model_dump()
        body["top_k"] = top_k
        candidates = keyword_and_filter_search(db, body)
    return {"results": [_to_result(c) for c in candidates]}


@router.post("/match", response_model=MatchResponse)
def match_candidate(payload: MatchRequest, db: Session = Depends(get_db)):
    candidate = (
        db.query(Candidate)
        .options(joinedload(Candidate.skills), joinedload(Candidate.experiences))
        .filter(Candidate.id == payload.candidate_id)
        .first()
    )
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    result = score_candidate(candidate, payload.job.model_dump())
    return MatchResponse(
        candidate_id=candidate.id,
        candidate_name=candidate.name,
        match_percentage=result["match_percentage"],
        explanation=result["explanation"],
        skill_overlap=result["skill_overlap"],
        experience_summary=candidate.experiences[0].summary if candidate.experiences else "",
        last_updated=candidate.last_updated,
    )


@router.post("/sync-ats")
def sync_ats(db: Session = Depends(get_db)):
    candidates = load_or_generate_mock_candidates()
    count = ingest_candidates(db, "ats", candidates[:35])
    for c in db.query(Candidate).options(joinedload(Candidate.skills)).all():
        blob = f"{c.name} {c.role_title} {c.education} {' '.join(s.name for s in c.skills)}"
        embedding_store.upsert(c.id, blob)
    return {"message": "ATS sync complete", "ingested": count, "sources": ["Zoho", "Greenhouse", "Lever"]}


@router.post("/ingest-email")
def ingest_email(db: Session = Depends(get_db)):
    candidates = load_or_generate_mock_candidates()
    count = ingest_candidates(db, "gmail", candidates[35:])
    return {
        "message": "Email ingestion complete",
        "ingested": count,
        "nudge_status": "Mock nudges sent for stale profiles",
    }


@router.post("/reprocess-resumes")
def reprocess_resumes(db: Session = Depends(get_db)):
    candidates = (
        db.query(Candidate)
        .options(joinedload(Candidate.resume), joinedload(Candidate.skills), joinedload(Candidate.experiences))
        .all()
    )
    reprocessed = 0
    for candidate in candidates:
        text_parts = [
            candidate.name or "",
            candidate.role_title or "",
            candidate.education or "",
            " ".join(s.name for s in candidate.skills),
            candidate.resume.raw_text if candidate.resume else "",
        ]
        embedding_store.upsert(candidate.id, " ".join(text_parts))
        candidate.last_updated = datetime.utcnow()
        reprocessed += 1
    db.commit()
    return {"message": "Resume reprocessing complete", "reprocessed": reprocessed}
