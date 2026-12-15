"""Deterministic, role-aware interview question and answer assessment helpers."""
from __future__ import annotations

import re
from typing import Any

IT_ROLES = [
    "Python Developer", "AI/ML Engineer", "Data Analyst", "Java Developer", "Full-Stack Developer",
    "Frontend Developer", "Backend Developer", "Cloud Engineer", "Cybersecurity Analyst", "Software Engineer",
    "DevOps Engineer", "Network Engineer", "Database Administrator", "UI/UX Designer", "QA Engineer",
    "Business Intelligence Analyst",
]
NON_IT_ROLES = [
    "HR Executive", "Recruiter", "Digital Marketing Executive", "Business Analyst", "Sales Executive",
    "Customer Support Executive", "Customer Success Associate", "Accountant", "Financial Analyst",
    "Operations Executive", "Business Development Executive", "Content Writer", "Project Coordinator",
    "Human Resources Executive", "Customer Support Executive", "Customer Success Associate", "Entrepreneur",
]

_ROLE_TOPICS = {
    "Python Developer": ["Python data structures and mutability", "functions, scope, and error handling", "object-oriented design", "building and testing a REST API", "a SQL query or data model", "debugging a real Python issue", "file handling and safe input validation", "a small coding problem and your approach"],
    "AI/ML Engineer": ["a supervised learning project and its target", "choosing evaluation metrics", "feature engineering and data leakage", "overfitting and regularization", "Pandas or NumPy data processing", "comparing supervised and unsupervised approaches", "deploying or monitoring a model", "an NLP or deep learning use case"],
    "Data Analyst": ["SQL joins and aggregations", "cleaning inconsistent data", "choosing a chart for a business audience", "Excel or spreadsheet analysis", "descriptive statistics", "a Power BI or Tableau dashboard", "turning an analysis into a business recommendation", "validating an unexpected metric change"],
    "Data Scientist": ["problem framing and target definition", "train/validation/test splitting", "feature selection", "model evaluation and tradeoffs", "statistics behind an experiment", "a Python data workflow", "model interpretation", "deployment and monitoring"],
    "Java Developer": ["Java collections and generics", "object-oriented design", "exception handling", "concurrency basics", "SQL and transactions", "building a Java API", "testing a service", "debugging a production issue"],
    "Full-Stack Developer": ["how a browser UI communicates with an API", "React state and component design", "API validation and errors", "database relationships", "authentication and authorization", "responsive accessibility", "testing across the stack", "a deployment issue"],
    "Frontend Developer": ["semantic HTML and accessibility", "responsive CSS layout", "JavaScript async behavior", "component state management", "frontend performance", "browser debugging", "API loading and error states", "cross-browser testing"],
    "Backend Developer": ["API design and validation", "database indexing", "transactions and consistency", "authentication and authorization", "error handling and observability", "caching or background jobs", "testing service boundaries", "scaling a slow endpoint"],
    "Cloud Engineer": ["networking and identity in a cloud environment", "deploying a service", "infrastructure as code", "monitoring and alerts", "backup and recovery", "cost and reliability tradeoffs", "container orchestration", "responding to a cloud incident"],
    "Cybersecurity Analyst": ["triaging a security alert", "least privilege", "phishing investigation", "vulnerability prioritization", "incident response steps", "log analysis", "communicating risk to a nontechnical team", "evidence handling"],
    "Software Engineer": ["data structures for a practical task", "designing a maintainable component", "testing and debugging", "API and database tradeoffs", "handling failures", "code review feedback", "performance bottlenecks", "collaborative delivery"],
    "DevOps Engineer": ["CI/CD pipeline design", "container build and deployment", "infrastructure as code", "monitoring and incident response", "secrets management", "rollback strategy", "reliability metrics", "reducing deployment risk"],
    "Network Engineer": ["diagnosing connectivity", "DNS and routing", "subnetting", "network monitoring", "firewall rule review", "redundancy and failover", "secure network segmentation", "explaining an outage"],
    "Database Administrator": ["index selection", "backup and restore", "transaction isolation", "query performance", "access control", "replication and availability", "schema migration", "database incident response"],
    "UI/UX Designer": ["user research methods", "turning findings into flows", "accessibility decisions", "prototyping and testing", "design system consistency", "prioritizing feedback", "measuring usability", "handoff to engineering"],
    "QA Engineer": ["test strategy for a new feature", "boundary and regression testing", "reproducing a defect", "automation tradeoffs", "API testing", "risk-based prioritization", "release criteria", "communicating a blocker"],
    "Business Intelligence Analyst": ["defining a KPI", "data model design", "SQL transformation", "dashboard design", "data quality validation", "explaining a trend", "reporting stakeholder needs", "governance and access"],
    "HR Executive": ["candidate screening criteria", "coordinating interviews", "employee onboarding", "handling confidential records", "resolving a workplace concern", "employee engagement", "HR operations accuracy", "communicating a policy"],
    "Human Resources Executive": ["candidate screening criteria", "coordinating interviews", "employee onboarding", "handling confidential records", "resolving a workplace concern", "employee engagement", "HR operations accuracy", "communicating a policy"],
    "Human Resources Executive": ["recruitment process", "candidate screening criteria", "coordinating interviews", "employee onboarding", "handling confidential records", "resolving a workplace concern", "employee engagement", "HR operations accuracy"],
    "Recruiter": ["intake meeting with a hiring manager", "sourcing candidates", "fair screening", "candidate communication", "managing interview schedules", "pipeline metrics", "handling a declined offer", "keeping applicant data confidential"],
    "Digital Marketing Executive": ["SEO research", "campaign audience selection", "paid campaign measurement", "conversion rate diagnosis", "content strategy", "Google Analytics insights", "social media planning", "budget allocation"],
    "Digital Marketing Executive": ["SEO strategy", "campaign audience selection", "paid campaign measurement", "conversion rate diagnosis", "content strategy", "Google Analytics insights", "social media planning", "budget allocation"],
    "Business Analyst": ["requirements discovery", "stakeholder disagreement", "process mapping", "writing acceptance criteria", "Excel or SQL analysis", "validating a proposed change", "documenting assumptions", "measuring business impact"],
    "Sales Executive": ["qualifying a prospect", "handling an objection", "planning a sales conversation", "managing a pipeline", "meeting a target ethically", "following up after no response", "negotiating value", "learning from a lost deal"],
    "Customer Support Executive": ["de-escalating an upset customer", "clarifying a complaint", "resolving an issue that persists", "ticket prioritization", "when to escalate", "professional email or chat", "protecting customer information", "measuring customer satisfaction"],
    "Customer Success Associate": ["onboarding a new customer", "identifying adoption risk", "planning a success review", "responding to churn signals", "coordinating an escalation", "tracking customer outcomes", "setting expectations", "using customer feedback"],
    "Accountant": ["journal entries and ledgers", "bank reconciliation", "balance sheet review", "profit and loss reporting", "GST basics where applicable", "month-end accuracy checks", "accounting software", "handling a discrepancy"],
    "Financial Analyst": ["building a forecast", "variance analysis", "cash flow interpretation", "assumption validation", "Excel modeling", "communicating financial risk", "comparing investment scenarios", "data quality in a report"],
    "Operations Executive": ["mapping an operational process", "reducing a recurring delay", "service level tracking", "inventory or resource planning", "handling a disruption", "quality controls", "coordinating teams", "measuring process improvement"],
    "Business Development Executive": ["identifying a partnership opportunity", "qualifying a new market", "building a proposal", "negotiating shared value", "tracking a partnership pipeline", "handling rejection", "market research", "setting realistic growth targets"],
    "Content Writer": ["researching an unfamiliar topic", "adapting tone to an audience", "structuring an article", "fact checking sources", "editing for clarity", "SEO without keyword stuffing", "working from a brief", "measuring content effectiveness"],
    "Project Coordinator": ["tracking dependencies", "handling a missed milestone", "communicating status", "recording decisions and actions", "managing scope changes", "coordinating stakeholders", "identifying delivery risks", "prioritizing competing requests"],
    "Entrepreneur": ["validating a customer problem", "testing a business assumption", "prioritizing limited resources", "defining a sustainable revenue model", "learning from a failed experiment", "finding early customers", "measuring traction", "managing business risk"],
}

