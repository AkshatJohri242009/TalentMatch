from typing import Dict

from app.models.entities import Candidate


def score_candidate(candidate: Candidate, job: Dict[str, object]) -> Dict[str, object]:
    candidate_skills = {s.name.lower() for s in candidate.skills}
    required_skills = {s.lower() for s in job.get("required_skills", [])}

    overlap = sorted(candidate_skills.intersection(required_skills))
    skill_score = (len(overlap) / max(len(required_skills), 1)) * 100

    min_exp = float(job.get("min_experience", 0))
    exp_score = min(candidate.years_experience / max(min_exp, 1), 1) * 100 if min_exp > 0 else 100

    role_title = (candidate.role_title or "").lower()
    job_title = (job.get("title") or "").lower()
    role_match = bool(role_title and job_title and (role_title in job_title or job_title in role_title))
    role_score = 100 if role_match else 60

    education = (candidate.education or "").lower()
    edu_required = (job.get("education_level") or "").lower()
    edu_score = 100 if not edu_required or edu_required in education else 50

    total = (skill_score * 0.4) + (exp_score * 0.3) + (role_score * 0.2) + (edu_score * 0.1)
    explanation = (
        f"Skills overlap: {len(overlap)}/{max(len(required_skills), 1)}, "
        f"experience fit: {exp_score:.1f}%, role fit: {role_score:.1f}%, education fit: {edu_score:.1f}%."
    )
    return {
        "match_percentage": round(total, 2),
        "explanation": explanation,
        "skill_overlap": overlap,
    }
