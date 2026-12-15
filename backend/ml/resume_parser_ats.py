from __future__ import annotations

import io
import re
from collections import Counter
from pathlib import PurePath
from typing import Any, Dict, List, Optional

from docx import Document
from pypdf import PdfReader

SKILLS = [
    "python", "java", "javascript", "typescript", "c", "c++", "c#", "react", "node.js",
    "fastapi", "flask", "django", "sql", "sqlite", "mongodb", "git", "docker", "aws",
    "azure", "machine learning", "deep learning", "nlp", "scikit-learn", "pandas", "numpy",
    "tensorflow", "pytorch", "html", "css", "tailwind", "linux", "power bi", "tableau", "data structures",
    "excel", "statistics", "data analysis", "rest api", "kubernetes", "postgresql",
]

ROLE_SKILLS = {
    "Python Developer": ["python", "sql", "git", "rest api", "django", "fastapi"],
    "AI/ML Engineer": ["python", "machine learning", "scikit-learn", "pandas", "numpy", "statistics", "deep learning"],
    "Data Analyst": ["sql", "python", "excel", "power bi", "tableau", "statistics", "data analysis"],
    "Data Scientist": ["python", "sql", "pandas", "numpy", "statistics", "machine learning", "scikit-learn"],
    "Full-Stack Developer": ["javascript", "react", "html", "css", "node.js", "sql", "git", "rest api"],
    "Frontend Developer": ["javascript", "typescript", "react", "html", "css", "git"],
    "Backend Developer": ["python", "java", "sql", "rest api", "docker", "git"],
    "Cloud Engineer": ["linux", "aws", "azure", "docker", "kubernetes", "python"],
    "Software Engineer": ["python", "java", "data structures", "sql", "git", "rest api"],
    "Java Developer": ["java", "sql", "spring", "rest api", "git"],
    "DevOps Engineer": ["linux", "docker", "kubernetes", "ci/cd", "cloud", "python"],
    "Cybersecurity Analyst": ["security", "linux", "networking", "incident response", "siem"],
    "Network Engineer": ["networking", "routing", "switching", "linux", "security"],
    "Database Administrator": ["sql", "database", "postgresql", "backup", "performance"],
    "UI/UX Designer": ["user research", "prototyping", "accessibility", "figma", "design systems"],
    "QA Engineer": ["testing", "test automation", "api testing", "sql", "bug reporting"],
    "Business Intelligence Analyst": ["sql", "power bi", "tableau", "data modeling", "data visualization"],
    "HR Executive": ["recruitment", "onboarding", "hr operations", "communication", "confidentiality"],
    "Human Resources Executive": ["recruitment", "onboarding", "hr operations", "communication", "confidentiality"],
    "Recruiter": ["sourcing", "screening", "candidate experience", "communication", "recruitment"],
    "Digital Marketing Executive": ["seo", "sem", "social media", "analytics", "content marketing"],
    "Business Analyst": ["requirements", "stakeholder management", "process analysis", "excel", "sql"],
    "Sales Executive": ["sales", "prospecting", "negotiation", "communication", "crm"],
    "Customer Support Executive": ["customer service", "communication", "problem solving", "ticketing", "empathy"],
    "Customer Success Associate": ["customer success", "communication", "onboarding", "retention", "crm"],
    "Accountant": ["accounting", "bookkeeping", "gst", "reconciliation", "excel"],
    "Financial Analyst": ["financial analysis", "forecasting", "excel", "accounting", "modeling"],
    "Operations Executive": ["operations", "process improvement", "planning", "communication", "excel"],
    "Business Development Executive": ["business development", "market research", "sales", "negotiation", "communication"],
    "Content Writer": ["writing", "editing", "research", "seo", "storytelling"],
    "Project Coordinator": ["project coordination", "planning", "communication", "risk tracking", "documentation"],
    "Entrepreneur": ["entrepreneurship", "market research", "business planning", "sales", "financial planning"],
}

HEADINGS = {
    "summary": ("summary", "professional summary", "profile", "objective", "career objective"),
    "education": ("education", "academic background", "qualification", "qualifications"),
    "skills": ("skills", "technical skills", "technologies", "technical expertise"),
    "projects": ("projects", "personal projects", "academic projects"),
    "experience": ("experience", "work experience", "employment", "work history", "internship", "internships"),
    "certifications": ("certifications", "certificates", "licenses"),
    "achievements": ("achievements", "awards", "accomplishments"),
}


