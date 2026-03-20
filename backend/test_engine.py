from engine import generate_mock_pathway
import json
import os

def test_mock_pathway():
    resume = "I know basic math and data entry."
    jd = "Need someone who knows Python, Machine Learning, System Design, Data Entry and Basic Math."
    response = generate_mock_pathway(resume, jd)
    
    assert "Python" in response.skill_gaps
    assert "Machine Learning" in response.skill_gaps
    assert len(response.recommendations) > 0
    
    # Load valid IDs to ensure no hallucinations
    catalog_path = os.path.join(os.path.dirname(__file__), "catalog.json")
    with open(catalog_path, "r") as f:
        catalog = json.load(f)
    valid_ids = {c["id"] for c in catalog}
    
    for rec in response.recommendations:
        assert rec.course_id in valid_ids
        assert getattr(rec, "reasoning", None) is not None
