from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


class RegisterRequest(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    role: str = Field(default="student", pattern="^(student|admin|institution)$")
    institution_name: Optional[str] = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ProfileUpdateRequest(BaseModel):
    qualification: Optional[str] = None
    budget: Optional[float] = None
    interests: Optional[List[str]] = None
    skills: Optional[List[str]] = None
    career_goal: Optional[str] = None
    attendance_pct: Optional[float] = None
    assignments_completed: Optional[int] = None
    assignments_total: Optional[int] = None
    subject_scores: Optional[Dict[str, float]] = None
    learning_progress: Optional[Dict[str, Any]] = None


class AdmissionQueryRequest(BaseModel):
    query: str
    percentage_score: float = 75.0
    budget: Optional[float] = None


class AdmissionCreateRequest(BaseModel):
    college_name: str
    program_name: str
    degree_level: str
    annual_fee: float
    min_percentage: float
    domain_tags: List[str] = []
    deadline: str


class ResumeAnalyzeRequest(BaseModel):
    resume_text: str
    jd_text: str = ""


class CareerRequest(BaseModel):
    skills: List[str] = []
    interests: List[str] = []
    career_goal: str = ""


class InterviewStartRequest(BaseModel):
    target_role: str
    interview_type: str = "technical"


class InterviewSubmitRequest(BaseModel):
    session_id: int
    answers: List[str]