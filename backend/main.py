from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

try:
    from .engine import generate_pathway_from_request
    from .models import ParseRequest, PathwayResponse
except ImportError:
    from engine import generate_pathway_from_request
    from models import ParseRequest, PathwayResponse

app = FastAPI(title="AI-Adaptive Onboarding API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/analyze", response_model=PathwayResponse)
def analyze_skills(request: ParseRequest):
    try:
        return generate_pathway_from_request(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

@app.get("/api/health")
def health_check():
    return {"status": "ok"}
