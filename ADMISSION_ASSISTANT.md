# EduAdda Admission Assistant

## Architecture

The authenticated React chat widget sends a question, selected course interests, and the last eight turns to FastAPI. The API adds the signed-in student's saved qualification and budget, retrieves relevant passages from the local admission knowledge base, filters institution program records, and calls the configured server-side LLM endpoint when `LLM_API_URL` and `LLM_API_KEY` are set. If the LLM is unavailable, a deterministic guidance fallback answers common course, application, fee, scholarship, eligibility, and placement questions without inventing college-specific facts.

The LLM key stays in backend configuration. Conversation history is held in browser memory for the current session and is not written to the database. When a provider is configured, retrieved document passages and the student's saved qualification/budget are sent to it with the question; administrators are warned not to upload student personal data.

To enable conversational generation, set backend `LLM_API_URL`, `LLM_API_KEY`, and `LLM_MODEL` to an OpenAI-compatible chat-completions provider. These settings are currently empty in this workspace, so the app uses its deterministic fallback and local document retrieval until a provider is configured.

## Knowledge base

`admission_knowledge_documents` in the existing SQLite database stores extracted text plus title, institution, category, academic year, source URL, original filename, uploader, and upload time. Admins can upload PDF, DOCX, or TXT references, review the metadata, and remove outdated documents. The uploaded binary is not retained; searchable text is capped at 2 MB per document.

Retrieval splits documents into paragraphs and ranks them by query term overlap, with a minimum confidence threshold. Up to four passages are sent to the assistant and returned as citations. This is a lightweight lexical RAG stage; it does not currently use embeddings, OCR, or live web search. Scanned PDFs without an extractable text layer are rejected.

## API

- `GET /api/v1/admissions/courses` returns the course categories used by search and suggestions.
- `POST /api/v1/admissions/assistant` accepts the question, selected courses, and recent conversation turns; returns an answer, eligible program matches, source passages, and engine name.
- `POST /api/v1/admissions/knowledge` lets admins add a dated reference document.
- `GET /api/v1/admissions/knowledge` lists reference metadata for admins.
- `DELETE /api/v1/admissions/knowledge/{id}` removes a reference document.
- Existing `GET/POST /api/v1/admissions/programs` endpoints manage institution-specific program records.

## Accuracy boundaries

Course descriptions and typical durations in the no-LLM fallback are general guidance. Institution eligibility, recognition, fees, deadlines, scholarships, facilities, and placement statistics are only reported from program records or uploaded references. Admin-provided references are surfaced with their year and source URL where supplied; they are not independently verified by the app. Institution program records currently have no source URL or academic-year fields, so administrators should add the matching notice to the knowledge base for cited answers.

The current database is SQLite to match the existing application deployment. A switch to MongoDB or vector search would require an explicit infrastructure change and data migration.
