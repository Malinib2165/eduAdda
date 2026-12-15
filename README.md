# EduAdda – AI-Powered Education & Career Intelligence Platform

AI-Powered platform transforming student education, career planning, and placement preparation.

Full-stack platform built with **FastAPI**, **SQLAlchemy (SQLite)**, **Scikit-learn**, and **React (Vite + Tailwind CSS + Recharts)** supporting **Student**, **Institution**, and **Admin** roles.

## Quick Start

### Backend
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m ml.train_performance
uvicorn app.main:app --reload --port 8000
```

The API is available at http://127.0.0.1:8000 and the interactive documentation at
http://127.0.0.1:8000/docs.

Scanned PDF OCR additionally needs the Tesseract OCR application installed on the backend host and available on `PATH`. Text-based PDFs and DOCX files work without OCR. Legacy `.doc` files are not supported; convert them to DOCX or PDF.

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Admission Assistant

The assistant architecture, knowledge-base workflow, and accuracy limits are documented in [ADMISSION_ASSISTANT.md](ADMISSION_ASSISTANT.md). To enable conversational AI, configure `LLM_API_URL`, `LLM_API_KEY`, and `LLM_MODEL` in the backend environment. Without a provider, the app uses local grounded guidance and retrieves matching admin-uploaded reference passages.
