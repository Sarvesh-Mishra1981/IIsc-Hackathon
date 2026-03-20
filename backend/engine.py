import base64
import json
import os
import re
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Dict, Iterable, List, Optional
from xml.etree import ElementTree

try:
    from pypdf import PdfReader
except Exception:
    PdfReader = None

try:
    from .models import (
        CourseRecommendation,
        DocumentPayload,
        ParseRequest,
        PathwayResponse,
        SkillGap,
        SkillSignal,
    )
except ImportError:
    from models import (
        CourseRecommendation,
        DocumentPayload,
        ParseRequest,
        PathwayResponse,
        SkillGap,
        SkillSignal,
    )

CATALOG_PATH = os.path.join(os.path.dirname(__file__), "catalog.json")
with open(CATALOG_PATH, "r", encoding="utf-8") as file_obj:
    CATALOG = json.load(file_obj)

CATALOG_BY_ID = {course["id"]: course for course in CATALOG}
LEVEL_ORDER = {"missing": 0, "beginner": 1, "intermediate": 2, "advanced": 3}
DIFFICULTY_ORDER = {"Beginner": 1, "Intermediate": 2, "Advanced": 3}
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}
SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")

RESUME_LEVEL_HINTS = {
    "Advanced": [
        "advanced",
        "expert",
        "architected",
        "led",
        "owned",
        "mentored",
        "designed",
        "implemented",
    ],
    "Intermediate": [
        "intermediate",
        "built",
        "developed",
        "worked on",
        "hands-on",
        "production",
        "deployed",
    ],
    "Beginner": [
        "basic",
        "beginner",
        "familiar",
        "foundational",
        "exposure",
        "intro",
        "learning",
    ],
}

JD_LEVEL_HINTS = {
    "Advanced": [
        "expert",
        "advanced",
        "deep",
        "strong",
        "senior",
        "lead",
        "architect",
        "must have",
        "required",
    ],
    "Intermediate": [
        "experience with",
        "hands-on",
        "proficient",
        "solid understanding",
        "working knowledge",
        "practical",
    ],
    "Beginner": [
        "familiarity",
        "exposure",
        "basic understanding",
        "fundamentals",
        "introductory",
    ],
}

PREFERRED_HINTS = ("nice to have", "preferred", "bonus", "good to have", "plus")
MANUAL_SKILL_ALIASES = {
    "Python": ["python", "python3"],
    "Machine Learning": ["machine learning", "ml", "predictive modeling", "model development"],
    "System Design": ["system design", "software architecture", "distributed systems", "architecture"],
    "Cloud Computing": ["cloud computing", "cloud", "aws", "azure", "gcp"],
    "Communication": ["communication", "written communication", "verbal communication"],
    "Teamwork": ["teamwork", "collaboration", "cross-functional collaboration"],
    "Presentation": ["presentation", "storytelling", "presenting"],
    "SQL": ["sql", "structured query language", "querying", "postgresql", "mysql"],
    "Databases": ["database", "databases", "schema design", "relational database"],
    "NoSQL": ["nosql", "document database", "key value store"],
    "MongoDB": ["mongodb", "mongo"],
    "Data Engineering": ["data engineering", "etl", "pipelines", "data pipelines"],
    "Data Analysis": ["data analysis", "analytics", "analysis"],
    "Statistics": ["statistics", "statistical analysis", "hypothesis testing"],
    "React": ["react", "react.js", "reactjs"],
    "JavaScript": ["javascript", "js", "es6", "frontend scripting"],
    "Frontend Development": ["frontend", "front-end", "ui development", "web ui"],
    "CSS": ["css", "styling", "responsive design"],
    "DevOps": ["devops", "platform engineering", "release engineering"],
    "Docker": ["docker", "containers", "containerization"],
    "CI/CD": ["ci/cd", "cicd", "continuous integration", "continuous delivery", "pipeline"],
    "Automation": ["automation", "scripting", "workflow automation"],
    "Software Engineering": ["software engineering", "software development", "application development"],
    "Git": ["git", "version control", "github"],
    "Clean Code": ["clean code", "code quality", "refactoring"],
    "Microservices": ["microservices", "service-oriented architecture"],
    "Scalability": ["scalability", "scalable systems", "high scale"],
    "Infrastructure": ["infrastructure", "infra", "iac"],
}

