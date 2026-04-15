from datetime import datetime

from sqlalchemy.orm import Session

from app.models.entities import Candidate, Experience, Resume, Skill


def ingest_candidates(db: Session, source_name: str, candidates: list[dict]) -> int:
    ingested = 0
    for payload in candidates:
        email = payload.get("email")
        existing = db.query(Candidate).filter(Candidate.email == email).first() if email else None
        if existing:
            existing.last_updated = datetime.utcnow()
            continue

        candidate = Candidate(
            name=payload["name"],
            email=email,
            location=payload.get("location", "Unknown"),
            years_experience=payload.get("years_experience", 0),
            education=payload.get("education", ""),
            role_title=payload.get("role_title", ""),
        )
        db.add(candidate)
        db.flush()

        for skill in payload.get("skills", []):
            db.add(Skill(candidate_id=candidate.id, name=skill))

        db.add(
            Experience(
                candidate_id=candidate.id,
                company=payload.get("last_company", source_name),
                title=payload.get("role_title", ""),
                summary=payload.get("experience_summary", ""),
                years=payload.get("years_experience", 0),
            )
        )
        db.add(
            Resume(
                candidate_id=candidate.id,
                file_name=f"{source_name}-mock.json",
                raw_text=payload.get("experience_summary", ""),
                extracted_skills=",".join(payload.get("skills", [])),
                extracted_education=payload.get("education", ""),
            )
        )
        ingested += 1

    db.commit()
    return ingested
