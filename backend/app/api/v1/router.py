# backend/app/api/v1/router.py
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.api.v1 import auth
from app.core.database import get_db
from app.core.security import get_current_user, require_roles
from app.models.admission import AdmissionCreateSchema, AdmissionKnowledgeDocument, AdmissionProgram, AdmissionQuerySchema
from app.models.interview import InterviewSession, InterviewStartSchema, InterviewSubmitSchema
from app.models.resume import ResumeAnalyzeSchema, ResumeCompareSchema, ResumeImproveSchema, ResumeRecord
from app.models.student import CareerRoadmapGenerateSchema, CareerRoadmapProgressSchema, ProfileUpdateSchema, StudentProfile
from app.models.user import User
from app.services.ai_engine import ask_admission_assistant, improve_resume_content
from app.services.admission_rag import retrieve_admission_sources
from ml.career_recommender import ROLES, generate_career_roadmap, recommend_careers
from ml.performance_predictor import predict_performance
from ml.resume_parser_ats import ROLE_SKILLS, SKILLS, ResumeExtractionError, extract_text, score_resume
from ml.interview_engine import IT_ROLES, NON_IT_ROLES, generate_interview_questions, evaluate_interview

api_router = APIRouter()
api_router.include_router(auth.router)

ADMISSION_COURSES = [
    "BCA", "B.Sc Computer Science", "B.Sc IT", "B.Tech", "B.E.", "MCA",
    "M.Sc Computer Science", "MBA", "BBA", "B.Com", "M.Com", "BA", "MA",
    "B.Arch", "Diploma Programs", "Polytechnic", "ITI Programs", "PhD / Doctoral Programs",
    "Online Programs", "Distance Education Programs", "Professional Certification Programs",
    "B.Com (Hons)", "B.Des", "BFA", "B.Pharm", "MBBS", "BDS", "BPT", "B.Ed",
    "LLB", "Integrated Law", "BHM", "B.Voc", "M.E.", "M.Tech", "M.Arch", "M.Des", "LLM",
]


@api_router.get("/students/me/profile")
def my_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prof = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    return {
        "user": {"id": current_user.id, "full_name": current_user.full_name, "role": current_user.role},
        "profile": {
            "qualification": prof.qualification if prof else "",
            "budget": prof.budget if prof else 0,
            "interests": prof.interests if prof else [],
            "skills": prof.skills if prof else [],
            "career_goal": prof.career_goal if prof else "",
            "career_interests": prof.career_interests if prof else [],
            "attendance_pct": prof.attendance_pct if prof else 0,
            "assignments_completed": prof.assignments_completed if prof else 0,
            "assignments_total": prof.assignments_total if prof else 10,
            "subject_scores": prof.subject_scores if prof else {},
        },
    }


