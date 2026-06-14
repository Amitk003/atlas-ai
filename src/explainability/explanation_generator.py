"""Explanation Generator - Generate recruiter-style selection reasons."""

import pandas as pd
import numpy as np


def generate_selection_reason(
    row: pd.Series,
    skills_list: list,
    jd_requirements: dict,
) -> str:
    """Generate a concise selection reason for a candidate.

    Args:
        row: Merged candidate data (features + profile).
        skills_list: Raw skills list.
        jd_requirements: JD requirements.

    Returns:
        A 1-2 sentence selection reason.
    """
    reasons = []

    # 1. Technical match
    tech_signals = []
    weights = jd_requirements.get("requirement_weights", {})

    skill_map = {
        "retrieval": ("retrieval_skill_count", "retrieval expertise"),
        "vector_database": ("vector_db_skill_count", "vector database experience"),
        "ranking": ("ranking_skill_count", "ranking systems"),
        "llm": ("llm_skill_count", "LLM experience"),
        "machine_learning": ("ai_skill_count", "AI/ML skills"),
        "programming": ("programming_skill_count", "programming skills"),
        "search": ("search_skill_count", "search infrastructure"),
        "embeddings": ("ai_skill_count", "embeddings experience"),
    }

    for category, (col, desc) in skill_map.items():
        if category in weights and weights[category] >= 0.6:
            count = row.get(col, 0)
            if count and count > 0:
                tech_signals.append(desc)

    if tech_signals:
        reasons.append(f"strong {', '.join(tech_signals[:3])}")

    # 2. Experience signals
    exp_signals = []
    years = row.get("profile.years_of_experience", 0) or 0
    seniority = row.get("seniority_score", 0)
    startup = row.get("startup_experience_score", 0)
    leadership = row.get("leadership_score", 0)

    if seniority >= 0.75:
        exp_signals.append("senior-level experience")
    if startup >= 0.5:
        exp_signals.append("startup readiness")
    if leadership >= 0.6:
        exp_signals.append("leadership background")

    if exp_signals:
        reasons.append(f"{' and '.join(exp_signals)}")

    # 3. Behavioral signals
    behavior_signals = []
    engagement = row.get("recruiter_engagement_score", 0)
    visibility = row.get("profile_visibility_score", 0)
    github = row.get("github_activity_score", 0)

    if engagement >= 0.6:
        behavior_signals.append("top-quartile recruiter engagement")
    if visibility >= 0.5:
        behavior_signals.append("strong profile visibility")
    if github >= 0.3:
        behavior_signals.append("active GitHub presence")

    if behavior_signals:
        reasons.append(f"{' and '.join(behavior_signals[:2])}")

    # 4. Risk assessment
    risk = row.get("risk_score", 0)
    if risk >= 85:
        reasons.append("low-risk profile")
    elif risk < 50:
        reasons.append("elevated risk factors")

    # Build the reason
    if not reasons:
        return "Candidate meets baseline requirements for the role."

    selection = "Selected because of " + ", ".join(reasons[:4]) + "."
    return selection


def generate_selection_reasons_batch(
    rankings: pd.DataFrame,
    raw_candidates: pd.DataFrame,
    features: pd.DataFrame,
    jd_requirements: dict,
) -> pd.DataFrame:
    """Generate selection reasons for all candidates."""
    print("  Generating selection reasons...")

    merged = rankings[["candidate_id"]].copy()
    merged = merged.merge(
        raw_candidates[["candidate_id", "skills"]],
        on="candidate_id", how="left",
    )
    merged = merged.merge(features, on="candidate_id", how="left")
    merged = merged.reset_index(drop=True)

    reasons = []
    for i, row in merged.iterrows():
        if i > 0 and i % 20000 == 0:
            print(f"    Generated {i:,} reasons...")

        skills = row.get("skills", [])
        if isinstance(skills, np.ndarray):
            skills = skills.tolist()
        elif not isinstance(skills, list):
            skills = []

        reason = generate_selection_reason(row, skills, jd_requirements)
        reasons.append(reason)

    result = pd.DataFrame({
        "candidate_id": merged["candidate_id"].values,
        "selection_reason": reasons,
    })

    print(f"  Generated {len(reasons)} selection reasons")
    return result
