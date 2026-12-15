from datetime import datetime
from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import relationship
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(180), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(30), nullable=False, default="student")  # student | admin | institution
    institution_name = Column(String(180), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    profile = relationship("StudentProfile", back_populates="user", uselist=False)


class StudentProfile(Base):
    __tablename__ = "student_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    qualification = Column(String(120), default="Undergraduate (BCA/B.Tech)")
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

    user = relationship("User", back_populates="profile")


class AdmissionProgram(Base):
    __tablename__ = "admission_programs"

    id = Column(Integer, primary_key=True, index=True)
    college_name = Column(String(180), nullable=False)
    program_name = Column(String(180), nullable=False)
    degree_level = Column(String(80), nullable=False)
    annual_fee = Column(Float, nullable=False)
    min_percentage = Column(Float, nullable=False)
    domain_tags = Column(JSON, default=list)
    deadline = Column(String(50), nullable=False)


class ResumeRecord(Base):
    __tablename__ = "resume_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String(200), nullable=False)
    extracted_text = Column(Text, nullable=False)
    jd_text = Column(Text, default="")
    ats_score = Column(Float, default=0.0)
    matched_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    feedback = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)


class InterviewSession(Base):
    __tablename__ = "interview_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    target_role = Column(String(140), nullable=False)
    interview_type = Column(String(40), default="technical")  # technical | hr
    questions = Column(JSON, default=list)
    answers = Column(JSON, default=list)
    score = Column(Float, default=0.0)
    feedback = Column(JSON, default=list)
    recommended_topics = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
