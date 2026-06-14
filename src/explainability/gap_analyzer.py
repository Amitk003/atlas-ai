"""Gap Analyzer - Identify missing requirements and skill gaps per candidate."""

import pandas as pd
import numpy as np


def analyze_gaps(
    row: pd.Series,
    skills_list: list,
    jd_requirements: dict,
) -> list[str]:
    """Identify what the candidate is missing relative to JD requirements.

    Returns a list of gap descriptions like:
    - "no ranking experience"
    - "limited startup exposure"
    - "below target experience range"
    """
    gaps = []

    # 1. Missing must-have skills
    weights = jd_requirements.get("requirement_weights", {})
    skill_map = {
        "retrieval": ("retrieval_skill_count", "retrieval"),
        "vector_database": ("vector_db_skill_count", "vector database"),
        "ranking": ("ranking_skill_count", "ranking"),
        "llm": ("llm_skill_count", "LLM"),
        "machine_learning": ("ai_skill_count", "AI/ML"),
        "programming": ("programming_skill_count", "programming"),
        "search": ("search_skill_count", "search"),
        "embeddings": ("ai_skill_count", "embeddings"),
        "evaluation": (None, "evaluation frameworks"),
        "fine_tuning": (None, "fine-tuning"),
    }

    for category, (col, desc) in skill_map.items():
        weight = weights.get(category, 0)
        if weight >= 0.8:  # Must-have
            count = row.get(col, 0) if col else 0
            if not count or count == 0:
                gaps.append(f"no {desc} experience")
        elif weight >= 0.5:  # Nice-to-have
            count = row.get(col, 0) if col else 0
            if not count or count == 0:
                gaps.append(f"limited {desc} exposure")

    # 2. Experience gaps
    fit = jd_requirements.get("candidate_fit_dimensions", {})
    years = row.get("profile.years_of_experience", 0) or 0
    min_yrs = fit.get("experience_min_years", 5)
    max_yrs = fit.get("experience_max_years", 9)

    if years < min_yrs:
        gaps.append(f"below target experience range ({years:.0f} < {min_yrs} years)")
    elif years > max_yrs:
        gaps.append(f"above target experience range ({years:.0f} > {max_yrs} years)")

    # 3. Seniority gap
    seniority = row.get("seniority_score", 0.5)
    target_band = fit.get("experience_band", 0.5)
    if seniority < target_band - 0.2:
        gaps.append("below target seniority level")

    # 4. Leadership gap
    leadership = row.get("leadership_score", 0)
    target_leadership = fit.get("leadership", 0)
    if target_leadership >= 0.6 and leadership < 0.4:
        gaps.append("limited leadership experience")

    # 5. Startup gap
    startup = row.get("startup_experience_score", 0)
    target_startup = fit.get("startup_readiness", 0)
    if target_startup >= 0.6 and startup < 0.3:
        gaps.append("limited startup exposure")

    # 6. Behavioral gaps
    engagement = row.get("recruiter_engagement_score", 0)
    if engagement < 0.2:
        gaps.append("low recruiter engagement")

    risk = row.get("risk_score", 0)
    if risk < 50:
        gaps.append("elevated risk profile")

    # 7. Availability
    open_flag = row.get("open_to_work", 0)
    if not open_flag:
        gaps.append("not actively looking")

    return gaps


def analyze_gaps_batch(
    rankings: pd.DataFrame,
    raw_candidates: pd.DataFrame,
    features: pd.DataFrame,
    jd_requirements: dict,
) -> pd.DataFrame:
    """Analyze gaps for all candidates."""
    print("  Analyzing candidate gaps...")

    merged = rankings[["candidate_id"]].copy()
    merged = merged.merge(
        raw_candidates[["candidate_id", "skills"]],
        on="candidate_id", how="left",
    )
    merged = merged.merge(features, on="candidate_id", how="left")
    merged = merged.reset_index(drop=True)

    all_gaps = []
    for i, row in merged.iterrows():
        if i > 0 and i % 20000 == 0:
            print(f"    Analyzed {i:,} candidates...")

        skills = row.get("skills", [])
        if isinstance(skills, np.ndarray):
            skills = skills.tolist()
        elif not isinstance(skills, list):
            skills = []

        gaps = analyze_gaps(row, skills, jd_requirements)
        all_gaps.append("; ".join(gaps) if gaps else "none identified")

    result = pd.DataFrame({
        "candidate_id": merged["candidate_id"].values,
        "missing_requirements": all_gaps,
    })

    print(f"  Analyzed gaps for {len(all_gaps)} candidates")
    return result
