import json
import os
import random

from app.core.config import settings


FIRST_NAMES = ["Ava", "Noah", "Liam", "Emma", "Mia", "Arjun", "Isha", "Riya", "Kabir", "Zara"]
LAST_NAMES = ["Sharma", "Patel", "Khan", "Singh", "Verma", "Gupta", "Miller", "Chen", "Brown", "Davis"]
SKILLS = [
    "Python",
    "FastAPI",
    "React",
    "TypeScript",
    "PostgreSQL",
    "Docker",
    "AWS",
    "NLP",
    "Machine Learning",
    "SQL",
    "Kubernetes",
]
ROLES = ["Backend Engineer", "Full Stack Engineer", "Data Engineer", "ML Engineer", "Frontend Engineer"]
LOCATIONS = ["Bengaluru", "Mumbai", "Delhi", "Pune", "Hyderabad", "Remote"]
EDU = ["Bachelor's in CS", "Master's in AI", "Bachelor's in IT", "Master's in Data Science"]


def generate_mock_candidates(count: int = 60):
    os.makedirs("app/data", exist_ok=True)
    payload = []
    for i in range(count):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        skills = random.sample(SKILLS, k=random.randint(4, 7))
        years = round(random.uniform(1.0, 10.0), 1)
        role = random.choice(ROLES)
        location = random.choice(LOCATIONS)
        record = {
            "name": f"{first} {last}",
            "email": f"{first.lower()}.{last.lower()}{i}@example.com",
            "location": location,
            "years_experience": years,
            "education": random.choice(EDU),
            "role_title": role,
            "skills": skills,
            "last_company": "TalentMatch Labs",
            "experience_summary": f"{years} years building scalable systems as a {role}.",
        }
        payload.append(record)

    with open(settings.mock_candidates_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    return payload


def load_or_generate_mock_candidates():
    if os.path.exists(settings.mock_candidates_path):
        with open(settings.mock_candidates_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if len(data) >= 50:
            return data
    return generate_mock_candidates(60)
