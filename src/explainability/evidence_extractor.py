"""Evidence Extractor - Identify the strongest signals supporting a candidate's ranking."""

import pandas as pd
import numpy as np


def extract_evidence(
    row: pd.Series,
    skills_list: list,
    jd_requirements: dict,
    feature_cols: list[str] | None = None,
) -> dict:
    """Extract structured evidence for a single candidate.

    Returns dict with keys:
    - strongest_skills: list of skill names
    - strongest_experience: list of experience signals
    - strongest_behavioral: list of behavioral signals
    - strongest_jd_matches: list of JD categories matched
    """
    evidence = {
        "strongest_skills": _extract_strongest_skills(skills_list, jd_requirements),
        "strongest_experience": _extract_experience_signals(row, jd_requirements),
        "strongest_behavioral": _extract_behavioral_signals(row, jd_requirements),
        "strongest_jd_matches": _extract_jd_matches(row, jd_requirements),
    }
    return evidence


def _extract_strongest_skills(skills_list, jd_requirements: dict) -> list[str]:
    """Extract the candidate's most JD-relevant skills."""
    if isinstance(skills_list, np.ndarray):
        skills_list = skills_list.tolist()
    if not isinstance(skills_list, list):
        return []

    must_have_text = " ".join(jd_requirements.get("must_have_skills", [])).lower()
    nice_have_text = " ".join(jd_requirements.get("nice_to_have_skills", [])).lower()

    skill_names = []
    for skill in skills_list:
        if isinstance(skill, dict):
            name = str(skill.get("name", "")).strip()
        elif isinstance(skill, str):
            name = skill.strip()
        else:
            continue
        if name:
            skill_names.append(name)

    scored = []
    for name in skill_names:
        name_lower = name.lower()
        score = 0
        if any(w in name_lower for w in must_have_text.split()):
            score += 3
        if any(w in name_lower for w in nice_have_text.split()):
            score += 1
        scored.append((name, max(score, 1)))

    scored.sort(key=lambda x: -x[1])
    return [name for name, _ in scored[:5]]


def _extract_experience_signals(row: pd.Series, jd_requirements: dict) -> list[str]:
    """Extract strongest experience-based signals."""
    signals = []
    fit = jd_requirements.get("candidate_fit_dimensions", {})

    # Years of experience
    years = row.get("profile.years_of_experience", 0) or 0
    min_yrs = fit.get("experience_min_years", 5)
    max_yrs = fit.get("experience_max_years", 9)
    if years >= min_yrs:
        signals.append(f"{years:.0f} years of experience (meets {min_yrs}-{max_yrs} range)")
    elif years > 0:
        signals.append(f"{years:.0f} years of experience")

    # Seniority
    seniority = row.get("seniority_score", 0)
    if seniority >= 0.75:
        signals.append("senior-level title")
    elif seniority >= 0.65:
        signals.append("lead-level title")

    # Career progression
    prog = row.get("career_progression_score", 0)
    if prog >= 0.7:
        signals.append("strong career progression")
    elif prog >= 0.5:
        signals.append("steady career progression")

    # Startup experience
    startup = row.get("startup_experience_score", 0)
    if startup >= 0.5:
        signals.append("startup experience")

    # Leadership
    leadership = row.get("leadership_score", 0)
    if leadership >= 0.6:
        signals.append("leadership experience")

    return signals


def _extract_behavioral_signals(row: pd.Series, jd_requirements: dict) -> list[str]:
    """Extract strongest behavioral signals."""
    signals = []

    # Recruiter engagement
    engagement = row.get("recruiter_engagement_score", 0)
    if engagement >= 0.7:
        signals.append("top-quartile recruiter engagement")
    elif engagement >= 0.5:
        signals.append("above-average recruiter engagement")

    # Profile visibility
    visibility = row.get("profile_visibility_score", 0)
    if visibility >= 0.7:
        signals.append("high profile visibility")
    elif visibility >= 0.5:
        signals.append("good profile visibility")

    # GitHub activity
    github = row.get("github_activity_score", 0)
    if github >= 0.5:
        signals.append("active GitHub presence")
    elif github >= 0.3:
        signals.append("moderate GitHub activity")

    # Open to work
    open_flag = row.get("open_to_work", 0)
    if open_flag:
        signals.append("open to work")

    # Interview success
    interview = row.get("interview_success_score", 0)
    if interview >= 0.7:
        signals.append("strong interview performance")

    # Responsiveness
    responsiveness = row.get("responsiveness_score", 0)
    if responsiveness >= 0.6:
        signals.append("highly responsive")

    # Low risk
    risk = row.get("risk_score", 0)
    if risk >= 80:
        signals.append("low risk profile")

    return signals


def _extract_jd_matches(row: pd.Series, jd_requirements: dict) -> list[str]:
    """Extract which JD requirement categories the candidate matches."""
    matches = []
    weights = jd_requirements.get("requirement_weights", {})

    # Technical skills matches
    skill_map = {
        "retrieval": "retrieval_skill_count",
        "vector_database": "vector_db_skill_count",
        "ranking": "ranking_skill_count",
        "llm": "llm_skill_count",
        "machine_learning": "ai_skill_count",
        "programming": "programming_skill_count",
        "search": "search_skill_count",
        "embeddings": "ai_skill_count",
    }

    for category, weight in sorted(weights.items(), key=lambda x: -x[1]):
        if category in ("leadership", "startup", "hr_tech", "marketplace",
                         "talent_intelligence", "evaluation"):
            continue
        col = skill_map.get(category)
        if col and col in row.index:
            count = row.get(col, 0)
            if count and count > 0:
                matches.append(f"{category} ({count} skills)")

    # Evaluation rigor
    eval_score = row.get("technical_score", 0)
    if eval_score >= 30:
        matches.append("evaluation frameworks")

    return matches[:6]


def extract_evidence_batch(
    rankings: pd.DataFrame,
    raw_candidates: pd.DataFrame,
    features: pd.DataFrame,
    jd_requirements: dict,
) -> pd.DataFrame:
    """Extract evidence for all candidates."""
    print("  Extracting candidate evidence...")

    merged = rankings[["candidate_id"]].copy()
    merged = merged.merge(
        raw_candidates[["candidate_id", "skills"]],
        on="candidate_id", how="left",
    )
    merged = merged.merge(features, on="candidate_id", how="left")
    merged = merged.reset_index(drop=True)

    all_evidence = []
    for i, row in merged.iterrows():
        if i > 0 and i % 20000 == 0:
            print(f"    Extracted evidence for {i:,} candidates...")

        skills = row.get("skills", [])
        if isinstance(skills, np.ndarray):
            skills = skills.tolist()
        elif not isinstance(skills, list):
            skills = []

        ev = extract_evidence(row, skills, jd_requirements)
        all_evidence.append(ev)

    result = pd.DataFrame({
        "candidate_id": merged["candidate_id"].values,
        "top_evidence": [str(e) for e in all_evidence],
    })

    print(f"  Extracted evidence for {len(all_evidence)} candidates")
    return result
