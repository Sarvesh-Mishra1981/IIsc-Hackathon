from typing import List, Optional

from pydantic import BaseModel


class DocumentPayload(BaseModel):
    name: str
    content_base64: str


class ParseRequest(BaseModel):
    resume_text: str = ""
    jd_text: str = ""
    resume_file: Optional[DocumentPayload] = None
    jd_file: Optional[DocumentPayload] = None


class SkillSignal(BaseModel):
    skill: str
    level: str
    years: Optional[float] = None
    evidence: str
    importance: Optional[str] = None


class SkillGap(BaseModel):
    skill: str
    current_level: str
    target_level: str
    priority: str
    explanation: str


class CourseRecommendation(BaseModel):
    course_id: str
    course_name: str
    difficulty: str
    duration_hours: int
    targeted_skills: List[str]
    reasoning: str


class PathwayResponse(BaseModel):
    extracted_user_skills: List[SkillSignal]
    extracted_jd_skills: List[SkillSignal]
    skill_gaps: List[SkillGap]
    recommendations: List[CourseRecommendation]
    reasoning_trace: List[str]
