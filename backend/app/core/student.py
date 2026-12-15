from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from sqlalchemy import Column, Float, ForeignKey, Integer, JSON, String
from app.core.database import Base


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    qualification = Column(String(120), default="BCA / B.Tech")
    budget = Column(Float, default=150000.0)
    interests = Column(JSON, default=list)
    skills = Column(JSON, default=list)
    career_goal = Column(String(160), default="")
    career_interests = Column(JSON, default=list)
    attendance_pct = Column(Float, default=85.0)
    assignments_completed = Column(Integer, default=8)
    assignments_total = Column(Integer, default=10)
    subject_scores = Column(JSON, default=dict)
    learning_progress = Column(JSON, default=dict)


class ProfileUpdateSchema(BaseModel):
    qualification: Optional[str] = None
    budget: Optional[float] = None
    interests: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    career_goal: Optional[str] = None
    career_interests: Optional[List[str]] = None
    attendance_pct: Optional[float] = None
    assignments_completed: Optional[int] = None
    assignments_total: Optional[int] = None
    subject_scores: Optional[Dict[str, float]] = None
    learning_progress: Optional[Dict[str, Any]] = None


class CareerRoadmapGenerateSchema(BaseModel):
    target_role: str


class CareerRoadmapProgressSchema(BaseModel):
    completed_topic_ids: List[str] = Field(default_factory=list)
    completed_project_ids: List[str] = Field(default_factory=list)