def _build_skill_aliases() -> Dict[str, List[str]]:
    aliases: Dict[str, List[str]] = {}
    for course in CATALOG:
        for skill in course.get("skills_taught", []):
            aliases.setdefault(skill, []).append(skill.lower())

    for skill, values in MANUAL_SKILL_ALIASES.items():
        aliases.setdefault(skill, []).extend(value.lower() for value in values)

    deduped: Dict[str, List[str]] = {}
    for skill, values in aliases.items():
        unique_values = sorted({value.strip() for value in values if value.strip()}, key=len, reverse=True)
        deduped[skill] = unique_values
    return deduped


SKILL_ALIASES = _build_skill_aliases()
SKILL_PATTERNS = {
    skill: [re.compile(rf"(?<!\w){re.escape(alias)}(?!\w)") for alias in aliases]
    for skill, aliases in SKILL_ALIASES.items()
}


def _clean_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\r", " ")).strip()


def _split_sentences(text: str) -> List[str]:
    return [sentence.strip() for sentence in SENTENCE_SPLIT_RE.split(text) if sentence.strip()]


def _extract_docx_text(raw_bytes: bytes) -> str:
    with zipfile.ZipFile(BytesIO(raw_bytes)) as archive:
        document_xml = archive.read("word/document.xml")

    root = ElementTree.fromstring(document_xml)
    text_chunks = [node.text for node in root.iter() if node.text]
    return _clean_text(" ".join(text_chunks))


def extract_document_text(document: DocumentPayload) -> str:
    try:
        raw_bytes = base64.b64decode(document.content_base64)
    except Exception as exc:
        raise ValueError(f"Could not decode {document.name}.") from exc

    suffix = Path(document.name).suffix.lower()
    if suffix in {".txt", ".md", ".csv", ".json"} or not suffix:
        return _clean_text(raw_bytes.decode("utf-8", errors="ignore"))
    if suffix == ".docx":
        return _extract_docx_text(raw_bytes)
    if suffix == ".pdf":
        if PdfReader is None:
            raise ValueError("PDF support requires the optional pypdf dependency to be installed.")
        reader = PdfReader(BytesIO(raw_bytes))
        pdf_text = " ".join(page.extract_text() or "" for page in reader.pages)
        return _clean_text(pdf_text)
    raise ValueError(f"Unsupported file type for {document.name}. Use .txt, .md, .docx, or .pdf.")


def _merge_text_and_document(text: str, document: Optional[DocumentPayload], label: str) -> str:
    combined_parts: List[str] = []
    if text.strip():
        combined_parts.append(text.strip())
    if document is not None:
        extracted_text = extract_document_text(document)
        if not extracted_text:
            raise ValueError(f"{label} upload was empty after parsing.")
        combined_parts.append(extracted_text)

    merged = "\n\n".join(part for part in combined_parts if part).strip()
    if not merged:
        raise ValueError(f"{label} text is required.")
    return merged


def _infer_years(text: str, aliases: Iterable[str]) -> Optional[float]:
    alias_group = "|".join(re.escape(alias) for alias in aliases)
    if not alias_group:
        return None

    patterns = (
        rf"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?).{{0,40}}(?:{alias_group})",
        rf"(?:{alias_group}).{{0,40}}(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)",
    )
    for pattern in patterns:
        match = re.search(pattern, text.lower(), re.IGNORECASE | re.DOTALL)
        if match:
            return float(match.group(1))
    return None


def _level_from_years(years: Optional[float], default_level: str) -> str:
    if years is None:
        return default_level
    if years >= 5:
        return "Advanced"
    if years >= 2:
        return "Intermediate"
    return "Beginner"


