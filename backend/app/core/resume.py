# backend/app/models/resume.py
from datetime import datetime
from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from app.core.database import Base


class ResumeRecord(Base):
    __tablename__ = "resume_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String(200), nullable=False)
    extracted_text = Column(Text, nullable=False)
    jd_text = Column(Text, default="")
    target_role = Column(String(120), default="")
    file_type = Column(String(12), default="")
    file_size_bytes = Column(Integer, default=0)
    parsed_data = Column(JSON, default=dict)
    ats_report = Column(JSON, default=dict)
    extraction_status = Column(String(30), default="complete")
    ats_score = Column(Float, default=0.0)
    matched_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    feedback = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)


class ResumeAnalyzeSchema(BaseModel):
    resume_text: str = Field(max_length=10 * 1024 * 1024)
    jd_text: str = Field(default="", max_length=30000)
    target_role: str = ""


class ResumeImproveSchema(BaseModel):
    resume_id: int
    allow_external_processing: bool = False


class ResumeCompareSchema(BaseModel):
    previous_resume_id: int
    current_resume_id: int
