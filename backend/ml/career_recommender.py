from __future__ import annotations

import re
from typing import Any, Dict, List

ROLES = {
    "AI/ML Engineer": {
        "skills": ["python", "machine learning", "scikit-learn", "pandas", "numpy", "statistics", "deep learning"],
        "certs": ["Machine Learning Specialization", "NLP & Data Pipelines"],
        "projects": ["Build a model evaluation dashboard", "Deploy a small prediction API"],
        "roadmap": {"beginner": ["Python and data structures", "NumPy, Pandas, and statistics"], "intermediate": ["Data preprocessing and exploratory analysis", "Machine learning with model evaluation"], "advanced": ["Deep learning and NLP", "Deploy models and learn MLOps basics"]},
    },
    "Python Developer": {
        "skills": ["python", "sql", "git", "rest api", "django", "fastapi"],
        "certs": ["Python programming foundations", "API development fundamentals"],
        "projects": ["Create a tested REST API", "Build a database-backed web service"],
        "roadmap": {"beginner": ["Python fundamentals and data structures", "Git and unit testing"], "intermediate": ["REST APIs with FastAPI or Django", "SQL, data modeling, and authentication"], "advanced": ["Background jobs and caching", "Containerize and deploy a production-style service"]},
    },
    "Data Analyst": {
        "skills": ["sql", "python", "excel", "power bi", "tableau", "statistics", "data analysis"],
        "certs": ["SQL analytics foundations", "Power BI or Tableau fundamentals"],
        "projects": ["Create a business KPI dashboard", "Analyze a public dataset and write findings"],
        "roadmap": {"beginner": ["Spreadsheets and descriptive statistics", "SQL filters, joins, and aggregations"], "intermediate": ["Data cleaning with Python and Pandas", "Build dashboards and explain insights"], "advanced": ["Experiment analysis and forecasting", "Publish an end-to-end analytics portfolio"]},
    },
    "Data Scientist": {
        "skills": ["python", "sql", "pandas", "numpy", "statistics", "machine learning", "scikit-learn"],
        "certs": ["Applied statistics", "Machine learning foundations"],
        "projects": ["Build a reproducible classification study", "Create a model card and evaluation report"],
        "roadmap": {"beginner": ["Python, SQL, and data structures", "Probability, statistics, NumPy, and Pandas"], "intermediate": ["Exploratory analysis and feature engineering", "Supervised learning and model validation"], "advanced": ["Experiment design and model interpretation", "Deploy and monitor a reproducible model"]},
    },
    "Full-Stack Developer": {
        "skills": ["javascript", "react", "html", "css", "fastapi", "sql", "git", "rest api"],
        "certs": ["Modern Web Engineering", "REST APIs and Databases"],
        "projects": ["Build an accessible full-stack application", "Deploy an authenticated CRUD service"],
        "roadmap": {"beginner": ["HTML, CSS, JavaScript, and Git", "React components and state"], "intermediate": ["REST API integration and authentication", "SQL schema design and CRUD"], "advanced": ["Testing, performance, and deployment", "Build and document a full-stack capstone"]},
    },
    "Frontend Developer": {
        "skills": ["javascript", "typescript", "react", "html", "css", "git"],
        "certs": ["Frontend accessibility foundations", "Modern JavaScript and React"],
        "projects": ["Build a responsive accessible portfolio", "Create a data-rich React interface"],
        "roadmap": {"beginner": ["Semantic HTML and modern CSS", "JavaScript and Git fundamentals"], "intermediate": ["React, state, routing, and TypeScript", "Accessibility and responsive testing"], "advanced": ["Performance profiling and frontend testing", "Ship a polished production-style app"]},
    },
    "Backend Developer": {
        "skills": ["python", "java", "sql", "rest api", "docker", "git"],
        "certs": ["Backend API design", "Database fundamentals"],
        "projects": ["Build a secure REST API", "Add observability and background processing"],
        "roadmap": {"beginner": ["One backend language and Git", "HTTP, SQL, and data structures"], "intermediate": ["API validation, authentication, and testing", "Database indexes and transactions"], "advanced": ["Caching, queues, and observability", "Containerize and deploy a service"]},
    },
    "Cloud Engineer": {
        "skills": ["linux", "aws", "azure", "docker", "kubernetes", "python"],
        "certs": ["Cloud fundamentals for a selected provider", "Linux and container fundamentals"],
        "projects": ["Deploy a monitored web service", "Automate infrastructure in a sandbox account"],
        "roadmap": {"beginner": ["Linux, networking, and scripting", "Cloud concepts and identity basics"], "intermediate": ["Containers, CI/CD, and infrastructure as code", "Logging, monitoring, and backups"], "advanced": ["Kubernetes and reliability patterns", "Build a secure cloud deployment portfolio"]},
    },
    "Software Engineer": {
        "skills": ["python", "java", "sql", "git", "rest api"],
        "certs": ["Data structures and algorithms", "Software testing fundamentals"],
        "projects": ["Build a tested application with clear design", "Contribute to a collaborative codebase"],
        "roadmap": {"beginner": ["Programming fundamentals and Git", "Data structures and problem solving"], "intermediate": ["OOP, SQL, APIs, and testing", "Debugging and software design"], "advanced": ["System design and performance basics", "Deliver and document a team-style capstone"]},
    },
    "Java Developer": {"skills": ["java", "sql", "spring", "rest api", "git"], "certs": ["Java programming foundations", "Spring API fundamentals"], "projects": ["Build a Spring REST service", "Create a tested Java application"], "roadmap": {"beginner": ["Java syntax, OOP, and collections", "Git and unit testing"], "intermediate": ["SQL and Spring REST APIs", "Validation, security, and integration tests"], "advanced": ["Performance and concurrency basics", "Deploy a documented service"]}},
    "DevOps Engineer": {"skills": ["linux", "docker", "kubernetes", "ci/cd", "cloud", "python"], "certs": ["Linux and containers", "Cloud operations foundations"], "projects": ["Build a CI/CD pipeline", "Deploy a monitored container service"], "roadmap": {"beginner": ["Linux, shell, and networking", "Git and container basics"], "intermediate": ["CI/CD and infrastructure as code", "Monitoring, secrets, and deployments"], "advanced": ["Kubernetes and reliability", "Automate a production-style delivery workflow"]}},
    "Cybersecurity Analyst": {"skills": ["security", "linux", "networking", "incident response", "siem", "python"], "certs": ["Security fundamentals", "Incident response foundations"], "projects": ["Create a security incident playbook", "Analyze a sample log dataset"], "roadmap": {"beginner": ["Networking and operating system fundamentals", "Security principles and identity"], "intermediate": ["Log analysis and vulnerability triage", "Incident handling and documentation"], "advanced": ["Threat detection and response exercises", "Build a defensive security portfolio"]}},
    "Network Engineer": {"skills": ["networking", "routing", "switching", "linux", "security"], "certs": ["Networking fundamentals", "Network operations and security"], "projects": ["Document a segmented network lab", "Create an outage diagnosis runbook"], "roadmap": {"beginner": ["TCP/IP, DNS, and subnetting", "Routing and switching foundations"], "intermediate": ["Monitoring and troubleshooting", "Firewalling and secure segmentation"], "advanced": ["Redundancy and high availability", "Design and document a resilient network"]}},
    "Database Administrator": {"skills": ["sql", "database", "postgresql", "backup", "performance"], "certs": ["SQL and data modeling", "Database operations foundations"], "projects": ["Tune and document a sample database", "Practice a backup and restore plan"], "roadmap": {"beginner": ["SQL and relational modeling", "Transactions and access control"], "intermediate": ["Indexes, query plans, and backups", "Monitoring and recovery"], "advanced": ["Replication and availability", "Plan a safe schema migration"]}},
    "UI/UX Designer": {"skills": ["user research", "prototyping", "accessibility", "figma", "design systems"], "certs": ["UX research foundations", "Accessibility design fundamentals"], "projects": ["Create and test an accessible prototype", "Document a small design system"], "roadmap": {"beginner": ["Research and interaction design basics", "Wireframes and prototyping"], "intermediate": ["Usability testing and accessibility", "Design systems and handoff"], "advanced": ["Measure usability outcomes", "Build a research-backed case study"]}},
    "QA Engineer": {"skills": ["testing", "test automation", "api testing", "sql", "bug reporting"], "certs": ["Software testing fundamentals", "API test automation"], "projects": ["Create a risk-based test plan", "Automate a sample API test suite"], "roadmap": {"beginner": ["Testing concepts and defect reports", "Test design and boundary cases"], "intermediate": ["API and UI test automation", "CI quality gates and regression testing"], "advanced": ["Reliability and performance testing", "Design a maintainable test strategy"]}},
    "Business Intelligence Analyst": {"skills": ["sql", "power bi", "tableau", "data modeling", "data visualization"], "certs": ["SQL analytics foundations", "Power BI or Tableau fundamentals"], "projects": ["Build a KPI dashboard with definitions", "Create a documented data model"], "roadmap": {"beginner": ["SQL, spreadsheets, and KPI concepts", "Data visualization fundamentals"], "intermediate": ["Data modeling and dashboard design", "Data quality and stakeholder reporting"], "advanced": ["Governance and advanced analytics", "Deliver an end-to-end BI portfolio"]}},
    "Business Analyst": {"skills": ["requirements", "stakeholder management", "process analysis", "excel", "sql"], "certs": ["Business analysis foundations", "Requirements and process modeling"], "projects": ["Map and improve a sample business process", "Write requirements and acceptance criteria"], "roadmap": {"beginner": ["Stakeholder interviews and documentation", "Process mapping and spreadsheets"], "intermediate": ["Requirements validation and use cases", "SQL and data interpretation"], "advanced": ["Change impact and solution evaluation", "Deliver a business analysis case study"]}},
    "HR Executive": {"skills": ["recruitment", "onboarding", "hr operations", "communication", "confidentiality"], "certs": ["HR operations foundations", "Recruitment and onboarding"], "projects": ["Draft an onboarding checklist", "Create a structured interview workflow"], "roadmap": {"beginner": ["HR operations and employee lifecycle", "Professional communication and confidentiality"], "intermediate": ["Recruitment coordination and onboarding", "Employee engagement and issue handling"], "advanced": ["People metrics and process improvement", "Build an HR operations portfolio"]}},
    "Recruiter": {"skills": ["sourcing", "screening", "candidate experience", "communication", "recruitment"], "certs": ["Recruitment foundations", "Structured interviewing"], "projects": ["Build a sourcing plan for a sample role", "Create a candidate communication workflow"], "roadmap": {"beginner": ["Role intake and candidate screening", "Fair and structured interviews"], "intermediate": ["Sourcing strategy and pipeline metrics", "Candidate experience and coordination"], "advanced": ["Workforce planning and hiring analytics", "Create a recruitment improvement case study"]}},
    "Digital Marketing Executive": {"skills": ["seo", "sem", "social media", "analytics", "content marketing"], "certs": ["Digital marketing fundamentals", "Web analytics foundations"], "projects": ["Plan and measure a small campaign", "Create an SEO content brief"], "roadmap": {"beginner": ["Audience research and marketing channels", "SEO and content fundamentals"], "intermediate": ["Campaign planning and analytics", "Paid media and conversion measurement"], "advanced": ["Experimentation and attribution basics", "Build a results-backed campaign portfolio"]}},
    "Sales Executive": {"skills": ["sales", "prospecting", "negotiation", "communication", "crm"], "certs": ["Consultative selling foundations", "CRM pipeline fundamentals"], "projects": ["Create a prospect qualification playbook", "Practice an ethical sales discovery plan"], "roadmap": {"beginner": ["Product knowledge and customer discovery", "CRM and sales pipeline basics"], "intermediate": ["Objection handling and negotiation", "Forecasting and follow-up"], "advanced": ["Account planning and ethical targets", "Build a measurable sales portfolio"]}},
    "Customer Support Executive": {"skills": ["customer service", "communication", "problem solving", "ticketing", "empathy"], "certs": ["Customer service foundations", "Support operations and ticketing"], "projects": ["Write an escalation and response guide", "Create a sample support knowledge base"], "roadmap": {"beginner": ["Active listening and clear communication", "Ticket handling and customer privacy"], "intermediate": ["De-escalation and issue ownership", "Escalations and satisfaction measures"], "advanced": ["Support quality and process improvement", "Build a customer support portfolio"]}},
    "Accountant": {"skills": ["accounting", "bookkeeping", "gst", "reconciliation", "excel"], "certs": ["Accounting fundamentals", "Tax and reconciliation basics"], "projects": ["Prepare sample reconciliations and statements", "Document a month-end close checklist"], "roadmap": {"beginner": ["Journal entries, ledgers, and statements", "Spreadsheet accuracy and controls"], "intermediate": ["Reconciliation and applicable tax basics", "Financial reporting and accounting software"], "advanced": ["Close processes and variance analysis", "Build an accounting work sample portfolio"]}},
    "Financial Analyst": {"skills": ["financial analysis", "forecasting", "excel", "accounting", "modeling"], "certs": ["Financial modeling foundations", "Forecasting and variance analysis"], "projects": ["Build a documented financial forecast", "Analyze sample financial statements"], "roadmap": {"beginner": ["Accounting and financial statements", "Spreadsheet modeling fundamentals"], "intermediate": ["Forecasting and variance analysis", "Cash flow and scenario planning"], "advanced": ["Model review and risk communication", "Build an evidence-based analysis portfolio"]}},
    "Operations Executive": {"skills": ["operations", "process improvement", "planning", "communication", "excel"], "certs": ["Operations management foundations", "Process improvement basics"], "projects": ["Map and improve an operational workflow", "Create a service-level tracker"], "roadmap": {"beginner": ["Process mapping and operational metrics", "Planning and spreadsheet basics"], "intermediate": ["Issue handling and resource coordination", "Quality controls and process improvement"], "advanced": ["Capacity planning and service reliability", "Document a measurable operations case study"]}},
    "Business Development Executive": {"skills": ["business development", "market research", "sales", "negotiation", "communication"], "certs": ["Business development foundations", "Market research basics"], "projects": ["Research and qualify a sample market", "Draft a partnership proposal"], "roadmap": {"beginner": ["Market research and opportunity qualification", "Business communication and CRM"], "intermediate": ["Partnership proposals and negotiation", "Pipeline and growth metrics"], "advanced": ["Market expansion and commercial risk", "Build a partnership case study"]}},
    "Content Writer": {"skills": ["writing", "editing", "research", "seo", "storytelling"], "certs": ["Content writing foundations", "SEO content fundamentals"], "projects": ["Create a researched article portfolio", "Draft an audience-focused content plan"], "roadmap": {"beginner": ["Research, outlining, and clear writing", "Editing and audience awareness"], "intermediate": ["Content strategy and SEO", "Editorial workflow and fact checking"], "advanced": ["Content performance and optimization", "Build a varied professional portfolio"]}},
    "Project Coordinator": {"skills": ["project coordination", "planning", "communication", "risk tracking", "documentation"], "certs": ["Project coordination foundations", "Agile project practices"], "projects": ["Create a milestone and risk tracker", "Document a project status workflow"], "roadmap": {"beginner": ["Project plans, milestones, and notes", "Stakeholder communication"], "intermediate": ["Dependencies, risks, and scope changes", "Agile coordination and status reporting"], "advanced": ["Delivery metrics and improvement", "Build a project coordination portfolio"]}},
    "Entrepreneur": {"skills": ["entrepreneurship", "market research", "business planning", "sales", "financial planning"], "certs": ["Entrepreneurship foundations", "Business model and finance basics"], "projects": ["Validate a customer problem with interviews", "Prepare a business model and budget"], "roadmap": {"beginner": ["Customer problems and market research", "Business models and basic finance"], "intermediate": ["Testing assumptions and early sales", "Operations and customer feedback"], "advanced": ["Growth, risk, and sustainable planning", "Create a validated venture plan"]}},
}