def generate_interview_questions(role: str, interview_type: str, level: str, difficulty: str, count: int, skills: list[str]) -> list[str]:
    topics = _ROLE_TOPICS.get(role, [f"a core responsibility of a {role}", "solving a work-related problem", "communicating with a stakeholder", "prioritizing competing tasks", "learning from feedback", "measuring a successful outcome"])
    exp = {"Fresher": "as a fresher or student", "0-1 year": "in your first year of work", "1-3 years": "with 1–3 years of experience", "3-5 years": "with 3–5 years of experience", "Experienced": "using your professional experience"}.get(level, "in your current experience")
    questions = []
    for i in range(count):
        topic = topics[i % len(topics)]
        if interview_type == "Technical Interview":
            base = f"For a {role} role, explain {topic.lower()}. What approach would you take and why?"
        elif interview_type in {"HR Interview", "Behavioral Interview"}:
            base = f"Describe a real situation related to {topic.lower()}. What actions did you take, and what was the outcome?"
        elif interview_type == "Communication Interview":
            base = f"Explain {topic.lower()} to a colleague who is new to the role. What would you say first?"
        else:
            article = "an" if role[:1].lower() in "aeiou" else "a"
            base = f"In {article} {role} role, how would you handle {topic.lower()}? Explain the steps you would take."
        if i < len(topics):
            questions.append(f"{base} Keep your experience level in mind ({exp}) and give a concrete example where possible.")
        elif i % 3 == 1:
            questions.append(f"What tradeoffs would you consider when {topic} in a {role} role at {difficulty.lower()} level?")
        else:
            questions.append(f"How would you approach {topic} as a {role}? Explain your steps and how you would know the result worked.")
    return questions