def _infer_level(contexts: List[str], source: str, years: Optional[float]) -> str:
    hints = RESUME_LEVEL_HINTS if source == "resume" else JD_LEVEL_HINTS
    default_level = "Beginner" if source == "resume" else "Intermediate"
    score = LEVEL_ORDER[_level_from_years(years, default_level).lower()]
    combined_context = " ".join(contexts).lower()

    for level, keywords in hints.items():
        if any(keyword in combined_context for keyword in keywords):
            score = max(score, LEVEL_ORDER[level.lower()])

    if source == "jd" and any(keyword in combined_context for keyword in PREFERRED_HINTS):
        score = min(score, LEVEL_ORDER["intermediate"])

    if source == "resume" and "expert" not in combined_context and "advanced" not in combined_context:
        if any(keyword in combined_context for keyword in ("built", "developed", "deployed", "implemented")):
            score = max(score, LEVEL_ORDER["intermediate"])

    return next(level for level, value in LEVEL_ORDER.items() if value == score).title()


def _infer_importance(contexts: List[str]) -> str:
    combined_context = " ".join(contexts).lower()
    if any(keyword in combined_context for keyword in PREFERRED_HINTS):
        return "Preferred"
    return "Required"


def extract_skills(text: str, source: str) -> List[SkillSignal]:
    sentences = _split_sentences(text)
    lowered_sentences = [sentence.lower() for sentence in sentences]
    extracted: List[SkillSignal] = []

    for skill, aliases in SKILL_ALIASES.items():
        patterns = SKILL_PATTERNS[skill]
        contexts = [
            sentence
            for sentence, lowered in zip(sentences, lowered_sentences)
            if any(pattern.search(lowered) for pattern in patterns)
        ]
        if not contexts:
            continue

        years = _infer_years(text, aliases)
        level = _infer_level(contexts, source, years)
        evidence = contexts[0][:220]
        importance = _infer_importance(contexts) if source == "jd" else None

        extracted.append(
            SkillSignal(
                skill=skill,
                level=level,
                years=years,
                evidence=evidence,
                importance=importance,
            )
        )

    extracted.sort(key=lambda item: (item.skill.lower(), -LEVEL_ORDER[item.level.lower()]))
    return extracted


def _skill_priority(jd_skill: SkillSignal, current_score: int, target_score: int) -> str:
    delta = target_score - current_score
    if jd_skill.importance == "Preferred" and delta <= 1:
        return "Low"
    if delta >= 2 or target_score >= LEVEL_ORDER["advanced"]:
        return "High"
    return "Medium"


def build_skill_gaps(user_skills: List[SkillSignal], jd_skills: List[SkillSignal]) -> List[SkillGap]:
    user_skill_map = {skill.skill: skill for skill in user_skills}
    gaps: List[SkillGap] = []

    for jd_skill in jd_skills:
        user_skill = user_skill_map.get(jd_skill.skill)
        current_level = user_skill.level if user_skill else "Missing"
        current_score = LEVEL_ORDER[current_level.lower()]
        target_score = LEVEL_ORDER[jd_skill.level.lower()]
        if current_score >= target_score:
            continue

        priority = _skill_priority(jd_skill, current_score, target_score)
        explanation = (
            f"{jd_skill.skill} is {jd_skill.importance.lower()} in the JD at {jd_skill.level.lower()} level, "
            f"but the resume only shows {current_level.lower()} competency."
        )
        gaps.append(
            SkillGap(
                skill=jd_skill.skill,
                current_level=current_level,
                target_level=jd_skill.level,
                priority=priority,
                explanation=explanation,
            )
        )

    gaps.sort(key=lambda gap: (PRIORITY_ORDER[gap.priority], gap.skill.lower()))
    return gaps


def _desired_difficulty(gap: SkillGap) -> int:
    current_score = LEVEL_ORDER[gap.current_level.lower()]
    if current_score == 0:
        return 1
    return min(3, current_score + 1)


def _pick_course_for_gap(gap: SkillGap, gap_skills: Dict[str, SkillGap]) -> Optional[dict]:
    best_course = None
    best_score = float("-inf")
    all_gap_names = set(gap_skills)
    desired_difficulty = _desired_difficulty(gap)

    for course in CATALOG:
        taught_skills = set(course.get("skills_taught", []))
        if gap.skill not in taught_skills:
            continue

        shared_gaps = taught_skills & all_gap_names
        difficulty_score = DIFFICULTY_ORDER.get(course.get("difficulty", "Beginner"), 1)
        alignment_bonus = 3 - abs(difficulty_score - desired_difficulty)
        coverage_bonus = len(shared_gaps) * 10
        duration_penalty = course.get("duration_hours", 0) / 10
        score = coverage_bonus + (alignment_bonus * 2) - duration_penalty

        if score > best_score:
            best_score = score
            best_course = course

    return best_course


