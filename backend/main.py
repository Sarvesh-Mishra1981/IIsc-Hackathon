from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import ParseRequest, PathwayResponse
from engine import generate_pathway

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
    return generate_pathway(request.resume_text, request.jd_text)

@app.get("/api/health")
def health_check():
    return {"status": "ok"}