def _normalize(value: str) -> str:
    return re.sub(r"\s+", " ", (value or "").strip().lower())


def _roadmap_project_ideas(role: str, config: Dict[str, Any]) -> List[str]:
    existing = list(config["projects"])
    stages = config["roadmap"]
    ideas = [
        f"Create a {role} case study applying {stages['beginner'][0]} to a realistic task.",
        f"Build a portfolio exercise using {stages['intermediate'][0]} and document your decisions.",
        f"Complete a capstone combining {stages['advanced'][0]} with a measurable outcome.",
        f"Add quality checks to a {role} project: document assumptions, test edge cases, and record limitations.",
        f"Present a {role} project with its goal, process, results, and next steps.",
    ]
    return list(dict.fromkeys([*existing, *ideas]))[:7]


def recommend_careers(skills: List[str], interests: List[str], goal: str) -> List[Dict[str, Any]]:
    tokens = {_normalize(value) for value in (skills + interests + [goal]) if value and value.strip()}
    recommendations = []
    role_goal = _normalize(goal)
    for role, config in ROLES.items():
        required = config["skills"]
        matched = [skill for skill in required if any(skill in token or token in skill for token in tokens)]
        gaps = [skill for skill in required if skill not in matched]
        score = round(100 * len(matched) / max(len(required), 1) + (15 if role_goal and role_goal == _normalize(role) else 0), 1)
        score = min(100, score)
        recommendations.append({
            "role": role,
            "match_score": score,
            "why_recommended": f"{len(matched)} of {len(required)} role skills were detected in the resume or profile.",
            "matched_skills": matched,
            "skill_gaps": gaps,
            "required_technologies": required,
            "certifications": config["certs"],
            "suggested_projects": config["projects"],
            "expected_skill_level": "Early career; build evidence through projects and practical work.",
            "next_steps": [f"Practice {skill} with a small project" for skill in gaps[:3]] or ["Strengthen one portfolio project and document its results."],
            "roadmap": config["roadmap"],
        })
    recommendations.sort(key=lambda row: row["match_score"], reverse=True)
    return recommendations


