from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from app.api.v1.router import api_router
from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.models import AdmissionKnowledgeDocument, AdmissionProgram, StudentProfile, User


app = FastAPI(title="EduAdda API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def initialize_database() -> None:
    Base.metadata.create_all(bind=engine)
    resume_columns = {column["name"] for column in inspect(engine).get_columns("resume_records")}
    additions = {
        "target_role": "VARCHAR(120) DEFAULT ''",
        "file_type": "VARCHAR(12) DEFAULT ''",
        "file_size_bytes": "INTEGER DEFAULT 0",
        "parsed_data": "JSON",
        "ats_report": "JSON",
        "extraction_status": "VARCHAR(30) DEFAULT 'complete'",
    }
    with engine.begin() as connection:
        for column_name, definition in additions.items():
            if column_name not in resume_columns:
                connection.execute(text(f"ALTER TABLE resume_records ADD COLUMN {column_name} {definition}"))
        profile_columns = {column["name"] for column in inspect(engine).get_columns("student_profiles")}
        if "career_interests" not in profile_columns:
            connection.execute(text("ALTER TABLE student_profiles ADD COLUMN career_interests JSON"))
        interview_columns = {column["name"] for column in inspect(engine).get_columns("interview_sessions")}
        if "setup" not in interview_columns:
            connection.execute(text("ALTER TABLE interview_sessions ADD COLUMN setup JSON"))

    db = SessionLocal()
    try:
        demo_users = [
            {
                "full_name": "Demo Student",
                "email": "student@gmail.com",
                "password": "Student@123",
                "role": "student",
            },
            {
                "full_name": "Demo Institution",
                "email": "institution@gmail.com",
                "password": "Inst@123",
                "role": "institution",
            },
            {
                "full_name": "Demo Admin",
                "email": "admin@gmail.com",
                "password": "Admin@123",
                "role": "admin",
            },
        ]
        for demo in demo_users:
            if db.query(User).filter(User.email == demo["email"]).first():
                continue
            user = User(
                full_name=demo["full_name"],
                email=demo["email"],
                password_hash=hash_password(demo["password"]),
                role=demo["role"],
            )
            db.add(user)
            db.flush()
            if user.role == "student":
                db.add(
                    StudentProfile(
                        user_id=user.id,
                        subject_scores={"Python": 78.0, "DBMS": 74.0, "Web": 82.0},
                    )
                )

        db.query(AdmissionProgram).filter(
            AdmissionProgram.program_name.in_([
                "B.Tech in Artificial Intelligence",
                "BCA in Software Development",
            ])
        ).delete(synchronize_session=False)
        db.commit()
    finally:
        db.close()


app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
