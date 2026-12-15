# backend/app/models/interview.py
from datetime import datetime
from typing import Any, Dict, List
from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String
from app.core.database import Base


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_role = Column(String(140), nullable=False)
    interview_type = Column(String(40), default="technical")
    questions = Column(JSON, default=list)
    answers = Column(JSON, default=list)
    score = Column(Float, default=0.0)
    feedback = Column(JSON, default=list)
    recommended_topics = Column(JSON, default=list)
    setup = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)


class InterviewStartSchema(BaseModel):
    target_role: str = ""
    job_category: str = "IT"
    experience_level: str = "Fresher"
    skills: List[str] = Field(default_factory=list)
    interview_type: str = "Role-Specific Interview"
    difficulty: str = "Beginner"
    question_count: int = 5


class InterviewSubmitSchema(BaseModel):
    session_id: int
    answers: List[str]
    answer_modes: List[str] = Field(default_factory=list)
    speech_metrics: List[Dict[str, Any]] = Field(default_factory=list)
