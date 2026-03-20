import json
import os
import re
from google import genai
from models import PathwayResponse, CourseRecommendation

try:
    client = genai.Client()
except Exception:
    client = None

CATALOG_PATH = os.path.join(os.path.dirname(__file__), "catalog.json")
with open(CATALOG_PATH, "r") as f:
    CATALOG = json.load(f)

def generate_pathway(resume_text: str, jd_text: str) -> PathwayResponse:
    if not client:
        return generate_mock_pathway(resume_text, jd_text)
        
    catalog_str = json.dumps(CATALOG, indent=2)
    
    prompt = f"""
    You are an AI-Adaptive Onboarding Engine. Analyze the user's Resume and the target Job Description to identify skill gaps.
    Then, recommend courses from the provided Course Catalog to bridge the gaps.
    
    Resume:
    {resume_text}
    
    Job Description:
    {jd_text}
    
    Course Catalog:
    {catalog_str}
    
    Return a JSON response strictly adhering to this schema:
    {{
        "extracted_user_skills": ["skill1", "skill2"],
        "extracted_jd_skills": ["skill1", "skill2", "skill3"],
        "skill_gaps": ["skill3"],
        "recommendations": [
            {{
                "course_id": "c_ds_101",
                "course_name": "Introduction to Data Science",
                "reasoning": "Reason why this course bridges the identified skill gap."
            }}
        ]
    }}
    CRITICAL: The recommendations MUST only use course_id values present in the provided Course Catalog to ensure zero hallucinations.
    """
    
    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
        )
        
        text = response.text
        json_match = re.search(r"```json\n(.*?)\n```", text, re.DOTALL)
        if json_match:
            text = json_match.group(1)
        else:
            json_match = re.search(r"\{.*\}", text, re.DOTALL)
            if json_match:
                text = json_match.group(0)
                
        data = json.loads(text)
        
        valid_ids = {c["id"] for c in CATALOG}
        valid_recommendations = []
        for rec in data.get("recommendations", []):
            if rec.get("course_id") in valid_ids:
                valid_recommendations.append(CourseRecommendation(**rec))
                
        return PathwayResponse(
            extracted_user_skills=data.get("extracted_user_skills", []),
            extracted_jd_skills=data.get("extracted_jd_skills", []),
            skill_gaps=data.get("skill_gaps", []),
            recommendations=valid_recommendations
        )
    except Exception as e:
        print(f"Error calling LLM: {e}")
        return generate_mock_pathway(resume_text, jd_text)


def generate_mock_pathway(resume_text: str, jd_text: str) -> PathwayResponse:
    gaps = ["Python", "Machine Learning", "System Design"]
    recs = []
    added = set()
    for gap in gaps:
        for course in CATALOG:
            if gap in course.get("skills_taught", []) and course["id"] not in added:
                recs.append(CourseRecommendation(
                    course_id=course["id"],
                    course_name=course["title"],
                    reasoning=f"This course teaches {gap}, which is required by the JD but missing from the resume."
                ))
                added.add(course["id"])
                break
                
    return PathwayResponse(
        extracted_user_skills=["Data Entry", "Basic Math"],
        extracted_jd_skills=["Data Entry", "Basic Math", "Python", "Machine Learning", "System Design"],
        skill_gaps=gaps,
        recommendations=recs
    )
