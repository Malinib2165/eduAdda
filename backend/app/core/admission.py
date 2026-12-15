from datetime import datetime
from typing import Dict, List, Optional
from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, JSON, String, Text
from app.core.database import Base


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


class AdmissionKnowledgeDocument(Base):
    __tablename__ = "admission_knowledge_documents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(240), nullable=False)
    institution = Column(String(180), default="")
    category = Column(String(80), default="admission")
    academic_year = Column(String(30), default="")
    source_url = Column(String(1000), default="")
    filename = Column(String(240), nullable=False)
    content = Column(Text, nullable=False)
    uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    uploaded_at = Column(DateTime, default=datetime.utcnow)


class AdmissionQuerySchema(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    percentage_score: Optional[float] = None
    budget: Optional[float] = None
    program_names: List[str] = Field(default_factory=list, max_length=40)
    conversation_history: List[Dict[str, str]] = Field(default_factory=list, max_length=8)


class AdmissionCreateSchema(BaseModel):
    college_name: str
    program_name: str
    degree_level: str
    annual_fee: float
    min_percentage: float
    domain_tags: List[str] = []
    deadline: str
