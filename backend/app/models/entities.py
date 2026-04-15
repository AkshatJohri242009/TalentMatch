from datetime import datetime

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    email = Column(String(200), unique=True, index=True)
    location = Column(String(150), default="Unknown")
    years_experience = Column(Float, default=0)
    education = Column(String(200), default="")
    role_title = Column(String(150), default="")
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    resume = relationship("Resume", back_populates="candidate", uselist=False, cascade="all, delete-orphan")
    skills = relationship("Skill", back_populates="candidate", cascade="all, delete-orphan")
    experiences = relationship("Experience", back_populates="candidate", cascade="all, delete-orphan")


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    file_name = Column(String(255), nullable=False)
    raw_text = Column(Text, default="")
    extracted_skills = Column(Text, default="")
    extracted_education = Column(Text, default="")

    candidate = relationship("Candidate", back_populates="resume")


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    name = Column(String(100), index=True, nullable=False)

    candidate = relationship("Candidate", back_populates="skills")


class Experience(Base):
    __tablename__ = "experiences"

    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    company = Column(String(150), default="")
    title = Column(String(150), default="")
    summary = Column(Text, default="")
    years = Column(Float, default=0)

    candidate = relationship("Candidate", back_populates="experiences")


class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(Text, default="")
    min_experience = Column(Float, default=0)
    education_level = Column(String(200), default="")
