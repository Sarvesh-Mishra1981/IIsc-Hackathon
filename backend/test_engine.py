import base64
import json
import os

from engine import generate_pathway, generate_pathway_from_request
from models import DocumentPayload, ParseRequest


def test_deterministic_gap_analysis_uses_real_input():
    resume = "I have 3 years of Python and SQL experience. I built dashboards and automated reports."
    jd = "Need strong Python, Machine Learning, and System Design skills for a backend platform role."
    response = generate_pathway(resume, jd)

    user_skills = {skill.skill: skill for skill in response.extracted_user_skills}
    gap_skills = {gap.skill for gap in response.skill_gaps}

    assert user_skills["Python"].level in {"Intermediate", "Advanced"}
    assert "Machine Learning" in gap_skills
    assert "System Design" in gap_skills
    assert response.reasoning_trace
    assert response.recommendations

    catalog_path = os.path.join(os.path.dirname(__file__), "catalog.json")
    with open(catalog_path, "r", encoding="utf-8") as file_obj:
        catalog = json.load(file_obj)
    valid_ids = {c["id"] for c in catalog}

    for rec in response.recommendations:
        assert rec.course_id in valid_ids
        assert rec.targeted_skills
        assert rec.reasoning


def test_text_upload_payloads_are_supported():
    resume_payload = DocumentPayload(
        name="resume.txt",
        content_base64=base64.b64encode(
            b"Worked on React, JavaScript, and CSS for 2 years."
        ).decode("utf-8"),
    )
    jd_payload = DocumentPayload(
        name="jd.txt",
        content_base64=base64.b64encode(
            b"Looking for React, JavaScript, CSS, and CI/CD experience."
        ).decode("utf-8"),
    )

    response = generate_pathway_from_request(
        ParseRequest(resume_file=resume_payload, jd_file=jd_payload)
    )

    gap_skills = {gap.skill for gap in response.skill_gaps}
    assert "CI/CD" in gap_skills
    assert any(rec.course_id == "c_devops_101" for rec in response.recommendations)