@api_router.put("/students/me/profile")
def update_profile(payload: ProfileUpdateSchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prof = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not prof:
        prof = StudentProfile(user_id=current_user.id)
        db.add(prof)
    for k, v in payload.model_dump(exclude_none=True).items():
        setattr(prof, k, v)
    db.commit()
    return {"status": "updated"}


@api_router.get("/career-goals")
def get_career_goals(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    return {"career_goal": profile.career_goal if profile else "", "career_interests": profile.career_interests if profile else []}


@api_router.post("/career-goals")
@api_router.put("/career-goals")
def save_career_goals(payload: ProfileUpdateSchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        profile = StudentProfile(user_id=current_user.id)
        db.add(profile)
    changes = payload.model_dump(exclude_none=True, include={"career_goal", "career_interests", "qualification", "skills", "interests"})
    for key, value in changes.items():
        setattr(profile, key, value)
    db.commit()
    return {"career_goal": profile.career_goal or "", "career_interests": profile.career_interests or []}


@api_router.get("/management/overview")
def mgmt_overview(_user: User = Depends(require_roles(["admin", "institution"])), db: Session = Depends(get_db)):
    students = db.query(User).filter(User.role == "student").all()
    profiles = db.query(StudentProfile).all()
    rows = []
    for s in students:
        p = next((pr for pr in profiles if pr.user_id == s.id), None)
        scores = list((p.subject_scores or {}).values()) if p else []
        rows.append({
            "id": s.id,
            "full_name": s.full_name,
            "email": s.email,
            "attendance_pct": p.attendance_pct if p else 0,
            "average_score": round(sum(scores) / len(scores), 1) if scores else 0,
            "career_goal": p.career_goal if p else "N/A",
        })
    return {"total_students": len(rows), "students": rows}


@api_router.get("/admissions/programs")
def list_programs(db: Session = Depends(get_db)):
    return [
        {
            "id": r.id, "college_name": r.college_name, "program_name": r.program_name,
            "degree_level": r.degree_level, "annual_fee": r.annual_fee,
            "min_percentage": r.min_percentage, "deadline": r.deadline,
        }
        for r in db.query(AdmissionProgram).filter(
            ~AdmissionProgram.program_name.in_([
                "B.Tech in Artificial Intelligence",
                "BCA in Software Development",
            ])
        ).all()
    ]


@api_router.get("/admissions/courses")
def list_admission_courses():
    return ADMISSION_COURSES


@api_router.post("/admissions/programs")
def add_program(payload: AdmissionCreateSchema, _admin: User = Depends(require_roles(["admin"])), db: Session = Depends(get_db)):
    row = AdmissionProgram(**payload.model_dump())
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "program_name": row.program_name}


@api_router.post("/admissions/knowledge")
async def upload_admission_knowledge(
    title: str = Form(...),
    institution: str = Form(""),
    category: str = Form("admission"),
    academic_year: str = Form(""),
    source_url: str = Form(""),
    file: UploadFile = File(...),
    admin: User = Depends(require_roles(["admin"])),
    db: Session = Depends(get_db),
):
    filename = file.filename or ""
    if not title.strip():
        raise HTTPException(status_code=400, detail="Document title is required")
    if not filename.lower().endswith((".pdf", ".docx", ".txt")):
        raise HTTPException(status_code=400, detail="Upload a PDF, DOCX, or TXT reference document")
    if source_url and not source_url.lower().startswith(("https://", "http://")):
        raise HTTPException(status_code=400, detail="Source URL must begin with http:// or https://")
    content = await file.read(12 * 1024 * 1024 + 1)
    if len(content) > 12 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Reference documents must be 12 MB or smaller")
    try:
        extracted = extract_text(filename, content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Could not read this reference document") from exc
    if not extracted:
        raise HTTPException(status_code=400, detail="No searchable text was found in this document")
    row = AdmissionKnowledgeDocument(
        title=title.strip()[:240],
        institution=institution.strip()[:180],
        category=category.strip()[:80] or "admission",
        academic_year=academic_year.strip()[:30],
        source_url=source_url.strip()[:1000],
        filename=filename.replace("\\", "/").split("/")[-1][:240],
        content=extracted[:2_000_000],
        uploaded_by=admin.id,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {"id": row.id, "title": row.title, "academic_year": row.academic_year}


@api_router.get("/admissions/knowledge")
def list_admission_knowledge(_admin: User = Depends(require_roles(["admin"])), db: Session = Depends(get_db)):
    return [
        {"id": row.id, "title": row.title, "institution": row.institution, "category": row.category,
         "academic_year": row.academic_year, "source_url": row.source_url, "filename": row.filename,
         "uploaded_at": row.uploaded_at.isoformat() if row.uploaded_at else None}
        for row in db.query(AdmissionKnowledgeDocument).order_by(AdmissionKnowledgeDocument.uploaded_at.desc()).all()
    ]


@api_router.delete("/admissions/knowledge/{document_id}")
def delete_admission_knowledge(document_id: int, _admin: User = Depends(require_roles(["admin"])), db: Session = Depends(get_db)):
    row = db.query(AdmissionKnowledgeDocument).filter(AdmissionKnowledgeDocument.id == document_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Knowledge document not found")
    db.delete(row)
    db.commit()
    return {"status": "deleted"}


@api_router.post("/admissions/assistant")
async def admission_assistant(payload: AdmissionQuerySchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prof = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    budget = payload.budget if payload.budget is not None else (prof.budget if prof else None)
    selected_names = {name.strip().lower() for name in payload.program_names if name.strip()}
    if "b.e." in selected_names:
        selected_names.add("b.tech")
    matching_programs = []
    for row in db.query(AdmissionProgram).all():
        if budget is not None and row.annual_fee > budget:
            continue
        if payload.percentage_score is not None and payload.percentage_score < row.min_percentage:
            continue
        if selected_names and not any(name in row.program_name.lower() for name in selected_names):
            continue
        matching_programs.append({
            "college_name": row.college_name,
            "program_name": row.program_name,
            "degree_level": row.degree_level,
            "annual_fee": row.annual_fee,
            "min_percentage": row.min_percentage,
            "deadline": row.deadline,
        })

    result = await ask_admission_assistant(
        query=payload.query,
        qualification=prof.qualification if prof else "",
        budget=budget,
        programs=matching_programs,
        course_catalog=ADMISSION_COURSES,
        conversation_history=payload.conversation_history,
        selected_courses=payload.program_names,
        percentage_score=payload.percentage_score,
        retrieved_sources=retrieve_admission_sources(
            " ".join([
                payload.query,
                *payload.program_names,
                *(item.get("content", "") for item in payload.conversation_history[-4:] if item.get("role") == "user"),
            ]),
            db.query(AdmissionKnowledgeDocument).all(),
        ),
    )
    return {
        "answer": result["answer"],
        "matches": [
            {
                "college": row["college_name"],
                "program": row["program_name"],
                "fee": row["annual_fee"],
                "deadline": row["deadline"],
            }
            for row in result.get("recommended_programs", [])
        ],
        "sources": result.get("sources", []),
        "engine": result.get("engine"),
    }


@api_router.get("/performance/predict")
def perf_predict(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prof = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not prof:
        raise HTTPException(status_code=404, detail="Student profile not found")
    ratio = (prof.assignments_completed or 0) / max(prof.assignments_total or 1, 1)
    return predict_performance(prof.attendance_pct or 0.0, ratio, prof.subject_scores or {})


MAX_RESUME_BYTES = 10 * 1024 * 1024


def _resume_payload(record: ResumeRecord) -> dict:
    report = record.ats_report or score_resume(record.extracted_text, record.jd_text or "", record.target_role or "")
    return {
        "resume_id": record.id,
        "filename": record.filename,
        "file_type": record.file_type,
        "file_size_bytes": record.file_size_bytes,
        "target_role": record.target_role,
        "created_at": record.created_at.isoformat() if record.created_at else None,
        "extraction_status": record.extraction_status,
        **report,
    }


def _validate_target_role(target_role: str) -> None:
    if target_role and target_role not in ROLE_SKILLS:
        raise HTTPException(status_code=422, detail="Choose a target role from the supported role list")


def _save_resume(
    db: Session,
    *,
    user_id: int,
    filename: str,
    file_type: str,
    file_size_bytes: int,
    text: str,
    jd_text: str,
    target_role: str,
) -> ResumeRecord:
    report = score_resume(text, jd_text, target_role)
    row = ResumeRecord(
        user_id=user_id,
        filename=filename[:200],
        extracted_text=text,
        jd_text=jd_text,
        target_role=target_role,
        file_type=file_type,
        file_size_bytes=file_size_bytes,
        parsed_data=report["parsed_data"],
        ats_report=report,
        extraction_status=report["parsing_status"],
        ats_score=report["ats_score"],
        matched_skills=report["matched_skills"],
        missing_skills=report["missing_skills"],
        feedback=report["feedback"],
    )
    db.add(row)
    try:
        db.commit()
    except SQLAlchemyError as exc:
        db.rollback()
        raise HTTPException(status_code=503, detail="Resume analysis could not be saved because the database is unavailable. Try again later.") from exc
    db.refresh(row)
    return row


@api_router.post("/resume/analyze")
def resume_analyze_text(payload: ResumeAnalyzeSchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _validate_target_role(payload.target_role)
    if not payload.resume_text.strip():
        raise HTTPException(status_code=400, detail="Resume text is empty")
    if len(payload.resume_text.encode("utf-8")) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="Resume text must be 10 MB or smaller")
    row = _save_resume(
        db, user_id=current_user.id, filename="resume.txt", file_type="txt",
        file_size_bytes=len(payload.resume_text.encode("utf-8")), text=payload.resume_text,
        jd_text=payload.jd_text, target_role=payload.target_role,
    )
    return _resume_payload(row)


@api_router.post("/resume/upload")
async def resume_upload(
    file: UploadFile = File(...),
    jd_text: str = Form(""),
    target_role: str = Form(""),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _validate_target_role(target_role)
    filename = (file.filename or "").replace("\\", "/").split("/")[-1]
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in {"pdf", "docx"}:
        message = "Legacy .doc files are not supported; save as .docx or PDF." if extension == "doc" else "Upload a PDF or DOCX resume."
        raise HTTPException(status_code=415, detail=message)
    accepted_mime = {
        "pdf": {"application/pdf", "application/x-pdf", "application/octet-stream"},
        "docx": {"application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/zip", "application/octet-stream"},
    }
    if file.content_type and file.content_type.lower() not in accepted_mime[extension]:
        raise HTTPException(status_code=415, detail="The file content type does not match a supported PDF or DOCX resume")
    if len(jd_text) > 30000:
        raise HTTPException(status_code=413, detail="Job description text must be 30,000 characters or less")
    data = await file.read(MAX_RESUME_BYTES + 1)
    if not data:
        raise HTTPException(status_code=400, detail="The uploaded file is empty")
    if len(data) > MAX_RESUME_BYTES:
        raise HTTPException(status_code=413, detail="Resume files must be 10 MB or smaller")
    try:
        extracted = extract_text(filename, data)
    except ResumeExtractionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Could not parse this resume file. Re-export it as a standard, unlocked PDF or DOCX and try again.") from exc
    if len(extracted.strip()) < 30:
        raise HTTPException(status_code=422, detail="No readable resume text was found. Check the file or upload an unlocked, text-based PDF/DOCX.")
    row = _save_resume(
        db, user_id=current_user.id, filename=filename, file_type=extension,
        file_size_bytes=len(data), text=extracted, jd_text=jd_text, target_role=target_role,
    )
    return _resume_payload(row)


@api_router.get("/resume/latest")
def latest_resume(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = db.query(ResumeRecord).filter(ResumeRecord.user_id == current_user.id).order_by(ResumeRecord.created_at.desc()).first()
    if not row:
        raise HTTPException(status_code=404, detail="No resume analysis found")
    return _resume_payload(row)


@api_router.get("/resume/history")
def resume_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [
        {"resume_id": row.id, "filename": row.filename, "target_role": row.target_role,
         "ats_score": row.ats_score, "created_at": row.created_at.isoformat() if row.created_at else None}
        for row in db.query(ResumeRecord).filter(ResumeRecord.user_id == current_user.id).order_by(ResumeRecord.created_at.desc()).limit(20).all()
    ]


@api_router.get("/resume/{resume_id}")
def get_resume(resume_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = db.query(ResumeRecord).filter(ResumeRecord.id == resume_id, ResumeRecord.user_id == current_user.id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Resume analysis not found")
    return _resume_payload(row)


@api_router.post("/resume/improve")
async def improve_resume(payload: ResumeImproveSchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    row = db.query(ResumeRecord).filter(ResumeRecord.id == payload.resume_id, ResumeRecord.user_id == current_user.id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Resume analysis not found")
    report = row.ats_report or score_resume(row.extracted_text, row.jd_text, row.target_role)
    return await improve_resume_content(
        row.extracted_text,
        row.target_role,
        report.get("improvement_suggestions", []),
        allow_external_processing=payload.allow_external_processing,
    )


@api_router.post("/resume/compare")
def compare_resumes(payload: ResumeCompareSchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = db.query(ResumeRecord).filter(
        ResumeRecord.user_id == current_user.id,
        ResumeRecord.id.in_([payload.previous_resume_id, payload.current_resume_id]),
    ).all()
    by_id = {row.id: row for row in rows}
    previous = by_id.get(payload.previous_resume_id)
    current = by_id.get(payload.current_resume_id)
    if not previous or not current:
        raise HTTPException(status_code=404, detail="One or both resume analyses were not found")
    previous_skills = set(previous.matched_skills or [])
    current_skills = set(current.matched_skills or [])
    return {
        "previous": {"resume_id": previous.id, "filename": previous.filename, "ats_score": previous.ats_score},
        "current": {"resume_id": current.id, "filename": current.filename, "ats_score": current.ats_score},
        "score_change": round((current.ats_score or 0) - (previous.ats_score or 0), 1),
        "skills_added": sorted(current_skills - previous_skills),
        "skills_no_longer_detected": sorted(previous_skills - current_skills),
    }


@api_router.post("/career/recommend")
def career_recommend(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    prof = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    latest_resume = db.query(ResumeRecord).filter(ResumeRecord.user_id == current_user.id).order_by(ResumeRecord.created_at.desc()).first()
    resume_skills = (latest_resume.parsed_data or {}).get("technical_skills", []) if latest_resume else []
    skills = list(dict.fromkeys([*(prof.skills or [] if prof else []), *resume_skills]))
    interests = list(dict.fromkeys([*(prof.interests or [] if prof else []), *(prof.career_interests or [] if prof else [])]))
    goal = (prof.career_goal if prof and prof.career_goal else "") or ""
    return {
        "recommendations": recommend_careers(skills, interests, goal),
        "source": "latest_uploaded_resume" if latest_resume else "student_profile",
        "resume_id": latest_resume.id if latest_resume else None,
        "resume_filename": latest_resume.filename if latest_resume else None,
        "target_role": goal,
    }


def _profile_for_user(db: Session, user_id: int) -> StudentProfile:
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == user_id).first()
    if not profile:
        profile = StudentProfile(user_id=user_id)
        db.add(profile)
        db.flush()
    return profile


def _make_roadmap(db: Session, current_user: User, target_role: str) -> tuple[StudentProfile, dict]:
    target_role = {"AI / ML Engineer": "AI/ML Engineer", "Full-Stack Web Developer": "Full-Stack Developer"}.get(target_role, target_role)
    if not target_role:
        raise HTTPException(status_code=400, detail="Choose a career goal before generating a roadmap.")
    if target_role not in ROLES:
        raise HTTPException(status_code=422, detail="This role does not yet have a detailed learning roadmap. Choose one of the supported roadmap roles.")
    profile = _profile_for_user(db, current_user.id)
    profile.career_goal = target_role
    latest_resume = db.query(ResumeRecord).filter(ResumeRecord.user_id == current_user.id).order_by(ResumeRecord.created_at.desc()).first()
    resume_skills = (latest_resume.parsed_data or {}).get("technical_skills", []) if latest_resume else []
    skills = list(dict.fromkeys([*(profile.skills or []), *resume_skills]))
    completed_ids = set((profile.learning_progress or {}).get("completed_topic_ids", []))
    completed_project_ids = set((profile.learning_progress or {}).get("completed_project_ids", []))
    roadmap = generate_career_roadmap(target_role, skills, completed_project_ids=sorted(completed_project_ids))
    for level_topics in roadmap["roadmap"].values():
        for topic in level_topics:
            topic["status"] = "completed" if topic["id"] in completed_ids else "pending"
    for project in roadmap["projects"]:
        project["status"] = "completed" if project["id"] in completed_project_ids else "pending"
    all_topics = [topic for level_topics in roadmap["roadmap"].values() for topic in level_topics]
    roadmap["completed_topics"] = sum(topic["status"] == "completed" for topic in all_topics)
    roadmap["completion_percentage"] = round(100 * roadmap["completed_topics"] / max(roadmap["total_topics"], 1))
    profile.career_goal = target_role
    profile.learning_progress = {
        **(profile.learning_progress or {}),
        "target_role": target_role,
        "roadmap": roadmap,
        "completed_topic_ids": sorted(completed_ids),
        "completed_project_ids": sorted(completed_project_ids),
        "resume_id": latest_resume.id if latest_resume else None,
    }
    db.commit()
    return profile, roadmap


@api_router.post("/career/roadmap/generate")
def generate_roadmap(payload: CareerRoadmapGenerateSchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    _, roadmap = _make_roadmap(db, current_user, payload.target_role)
    return roadmap


@api_router.get("/career/roadmap")
def get_career_roadmap(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    saved = profile.learning_progress or {} if profile else {}
    if saved.get("roadmap") and len(saved["roadmap"].get("projects", [])) >= 6:
        return saved["roadmap"]
    target = (profile.career_goal if profile and profile.career_goal else (saved.get("target_role") or ""))
    if not target:
        return {"target_role": "", "roadmap": {}, "projects": [], "certifications": [], "skill_gaps": [], "completion_percentage": 0, "total_topics": 0, "completed_topics": 0}
    _, roadmap = _make_roadmap(db, current_user, target)
    return roadmap


@api_router.put("/career/roadmap/progress")
def update_roadmap_progress(payload: CareerRoadmapProgressSchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _profile_for_user(db, current_user.id)
    saved = profile.learning_progress or {}
    roadmap = saved.get("roadmap")
    if not roadmap or len(roadmap.get("projects", [])) < 6:
        if not profile.career_goal:
            raise HTTPException(status_code=400, detail="Choose a career goal before updating roadmap progress.")
        _, roadmap = _make_roadmap(db, current_user, profile.career_goal)
        profile = _profile_for_user(db, current_user.id)
        saved = profile.learning_progress or {}
    all_topics = [topic for items in roadmap["roadmap"].values() for topic in items]
    valid_ids = {topic["id"] for topic in all_topics}
    completed_ids = sorted(set(payload.completed_topic_ids) & valid_ids)
    for topic in all_topics:
        topic["status"] = "completed" if topic["id"] in completed_ids else "pending"
    roadmap["completed_topics"] = len(completed_ids)
    roadmap["completion_percentage"] = round(100 * len(completed_ids) / max(len(all_topics), 1))
    valid_project_ids = {project["id"] for project in roadmap.get("projects", [])}
    completed_project_ids = sorted(set(payload.completed_project_ids) & valid_project_ids)
    for project in roadmap.get("projects", []):
        project["status"] = "completed" if project["id"] in completed_project_ids else "pending"
    profile.learning_progress = {**saved, "roadmap": roadmap, "completed_topic_ids": completed_ids, "completed_project_ids": completed_project_ids}
    db.commit()
    return {"completed_topics": len(completed_ids), "total_topics": len(all_topics), "completed_projects": len(completed_project_ids), "total_projects": len(valid_project_ids), "completion_percentage": roadmap["completion_percentage"], "roadmap": roadmap}


@api_router.get("/career/roadmap/progress")
def get_roadmap_progress(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    saved = profile.learning_progress or {} if profile else {}
    roadmap = saved.get("roadmap")
    if not roadmap:
        target = (profile.career_goal if profile and profile.career_goal else (saved.get("target_role") or ""))
        if not target:
            return {"completed_topics": 0, "total_topics": 0, "completion_percentage": 0}
        _, roadmap = _make_roadmap(db, current_user, target)
    return {"completed_topics": roadmap.get("completed_topics", 0), "total_topics": roadmap.get("total_topics", 0), "completion_percentage": roadmap.get("completion_percentage", 0)}


@api_router.post("/interview/start")
def interview_start(payload: InterviewStartSchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    target_role = (payload.target_role or (profile.career_goal if profile else "") or "").strip()
    if not target_role:
        raise HTTPException(status_code=400, detail="Choose a career goal or interview role before starting.")
    if payload.question_count not in {5, 10, 15, 20}:
        raise HTTPException(status_code=400, detail="Question count must be 5, 10, 15, or 20.")
    if payload.job_category not in {"IT", "Non-IT"}:
        raise HTTPException(status_code=400, detail="Choose IT or Non-IT job category.")
    if payload.difficulty not in {"Beginner", "Intermediate", "Advanced"}:
        raise HTTPException(status_code=400, detail="Choose a valid interview difficulty.")
    if payload.experience_level not in {"Fresher", "0-1 year", "1-3 years", "3-5 years", "Experienced"}:
        raise HTTPException(status_code=400, detail="Choose a valid experience level.")
    if payload.job_category == "Non-IT" and payload.interview_type == "Technical Interview":
        raise HTTPException(status_code=400, detail="Technical Interview is not available for Non-IT roles. Choose Role-Specific, HR, Behavioral, Communication, or Full Mock Interview.")
    qs = generate_interview_questions(target_role, payload.interview_type, payload.experience_level,
                                      payload.difficulty, payload.question_count, payload.skills)
    setup = payload.model_dump()
    setup["target_role"] = target_role
    setup["mode"] = "typed"
    sess = InterviewSession(user_id=current_user.id, target_role=target_role, interview_type=payload.interview_type, questions=qs, setup=setup)
    db.add(sess)
    db.commit()
    db.refresh(sess)
    return {"session_id": sess.id, "target_role": target_role, "questions": qs, "question_count": len(qs)}


@api_router.post("/interview/submit")
def interview_submit(payload: InterviewSubmitSchema, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sess = db.query(InterviewSession).filter(InterviewSession.id == payload.session_id, InterviewSession.user_id == current_user.id).first()
    if not sess:
        raise HTTPException(status_code=404, detail="Session not found")
    if len(payload.answers) != len(sess.questions or []):
        raise HTTPException(status_code=400, detail="Submit one answer for each interview question.")
    modes = payload.answer_modes if len(payload.answer_modes) == len(payload.answers) else ["written"] * len(payload.answers)
    metrics = payload.speech_metrics if len(payload.speech_metrics) == len(payload.answers) else [{}] * len(payload.answers)
    report = evaluate_interview(sess.questions or [], payload.answers, sess.target_role,
                                (sess.setup or {}).get("job_category") == "IT", modes, metrics)
    sess.answers = payload.answers
    sess.score = report["overall_score"]
    sess.feedback = report["question_evaluations"]
    sess.recommended_topics = report["recommended_topics"]
    sess.setup = {**(sess.setup or {}), "answer_modes": modes, "speech_metrics": metrics}
    db.commit()
    return {**report, "session_id": sess.id, "target_role": sess.target_role, "communication_status": "written"}


@api_router.get("/interview/history")
def interview_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = db.query(InterviewSession).filter(InterviewSession.user_id == current_user.id).order_by(InterviewSession.created_at.desc()).limit(50).all()
    return [{"session_id": s.id, "target_role": s.target_role, "interview_type": s.interview_type, "score": s.score, "created_at": s.created_at.isoformat() if s.created_at else None} for s in sessions]


@api_router.get("/interview/report/{session_id}")
def interview_report(session_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    session = db.query(InterviewSession).filter(InterviewSession.id == session_id, InterviewSession.user_id == current_user.id).first()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    setup = session.setup or {}
    report = evaluate_interview(session.questions or [], session.answers or [], session.target_role,
                                setup.get("job_category") == "IT", setup.get("answer_modes"), setup.get("speech_metrics"))
    return {**report, "session_id": session.id, "target_role": session.target_role, "questions": session.questions, "answers": session.answers}