class ResumeExtractionError(ValueError):
    """A user-correctable resume parsing or file validation problem."""


def _ocr_pdf(data: bytes) -> str:
    try:
        import fitz
        import pytesseract
        from PIL import Image
    except ImportError as exc:
        raise ResumeExtractionError(
            "This PDF appears to be scanned or image-only. OCR is not installed on this server; upload a text-based PDF or DOCX for now."
        ) from exc
    try:
        doc = fitz.open(stream=data, filetype="pdf")
        parts = []
        for page in doc:
            pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
            image = Image.open(io.BytesIO(pixmap.tobytes("png")))
            parts.append(pytesseract.image_to_string(image))
        return "\n".join(parts).strip()
    except Exception as exc:
        raise ResumeExtractionError(
            "OCR could not read this scanned PDF. Check the scan quality and that the Tesseract OCR engine is installed."
        ) from exc


def extract_text(filename: str, data: bytes, *, allow_ocr: bool = True) -> str:
    name = PurePath(filename or "").name.lower()
    if not data:
        raise ResumeExtractionError("The uploaded file is empty.")
    if name.endswith(".pdf"):
        # A PDF header may legally be preceded by a short byte-order mark or
        # other transport preamble. Search the first 1 KiB as the upload API does.
        if re.search(rb"%PDF-[0-9]+\.[0-9]+", data[:1024]) is None:
            raise ResumeExtractionError("This file does not look like a valid PDF.")
        try:
            reader = PdfReader(io.BytesIO(data), strict=False)
            if reader.is_encrypted:
                raise ResumeExtractionError("This PDF is password-protected. Upload an unlocked copy.")
            if not reader.pages:
                raise ResumeExtractionError("This PDF has no pages. Export it again as a standard PDF.")
            text = "\n".join(page.extract_text() or "" for page in reader.pages).strip()
        except ResumeExtractionError:
            raise
        except Exception as exc:
            raise ResumeExtractionError("The PDF is damaged or could not be parsed.") from exc
        if len(re.sub(r"\s", "", text)) < 30 and allow_ocr:
            text = _ocr_pdf(data)
        return text
    if name.endswith(".docx"):
        if not data.startswith(b"PK\x03\x04"):
            raise ResumeExtractionError("This DOCX file is damaged or is not a valid Word document.")
        try:
            doc = Document(io.BytesIO(data))
            paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
            table_text = [cell.text.strip() for table in doc.tables for row in table.rows for cell in row.cells if cell.text.strip()]
            return "\n".join(paragraphs + table_text).strip()
        except Exception as exc:
            raise ResumeExtractionError("The Word document is damaged or could not be parsed.") from exc
    if name.endswith(".doc"):
        raise ResumeExtractionError("Legacy .doc files are not supported. Save the file as .docx or PDF and upload it again.")
    raise ResumeExtractionError("Unsupported file type. Upload a PDF or DOCX resume.")


def _contains(text: str, term: str) -> bool:
    return bool(re.search(r"(?<![\w])" + re.escape(term) + r"(?![\w])", text, re.IGNORECASE))


def _sections(text: str) -> Dict[str, str]:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    found: Dict[str, List[str]] = {}
    current: Optional[str] = None
    for line in lines:
        normalized = re.sub(r"[^a-z ]", "", line.lower()).strip()
        heading = next((key for key, aliases in HEADINGS.items() if normalized in aliases), None)
        if heading:
            current = heading
            found.setdefault(current, [])
        elif current:
            found[current].append(line)
    return {key: "\n".join(value) for key, value in found.items()}