def evaluate_interview(
    questions: list[str],
    answers: list[str],
    role: str,
    is_it: bool,
    answer_modes: list[str] | None = None,
    speech_metrics: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    evaluations = []
    category_totals = {"role_knowledge": [], "relevance": [], "communication": [], "problem_solving": [], "professionalism": []}
    communication_assessed = False
    spoken_count = 0
    written_count = 0
    collected_speech_metrics = []
    role_terms = set(re.findall(r"[a-z0-9+#.]+", role.lower()))
    for question, answer in zip(questions, answers):
        answer_index = len(evaluations)
        mode = answer_modes[answer_index] if answer_modes and answer_index < len(answer_modes) else "written"
        metrics = speech_metrics[answer_index] if speech_metrics and answer_index < len(speech_metrics) else {}
        text = (answer or "").strip()
        words = re.findall(r"\b[\w+#.-]+\b", text.lower())
        wordset = set(words)
        sentence_count = max(1, len(re.findall(r"[.!?]+", text)))
        q_terms = {t for t in re.findall(r"[a-z0-9+#.]+", question.lower()) if len(t) > 4}
        overlap = len(q_terms & wordset)
        relevance = min(100, 35 + overlap * 12) if words else 0
        detail = min(100, 20 + len(words) * 2.2)
        structure = min(100, (20 if any(term in wordset for term in ("because", "so", "result", "first", "then", "finally")) else 0) + min(65, sentence_count * 15) + min(15, len(words) / 5)) if words else 0
        reasoning = min(100, 20 + sum(term in wordset for term in ("because", "therefore", "tradeoff", "measure", "test", "result", "impact", "example")) * 12 + min(35, len(words))) if words else 0
        correctness = min(100, 25 + detail * .55 + len((role_terms - {"engineer", "developer", "analyst", "executive", "support"}) & wordset) * 7) if words else 0
        communication_score = round(min(100, structure * .7 + (100 if len(words) >= 8 else len(words) * 12) * .3))
        if words:
            communication_assessed = True
            spoken_count += mode == "spoken"
            written_count += mode != "spoken"
        scores = {"role_knowledge": round(correctness), "relevance": round(relevance), "communication": communication_score, "problem_solving": round(reasoning), "professionalism": round(min(100, structure * .65 + min(35, len(words) * 2))) }
        for key, val in scores.items(): category_totals[key].append(val)
        missing = []
        if len(words) < 25: missing.append("Add a specific example and enough detail to show your approach.")
        if not any(term in wordset for term in ("result", "impact", "improved", "reduced", "learned")): missing.append("State the outcome or what you learned.")
        feedback = "Your answer addresses the prompt." if relevance >= 60 else "Connect your answer more directly to the question."
        if len(words) < 25: feedback += " Add concrete steps, an example, and the outcome."
        if words and not any(term in wordset for term in ("because", "first", "then", "result", "example")): feedback += " A Situation–Action–Result structure can make the explanation easier to follow."
        stronger = text if len(words) >= 25 else (f"A stronger response would directly address {question.rstrip('?')}, explain the steps you took, give a concrete example, and state the measurable result or lesson.")
        follow_up = "What specific result did you achieve, and what would you change if you handled that situation again?" if words and (len(words) < 45 or not any(term in wordset for term in ("result", "impact", "improved"))) else None
        if mode == "spoken" and words:
            filler_count = int(metrics.get("filler_count") or 0)
            duration_seconds = float(metrics.get("duration_seconds") or 0)
            word_count = int(metrics.get("word_count") or len(words))
            if duration_seconds > 0:
                collected_speech_metrics.append({"question_index": answer_index, "duration_seconds": round(duration_seconds, 1), "word_count": word_count, "estimated_words_per_minute": round(word_count * 60 / duration_seconds), "filler_count": filler_count})
            feedback += " This response was transcribed from spoken input; review the transcript for recognition errors."
        evaluations.append({"question": question, "score_out_of_10": round(sum(scores.values()) / 50, 1), "scores": scores, "feedback": feedback, "missing_points": missing, "stronger_answer_guidance": stronger, "follow_up_question": follow_up, "communication_basis": "spoken transcript" if mode == "spoken" else "written communication"})
    averages = {k: round(sum(vals) / len(vals)) if vals else 0 for k, vals in category_totals.items()}
    communication_value: int | str = averages["communication"] if communication_assessed else "Not assessed"
    overall = round(averages["role_knowledge"] * .30 + averages["relevance"] * .25 + (averages["communication"] if communication_assessed else 0) * .20 + averages["problem_solving"] * .15 + averages["professionalism"] * .10)
    communication_basis = "spoken transcript" if spoken_count and not written_count else "written communication" if written_count and not spoken_count else "spoken transcript and written communication" if spoken_count else "not assessed"
    communication_note = (
        f"Communication feedback is based on {communication_basis}. Spoken pace and filler counts are shown as descriptive signals only and do not lower the score. Transcription may contain errors. Accent and native language are not measures of communication ability."
        if communication_assessed else "Communication was not assessed because no usable answer text was available. Accent and native language are not measures of communication ability."
    )
    return {"overall_score": overall, "category_scores": {"role_knowledge": averages["role_knowledge"], "answer_relevance": averages["relevance"], "communication_clarity": communication_value, "problem_solving": averages["problem_solving"], "professionalism": averages["professionalism"]}, "question_evaluations": evaluations, "feedback": evaluations, "speech_metrics": collected_speech_metrics, "scoring_note": "Scores use a documented heuristic rubric based on answer relevance, detail, structure, reasoning indicators, and outcome evidence. They are guidance, not a validated hiring assessment.", "communication_note": communication_note, "recommended_topics": ["Use specific examples", "Explain actions and reasoning", "State results and lessons learned"]}
