"""Candidate Skill Mapper - Normalize candidate skills into canonical categories for JD matching."""

import pandas as pd
from src.job.skill_normalizer import normalize_skill_list, SKILL_CATEGORIES


def map_candidate_skills(skills_series: pd.Series) -> pd.DataFrame:
    """Map raw candidate skills to canonical category counts.

    Args:
        skills_series: Series of skill lists (Python lists or numpy arrays from parquet).

    Returns:
        DataFrame with columns: candidate_id_index + one column per canonical category.
    """
    print("  Mapping candidate skills to canonical categories...")

    results = []
    for idx, skills in enumerate(skills_series):
        if idx % 20000 == 0 and idx > 0:
            print(f"    Processed {idx:,} candidates...")

        category_counts = normalize_skill_list(skills)
        results.append(category_counts)

    # Convert to DataFrame
    all_categories = get_all_categories()
    df = pd.DataFrame(results)

    # Ensure all category columns exist
    for cat in all_categories:
        if cat not in df.columns:
            df[cat] = 0

    # Fill NaN with 0
    df = df.fillna(0).astype(int)

    print(f"  Mapped {len(df)} candidates across {len(all_categories)} categories")
    return df


def get_all_categories() -> list[str]:
    """Return all canonical skill category names."""
    return sorted(SKILL_CATEGORIES.keys())


def compute_skill_match_scores(
    candidate_categories: pd.DataFrame,
    jd_weights: dict[str, float],
) -> pd.Series:
    """Compute a weighted skill match score for each candidate against JD requirements.

    Args:
        candidate_categories: DataFrame with one column per category, values are counts.
        jd_weights: dict mapping category -> weight (0-1).

    Returns:
        Series of match scores (0-1).
    """
    # Normalize each candidate's skill counts to 0-1 per category
    # Using log-scaled presence: 0 skills = 0, 1 skill = 0.5, 2+ skills = capped at 1.0
    scores = pd.Series(0.0, index=candidate_categories.index)

    total_weight = sum(jd_weights.values())
    if total_weight == 0:
        return scores

    for category, weight in jd_weights.items():
        if category not in candidate_categories.columns:
            continue

        counts = candidate_categories[category]
        # Normalize: 0→0, 1→0.5, 2+→1.0 (then scale by weight)
        presence = counts.clip(upper=2) / 2.0
        scores += presence * weight

    return scores / total_weight


def compute_per_category_match(
    candidate_categories: pd.DataFrame,
    jd_weights: dict[str, float],
) -> pd.DataFrame:
    """Compute per-category match scores for each candidate.

    Returns DataFrame with columns like: retrieval_match, ranking_match, etc.
    """
    match_df = pd.DataFrame(index=candidate_categories.index)

    for category, weight in jd_weights.items():
        col_name = f"{category}_match"
        if category in candidate_categories.columns:
            counts = candidate_categories[category]
            # 0→0, 1→0.5, 2+→1.0
            match_df[col_name] = (counts.clip(upper=2) / 2.0) * weight
        else:
            match_df[col_name] = 0.0

    return match_df


if __name__ == "__main__":
    # Quick test
    raw = pd.read_parquet("data_processed/normalized_candidates.parquet")
    skills_col = raw["skills"]

    # Test on first 100 candidates
    sample = skills_col.head(100)
    result = map_candidate_skills(sample)
    print("\n=== Sample category counts ===")
    print(result.describe().to_string())
