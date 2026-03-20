from pydantic import BaseModel
from typing import List

class ParseRequest(BaseModel):
    resume_text: str
    jd_text: str

class CourseRecommendation(BaseModel):
    course_id: str
    course_name: str
    reasoning: str

class PathwayResponse(BaseModel):
    extracted_user_skills: List[str]
    extracted_jd_skills: List[str]
    skill_gaps: List[str]
    recommendations: List[CourseRecommendation]