def generate_career_roadmap(
    target_role: str,
    skills: List[str],
    completed_topics: List[str] | None = None,
    completed_project_ids: List[str] | None = None,
) -> Dict[str, Any]:
    if target_role not in ROLES:
        raise ValueError(f"No learning roadmap is available for {target_role}")
    role = target_role
    config = ROLES[role]
    skill_tokens = {_normalize(skill) for skill in skills}
    completed = {_normalize(topic) for topic in (completed_topics or [])}
    completed_projects = set(completed_project_ids or [])
    project_ideas = _roadmap_project_ideas(role, config)
    why = {
        "beginner": "Build prerequisites that support the next stage.",
        "intermediate": "Apply foundations to role-specific tools and workflows.",
        "advanced": "Practice production-level judgment and end-to-end delivery.",
    }
    roadmap: Dict[str, List[Dict[str, Any]]] = {}
    for level, topics in config["roadmap"].items():
        roadmap[level] = []
        for index, topic in enumerate(topics):
            topic_id = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")
            topic_key = _normalize(topic)
            done = topic_key in completed
            roadmap[level].append({
                "id": topic_id,
                "topic": topic,
                "why_important": why[level],
                "prerequisites": [] if level == "beginner" and index == 0 else ["Complete the earlier roadmap topic"],
                "learning_objectives": [f"Explain the core ideas in {topic}", f"Apply {topic} in a practical exercise"],
                "resources": ["Official documentation", "A guided tutorial or course from a reputable provider"],
                "practical_exercises": [f"Complete a small exercise using {topic}"],
                "suggested_projects": config["projects"][:1],
                "estimated_duration": "1-3 weeks, depending on prior experience and weekly study time",
                "status": "completed" if done else "pending",
            })
    all_topics = [topic for level_topics in roadmap.values() for topic in level_topics]
    completion = round(100 * sum(topic["status"] == "completed" for topic in all_topics) / max(len(all_topics), 1))
    return {
        "target_role": role,
        "detected_skills": sorted(skill_tokens),
        "skill_gaps": [skill for skill in config["skills"] if not any(skill in token or token in skill for token in skill_tokens)],
        "roadmap": roadmap,
        "projects": [
            {
                "id": re.sub(r"[^a-z0-9]+", "-", project.lower()).strip("-"),
                "name": project,
                "status": "completed" if re.sub(r"[^a-z0-9]+", "-", project.lower()).strip("-") in completed_projects else "pending",
            }
            for project in project_ideas
        ],
        "certifications": config["certs"],
        "completion_percentage": completion,
        "total_topics": len(all_topics),
        "completed_topics": sum(topic["status"] == "completed" for topic in all_topics),
    }
