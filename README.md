# AI-Adaptive Onboarding Engine

This project analyzes a candidate resume against a target job description, estimates skill and experience levels, identifies the skill gap, and maps that gap to a grounded learning pathway using only the internal course catalog.

## What the app now demonstrates

- **Intelligent parsing**: Extracts catalog-aligned skills from the resume and JD, plus inferred proficiency levels and detected years of experience when present.
- **Dynamic mapping**: Builds a gap list from current vs target proficiency and recommends only catalog-approved courses.
- **Functional interface**: React UI supports pasted input plus uploaded `.txt`, `.md`, `.docx`, and `.pdf` documents.
- **Reasoning trace**: The UI shows detected evidence, gap severity, pathway rationale, and a step-by-step reasoning trace.

## Honest architecture summary

1. **Input handling**: The frontend accepts pasted text or uploaded files and sends a JSON payload to FastAPI.
2. **Document parsing**: The backend decodes text, DOCX, and PDF uploads before analysis.
3. **Skill extraction**: A deterministic parser matches skills and experience clues against the supported vocabulary derived from the course catalog.
4. **Gap analysis**: Resume skill levels are compared against JD target levels to produce prioritized skill gaps.
5. **Adaptive pathing**: Recommendations are selected only from `backend/catalog.json`, so no out-of-catalog courses can appear.

## Running locally

### Prerequisites

- Docker and Docker Compose, or
- Python 3.11+ and Node 18+

### Docker

```bash
docker-compose up --build
```

Frontend: `http://localhost:5173`
Backend: `http://localhost:8000`

### Manual setup

Backend:

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

## Dependencies

- **Backend**: FastAPI, Pydantic, PyPDF
- **Frontend**: React, Vite, Lucide icons
- **Catalog data**: `backend/catalog.json`

## Current limitations

- Skill extraction is grounded and reliable, but still vocabulary-driven. If the JD mentions skills outside the supported catalog vocabulary, they will not be mapped well.
- PDF parsing depends on `pypdf` being installed.
- The current codebase is deterministic-first. If you want a stronger “AI-driven” story for judging, you should layer model-based enrichment on top of the grounded pipeline instead of replacing it.