def build_recommendations(skill_gaps: List[SkillGap]) -> List[CourseRecommendation]:
    if not skill_gaps:
        return []

    gap_map = {gap.skill: gap for gap in skill_gaps}
    course_to_skills: Dict[str, List[str]] = {}

    for gap in skill_gaps:
        course = _pick_course_for_gap(gap, gap_map)
        if course is None:
            continue
        course_to_skills.setdefault(course["id"], []).append(gap.skill)

    recommendations: List[CourseRecommendation] = []
    for course_id, targeted_skills in course_to_skills.items():
        course = CATALOG_BY_ID[course_id]
        unique_skills = sorted(set(targeted_skills), key=lambda skill: (PRIORITY_ORDER[gap_map[skill].priority], skill))
        skill_reasons = [
            f"{skill}: {gap_map[skill].current_level.lower()} -> {gap_map[skill].target_level.lower()}"
            for skill in unique_skills
        ]
        reasoning = (
            f"Covers {', '.join(unique_skills)} while staying inside the approved catalog. "
            f"The {course['difficulty'].lower()} difficulty is the next logical step for this gap set "
            f"({'; '.join(skill_reasons)})."
        )
        recommendations.append(
            CourseRecommendation(
                course_id=course_id,
                course_name=course["title"],
                difficulty=course["difficulty"],
                duration_hours=course["duration_hours"],
                targeted_skills=unique_skills,
                reasoning=reasoning,
            )
        )

    recommendations.sort(
        key=lambda rec: (
            -len(rec.targeted_skills),
            DIFFICULTY_ORDER.get(rec.difficulty, 1),
            rec.duration_hours,
        )
    )
    return recommendations


def build_reasoning_trace(
    user_skills: List[SkillSignal],
    jd_skills: List[SkillSignal],
    skill_gaps: List[SkillGap],
    recommendations: List[CourseRecommendation],
) -> List[str]:
    trace = [
        f"Parsed {len(user_skills)} resume skills and {len(jd_skills)} job-description skills using deterministic extraction.",
    ]

    if skill_gaps:
        trace.append(
            "Identified the highest-priority gaps as "
            + ", ".join(gap.skill for gap in skill_gaps[:5])
            + "."
        )
    else:
        trace.append("No material skill gaps were detected against the provided job description.")

    if recommendations:
        trace.append(
            "Mapped each gap only to catalog-approved courses and grouped overlapping gaps into shared courses where possible."
        )
        trace.append(
            "Sequenced the pathway from easier onboarding wins to harder role-specific topics using current vs target proficiency."
        )
    else:
        trace.append("No catalog course was needed because the resume already covers the detected requirements.")

    uncovered = [gap.skill for gap in skill_gaps if not any(gap.skill in rec.targeted_skills for rec in recommendations)]
    if uncovered:
        trace.append(
            "Some gaps remain uncovered by the current catalog: " + ", ".join(uncovered) + "."
        )

    return trace


def generate_pathway(resume_text: str, jd_text: str) -> PathwayResponse:
    user_skills = extract_skills(resume_text, source="resume")
    jd_skills = extract_skills(jd_text, source="jd")
    skill_gaps = build_skill_gaps(user_skills, jd_skills)
    recommendations = build_recommendations(skill_gaps)
    reasoning_trace = build_reasoning_trace(user_skills, jd_skills, skill_gaps, recommendations)

    return PathwayResponse(
        extracted_user_skills=user_skills,
        extracted_jd_skills=jd_skills,
        skill_gaps=skill_gaps,
        recommendations=recommendations,
        reasoning_trace=reasoning_trace,
    )


def generate_pathway_from_request(request: ParseRequest) -> PathwayResponse:
    resume_text = _merge_text_and_document(request.resume_text, request.resume_file, "Resume")
    jd_text = _merge_text_and_document(request.jd_text, request.jd_file, "Job description")
    return generate_pathway(resume_text, jd_text)


def generate_mock_pathway(resume_text: str, jd_text: str) -> PathwayResponse:
    return generate_pathway(resume_text, jd_text)