def extract_resume_data(resume_text: str) -> Dict[str, Any]:
    text = resume_text.strip()
    low = text.lower()
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    sections = _sections(text)
    email_match = re.search(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", text, re.IGNORECASE)
    phone_match = re.search(r"(?<!\w)(?:\+?\d[\d ()-]{7,}\d)(?!\w)", text)
    location_match = re.search(r"(?:location|address)\s*[:|-]\s*([^\n]+)", text, re.IGNORECASE)
    name = None
    for line in lines[:8]:
        if "@" not in line and not re.search(r"\d{5,}", line) and len(line.split()) <= 5 and len(line) <= 70:
            if not any(word in line.lower() for word in ("resume", "curriculum vitae", "linkedin", "github", "http")):
                name = line
                break
    skills = sorted(skill for skill in SKILLS if _contains(low, skill))
    education_text = sections.get("education", "")
    education_lines = [line.lstrip("-•* ") for line in education_text.splitlines() if line.strip()]
    qualifications = [line for line in education_lines if re.search(r"\b(b\.?tech|b\.?e\.?|bca|b\.?sc|bba|b\.?com|mca|m\.?sc|mba|m\.?com|phd|diploma|bachelor|master|degree)\b", line, re.I)]
    institutions = [line for line in education_lines if re.search(r"\b(university|college|institute|school)\b", line, re.I)]
    years = re.findall(r"\b(?:19|20)\d{2}\b", education_text)
    projects = [line.lstrip("-•* ") for line in sections.get("projects", "").splitlines() if line.strip()]
    experience = [line.lstrip("-•* ") for line in sections.get("experience", "").splitlines() if line.strip()]
    certifications = [line.lstrip("-•* ") for line in sections.get("certifications", "").splitlines() if line.strip()]
    achievements = [line.lstrip("-•* ") for line in sections.get("achievements", "").splitlines() if line.strip()]
    programming = sorted(skill for skill in skills if skill in {"python", "java", "javascript", "typescript", "c", "c++", "c#"})
    frameworks = sorted(skill for skill in skills if skill in {"react", "node.js", "fastapi", "flask", "django", "scikit-learn", "tensorflow", "pytorch"})
    tools = sorted(skill for skill in skills if skill in {"git", "docker", "aws", "azure", "linux", "power bi", "tableau", "excel", "kubernetes"})
    unavailable = [label for label, value in (
        ("full name", name), ("email", email_match), ("phone", phone_match),
        ("education details", education_text), ("graduation year", years),
        ("technical skills", skills), ("projects", projects), ("experience or internships", experience),
        ("certifications", certifications), ("achievements", achievements),
    ) if not value]
    return {
        "full_name": name,
        "email": email_match.group(0) if email_match else None,
        "phone": phone_match.group(0).strip() if phone_match else None,
        "location": location_match.group(1).strip() if location_match else None,
        "professional_summary": sections.get("summary", "") or None,
        "education": education_text or None,
        "qualifications": qualifications,
        "institutions": institutions,
        "graduation_year": years[-1] if years else None,
        "technical_skills": skills,
        "programming_languages": programming,
        "frameworks_and_libraries": frameworks,
        "tools_and_technologies": tools,
        "projects": projects,
        "experience_and_internships": experience,
        "certifications": certifications,
        "achievements": achievements,
        "unavailable_fields": unavailable,
        "section_headings": sorted(sections.keys()),
    }


def score_resume(resume_text: str, jd_text: str = "", target_role: str = "") -> Dict[str, Any]:
    text = resume_text.strip()
    low = text.lower()
    parsed = extract_resume_data(text)
    headings = set(parsed["section_headings"])
    role_skills = ROLE_SKILLS.get(target_role, [])
    jd_skills = [skill for skill in SKILLS if jd_text and _contains(jd_text.lower(), skill)]
    targets = jd_skills or role_skills
    matched = [skill for skill in targets if _contains(low, skill)]
    missing = [skill for skill in targets if skill not in matched]

    structure = 0
    structure += 5 if parsed["email"] or parsed["phone"] else 0
    structure += min(10, len(headings) * 2)
    structure += 2 if "summary" in headings else 0
    structure += 3 if len(headings) >= 3 else 0

    skills_relevance = round(25 * len(matched) / len(targets), 1) if targets else 12.5 if parsed["technical_skills"] else 0
    project_experience = 0
    project_experience += 6 if "projects" in headings else 0
    project_experience += 6 if "experience" in headings else 0
    evidence_lines = [*parsed["projects"], *parsed["experience_and_internships"]]
    action_verbs = ("built", "created", "developed", "designed", "implemented", "improved", "analyzed", "automated", "led", "delivered", "reduced", "increased")
    project_experience += 4 if any(line.lower().lstrip("-•* ").startswith(action_verbs) for line in evidence_lines) else 0
    project_experience += 4 if any(re.search(r"\b\d+(?:\.\d+)?\s*(?:%|x|users|hours|days|ms|seconds|projects|records)\b", line, re.I) for line in evidence_lines) else 0

    keyword_pool = jd_text if jd_text.strip() else " ".join(targets)
    keywords = [word for word in dict.fromkeys(re.findall(r"[a-zA-Z][a-zA-Z+#.-]{2,}", keyword_pool.lower())) if word not in {"with", "from", "that", "this", "your", "and", "the", "for", "role", "job", "years"}]
    keyword_matches = [word for word in keywords if _contains(low, word)]
    keyword_score = round(20 * len(keyword_matches) / len(keywords), 1) if keywords else 0

    words = re.findall(r"\b\w+\b", text)
    non_ascii_ratio = sum(1 for char in text if ord(char) > 127) / max(len(text), 1)
    lines = [line for line in text.splitlines() if line.strip()]
    long_line_ratio = sum(1 for line in lines if len(line) > 180) / max(len(lines), 1)
    readability = 15
    formatting_issues = []
    if len(text) < 300 or len(words) < 60:
        readability -= 5
        formatting_issues.append("Very little text was extracted; confirm the document is text-based and complete.")
    if non_ascii_ratio > 0.08:
        readability -= 3
        formatting_issues.append("The extracted text contains many unusual characters; check fonts or PDF encoding.")
    if long_line_ratio > 0.5 and len(lines) > 2:
        readability -= 3
        formatting_issues.append("Many lines run together; a simple single-column layout may parse more reliably.")
    if "\t" in text or sum(1 for line in lines if re.search(r"\s{4,}", line)) >= 3:
        readability -= 2
        formatting_issues.append("The text may contain columns or table-like spacing that can confuse parsers.")
    readability = max(0, readability)

    score_breakdown = {
        "structure": {"score": structure, "out_of": 20},
        "skills_relevance": {"score": skills_relevance, "out_of": 25},
        "projects_and_experience": {"score": project_experience, "out_of": 20},
        "keyword_relevance": {"score": keyword_score, "out_of": 20},
        "readability_and_formatting": {"score": readability, "out_of": 15},
    }
    ats_score = round(sum(item["score"] for item in score_breakdown.values()))
    strong_sections = [
        label for key, label in (("education", "Education"), ("skills", "Skills"), ("projects", "Projects"), ("experience", "Experience"), ("certifications", "Certifications"))
        if key in headings
    ]
    weak_sections = [label for key, label in (("summary", "Professional summary"), ("education", "Education"), ("skills", "Skills"), ("projects", "Projects"), ("experience", "Experience")) if key not in headings]
    recommendations = []
    if "summary" not in headings:
        recommendations.append("Add a short professional summary under a standard heading.")
    if missing:
        recommendations.append(f"If you have real experience with them, make these role keywords visible: {', '.join(missing[:8])}.")
    if project_experience < 12:
        recommendations.append("Add project or internship bullets that explain your contribution and tools used.")
    if not any(re.search(r"\b\d+(?:\.\d+)?\s*(?:%|x|users|hours|days|ms|seconds|projects|records)\b", line, re.I) for line in evidence_lines):
        recommendations.append("Quantify outcomes only where you have real measurements; do not estimate or invent metrics.")
    if formatting_issues:
        recommendations.extend(formatting_issues)
    if not recommendations:
        recommendations.append("Keep the layout simple and tailor the skills and project evidence to the target role.")

    summary_skills = ", ".join(parsed["technical_skills"][:5]) or "your relevant skills"
    improvement_suggestions = [
        {
            "title": "Professional summary draft",
            "reason": "Uses only skills detected in this resume; edit it to reflect your real experience.",
            "replacement": f"Candidate targeting {target_role or 'your target role'} with skills in {summary_skills}. Add one verified project, internship, or work outcome here.",
        }
    ]
    if parsed["projects"]:
        improvement_suggestions.append({
            "title": "Strengthen project bullets",
            "reason": "Describe what you personally built, the technologies used, and a measured result if you have one.",
            "replacement": "[Action verb] [what you built] using [verified tools], resulting in [measured outcome, if known].",
        })
    return {
        "ats_score": ats_score,
        "score_breakdown": score_breakdown,
        "matched_skills": matched if targets else parsed["technical_skills"],
        "missing_skills": missing,
        "target_keywords": keywords,
        "keyword_analysis": {"matched": keyword_matches, "missing": [word for word in keywords if word not in keyword_matches], "source": "job_description" if jd_text.strip() else "target_role"},
        "strong_sections": strong_sections,
        "weak_sections": weak_sections,
        "formatting_issues": formatting_issues,
        "recommendations": recommendations,
        "improvement_suggestions": improvement_suggestions,
        "feedback": recommendations,
        "parsed_data": parsed,
        "parsing_status": "complete" if text else "empty",
        "scoring_note": "Estimated ATS-style score, not a score from an employer's ATS. Weights: structure 20, skills 25, projects/experience 20, keywords 20, readability/formatting 15.",
    }
