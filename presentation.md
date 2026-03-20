# Slide 1: Solution Overview
**Value Proposition**: Stop wasting experienced hires' time and stop overwhelming beginners. We deliver an adaptive onboarding engine that identifies role-specific skill gaps and personalizes the shortest grounded training roadmap needed for day-1 competency.
**Problem-Solving Approach**: Parse resume and JD inputs, infer current vs target proficiency, compute the delta, and securely map that delta to an internal course catalog with zero out-of-catalog recommendations.

---

# Slide 2: Architecture & Workflow
**System Design**: 
- **Frontend**: Premium React + Vite Single Page Application.
- **Backend**: Python FastAPI serving as the parsing and pathway engine.
- **Data Flow**: User Input / Upload -> FastAPI -> Document Parsing -> Skill Extraction -> Gap Analysis -> Catalog Cross-Reference -> JSON Output to UI.
**UI/UX Logic**: The interface highlights extracted skills, inferred experience levels, prioritized gaps, and the recommended learning sequence with a visible reasoning trace.

---

# Slide 3: Tech Stack & Models
- **Backend**: FastAPI, Pydantic, PyPDF.
- **Frontend**: React, Vite, Lucide React.
- **Tooling**: Pytest, Docker, Docker Compose.

---

# Slide 4: Algorithms & Training
**Skill-Extraction Logic**: 
- Deterministic parsing matches resume/JD text against a supported skill vocabulary, then infers experience level from years and context phrases.
**Adaptive Pathing Algorithm**: 
- The engine compares current vs target proficiency to create prioritized gaps.
- It then matches each gap to `skills_taught` in the internal catalog and groups overlapping gaps into shared recommendations.
- Because every recommendation is selected from `catalog.json`, the engine cannot hallucinate a course outside the approved catalog.

---

# Slide 5: Datasets & Metrics
**Datasets**: 
- A custom internal `catalog.json` spanning Data Science, SWE, Cloud, and soft skills to prove cross-domain coverage.
**Metrics for Efficiency**:
- **Grounding**: Recommendations are restricted to the approved course catalog.
- **Coverage**: The system reports both mapped gaps and gaps that remain uncovered by the current catalog.
- **Usability**: The UI supports uploads, visible gap severity, and a reasoning trace for judges.
