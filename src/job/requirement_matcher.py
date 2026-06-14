"""Requirement Matcher - Compute per-candidate requirement match scores against JD weights."""

import pandas as pd
import numpy as np
from typing import Any
from src.candidate.candidate_skill_mapper import compute_per_category_match


def compute_requirement_match_scores(
    candidate_categories: pd.DataFrame,
    jd_weights: dict[str, float],
) -> pd.DataFrame:
    """Compute per-candidate requirement match scores.

    For each candidate and each required skill category, compute:
    - category_match_score (0-1): how well the candidate matches that category
    - requirement_match_score (0-1): weighted average across all categories

    Args:
        candidate_categories: DataFrame with category counts per candidate.
        jd_weights: dict mapping category -> weight (0-1) from jd_requirements.json.

    Returns:
        DataFrame with per-category match scores and overall requirement_match_score.
    """
    print("  Computing requirement match scores...")

    # Get per-category match scores
    match_df = compute_per_category_match(candidate_categories, jd_weights)

    # Compute overall requirement match score (weighted average)
    total_weight = sum(jd_weights.values())
    if total_weight > 0:
        match_df["requirement_match_score"] = sum(
            match_df[f"{cat}_match"] for cat in jd_weights if f"{cat}_match" in match_df.columns
        ) / total_weight
    else:
        match_df["requirement_match_score"] = 0.0

    # Identify which required categories the candidate is missing
    missing = []
    for category, weight in jd_weights.items():
        if weight >= 0.8:  # Only flag missing "must-have" categories
            if category in candidate_categories.columns:
                has_skill = candidate_categories[category] > 0
                missing.append(~has_skill)
            else:
                missing.append(pd.Series(True, index=candidate_categories.index))

    if missing:
        match_df["missing_must_have_count"] = sum(missing).astype(int)
    else:
        match_df["missing_must_have_count"] = 0

    print(f"  Computed match scores for {len(match_df)} candidates")
    return match_df


def compute_experience_match(
    years_experience: pd.Series,
    seniority_score: pd.Series,
    jd_fit: dict,
) -> pd.Series:
    """Compute experience match score against JD requirements.

    Args:
        years_experience: Series of years of experience.
        seniority_score: Series of seniority scores (0-1).
        jd_fit: candidate_fit_dimensions from jd_requirements.json.

    Returns:
        Series of experience match scores (0-1).
    """
    min_years = jd_fit.get("experience_min_years", 5)
    max_years = jd_fit.get("experience_max_years", 9)
    flexible = jd_fit.get("experience_flexible", False)
    target_seniority = jd_fit.get("experience_band", 0.5)

    # Years match: bell curve around target range
    mid_years = (min_years + max_years) / 2
    span = max_years - min_years

    # Bell curve around the target range midpoint
    years_diff = (years_experience - mid_years).abs()
    tolerance = span * 2 if flexible else span
    years_match = np.clip(1.0 - years_diff / tolerance, 0, 1)

    # Seniority match
    seniority_match = 1.0 - (seniority_score - target_seniority).abs()

    # Combined
    return (years_match * 0.6 + seniority_match * 0.4).clip(0, 1)


def compute_leadership_match(
    leadership_score: pd.Series,
    jd_fit: dict,
) -> pd.Series:
    """Compute leadership match against JD requirements."""
    target = jd_fit.get("leadership", 0.5)

    if target < 0.3:
        # Low leadership requirement - any level is fine
        return pd.Series(1.0, index=leadership_score.index)
    elif target >= 0.7:
        # High leadership requirement
        return leadership_score.clip(0, 1)
    else:
        # Moderate - bell curve around target
        diff = (leadership_score - target).abs()
        return (1.0 - diff).clip(0, 1)


def compute_startup_match(
    startup_score: pd.Series,
    jd_fit: dict,
) -> pd.Series:
    """Compute startup experience match against JD requirements."""
    target = jd_fit.get("startup_readiness", 0.5)

    if target < 0.3:
        return pd.Series(1.0, index=startup_score.index)
    else:
        diff = (startup_score - target).abs()
        return (1.0 - diff).clip(0, 1)


if __name__ == "__main__":
    # Quick test
    import json

    with open("data_processed/jd_requirements.json", "r") as f:
        jd = json.load(f)

    print("JD weights:", jd["requirement_weights"])
    print("JD fit dims:", json.dumps(jd["candidate_fit_dimensions"], indent=2))
