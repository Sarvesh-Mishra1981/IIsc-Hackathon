# AI-Adaptive Onboarding Engine

An AI-driven, adaptive learning engine that parses a new hire's current capabilities from their resume and dynamically maps an optimized, personalized training pathway against a target job description. The application matches identified skill gaps with a custom course catalog and provides transparent reasoning traces.

## Minimum Required Features Implemented
- **Intelligent Parsing**: Extracts skills and experience levels using Gemini LLM.
- **Dynamic Mapping**: Generates a personalized learning pathway using gap analysis.
- **Functional Interface**: A beautiful, premium React web UI allowing users to input Resume and JD, and directly visualizes their custom roadmap.
- **Reasoning Trace**: The timeline directly explains exactly *why* a course was chosen, ensuring transparent decision-making.

## Setup Instructions

### Prerequisites
- Docker and Docker Compose installed.
- (Optional) Google Gemini API Key. If not provided, the engine will safely fallback to a robust mock generator to demonstrate pure UI and Logic without hallucinations.

### Running with Docker

1. Clone the repository and navigate to the directory.
2. If you have an API key, export it:
   ```bash
   export GEMINI_API_KEY="your-gemini-key"
   ```
3. Spin up the orchestrator:
   ```bash
   docker-compose up --build
   ```
4. The Frontend will be available at `http://localhost:5173` and the backend at `http://localhost:8000`.

## Architecture & High-Level Logic

1. **Backend (FastAPI)**: Receives the Resume and JD text. It loads the `catalog.json` containing predefined courses. It queries the Gemini API (or runs mock locally) asking for structured output.
2. **Skill Gap Analysis**: The logic explicitly compares extracted user skills against JD required skills to discover the exact delta (gap).
3. **Adaptive Pathing**: The algorithm only selects exact `course_id`s from the loaded catalog that have tags matching the identified gaps. It rigorously filters out hallucinations.
4. **Frontend (React/Vite)**: Visually orchestrates the user experience utilizing premium aesthetics, micro-animations, and clear timeline structures to explain the engine's reasoning.

## Datasets & Models
- **Models**: Google Gemini (`gemini-2.5-flash`) via `google-genai` library.
- **Datasets**: Mock customized course catalog created specifically to demonstrate strict compliance and "zero hallucinations".
