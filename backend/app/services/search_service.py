from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.models.entities import Candidate, Skill
from app.services.embedding_service import EmbeddingStore


def keyword_and_filter_search(db: Session, payload: dict):
    query = db.query(Candidate).options(joinedload(Candidate.skills), joinedload(Candidate.experiences))

    if payload.get("keyword"):
        kw = f"%{payload['keyword']}%"
        query = query.filter(or_(Candidate.name.ilike(kw), Candidate.role_title.ilike(kw), Candidate.education.ilike(kw)))

    if payload.get("location"):
        query = query.filter(Candidate.location.ilike(f"%{payload['location']}%"))

    if payload.get("min_experience") is not None:
        query = query.filter(Candidate.years_experience >= payload["min_experience"])

    if payload.get("skills"):
        normalized = [s.strip().lower() for s in payload["skills"] if s.strip()]
        if normalized:
            query = query.join(Skill).filter(func.lower(Skill.name).in_(normalized))

    return query.distinct().limit(payload.get("top_k", 10)).all()


def semantic_search(db: Session, embedding_store: EmbeddingStore, query_text: str, top_k: int = 10):
    ranked = embedding_store.search(query_text, top_k=top_k)
    ids = [cid for cid, _ in ranked]
    if not ids:
        return []
    candidates = (
        db.query(Candidate)
        .options(joinedload(Candidate.skills), joinedload(Candidate.experiences))
        .filter(Candidate.id.in_(ids))
        .all()
    )
    score_map = {cid: score for cid, score in ranked}
    candidates.sort(key=lambda c: score_map.get(c.id, -1), reverse=True)
    return candidates
