"""Atlas Scorer - Compute final Atlas Score and disqualification penalties for each candidate."""

import pandas as pd
import numpy as np


def compute_atlas_score(
    requirement_match_score: pd.Series,
    technical_score: pd.Series,
    experience_score: pd.Series,
    behavior_score: pd.Series,
    availability_score: pd.Series,
    risk_score: pd.Series,
    weights: dict[str, float] | None = None,
) -> pd.Series:
    """Compute the composite Atlas Score for each candidate.

    Atlas Score =
        0.40 * requirement_match
        0.20 * technical_score
        0.15 * experience_score
        0.15 * behavior_score
        0.05 * availability_score
        0.05 * risk_adjustment

    All component scores are expected on 0-100 scale (will normalize internally).
    """
    if weights is None:
        weights = {
            "requirement_match": 0.40,
            "technical": 0.20,
            "experience": 0.15,
            "behavior": 0.15,
            "availability": 0.05,
            "risk": 0.05,
        }

    # Normalize all to 0-1 scale
    atlas = (
        weights["requirement_match"] * (requirement_match_score / 100.0)
        + weights["technical"] * (technical_score / 100.0)
        + weights["experience"] * (experience_score / 100.0)
        + weights["behavior"] * (behavior_score / 100.0)
        + weights["availability"] * (availability_score / 100.0)
        + weights["risk"] * (risk_score / 100.0)
    )

    # Scale to 0-100
    return (atlas * 100).round(4)


def compute_disqualification_score(
    candidate_features: pd.DataFrame,
    jd_requirements: dict,
) -> pd.Series:
    """Compute disqualification penalty score for each candidate.

    Penalties are applied for:
    - Missing must-have skills (high category weight but zero candidate count)
    - Violating JD disqualifiers (consulting-only, title-chaser, etc.)
    - High anomaly score
    - Duplicate profile
    - Timeline inconsistency

    Returns a penalty score (0-1) where 0 = no penalty, 1 = fully disqualified.
    """
    print("  Computing disqualification scores...")
    penalties = pd.Series(0.0, index=candidate_features.index)

    jd_weights = jd_requirements.get("requirement_weights", {})
    must_have = {k: v for k, v in jd_weights.items() if v >= 0.8}

    # Penalty 1: Missing must-have skills
    for category, weight in must_have.items():
        count_col = _category_to_count_col(category)
        if count_col in candidate_features.columns:
            missing = candidate_features[count_col] == 0
            penalties += missing.astype(float) * (weight * 0.15)

    # Penalty 2: Disqualification rules
    rules = jd_requirements.get("disqualification_rules", [])
    for rule in rules:
        dim = rule.get("dimension", "")
        threshold = rule.get("threshold", 0)
        op = rule.get("operator", "lt")
        penalty = rule.get("penalty", 0)

        feat_col = _dimension_to_feature_col(dim, candidate_features)
        if feat_col and feat_col in candidate_features.columns:
            values = candidate_features[feat_col]
            if op == "lt":
                triggered = values < threshold
            elif op == "gt":
                triggered = values > threshold
            elif op == "eq":
                triggered = values == threshold
            else:
                continue
            penalties += triggered.astype(float) * penalty * 0.1

    # Penalty 3: High anomaly score
    if "anomaly_penalty" in candidate_features.columns:
        penalties += candidate_features["anomaly_penalty"].fillna(0) * 0.15

    # Penalty 4: Duplicate profile
    if "duplicate_penalty" in candidate_features.columns:
        penalties += candidate_features["duplicate_penalty"].fillna(0) * 0.2

    # Penalty 5: Timeline inconsistency
    if "timeline_consistency_score" in candidate_features.columns:
        # Low consistency = high penalty
        inconsistency = 1.0 - candidate_features["timeline_consistency_score"].fillna(0.7)
        penalties += inconsistency * 0.1

    # Clip to [0, 1]
    penalties = penalties.clip(0, 1)

    print(f"  Disqualification scores: mean={penalties.mean():.3f}, max={penalties.max():.3f}")
    return penalties


def apply_disqualification(
    atlas_score: pd.Series,
    disqualification_score: pd.Series,
    threshold: float = 0.5,
) -> pd.Series:
    """Apply disqualification penalty to Atlas Score.

    Candidates with disqualification_score > threshold get heavily penalized.
    """
    # Smooth penalty: candidates above threshold get exponentially decreasing scores
    penalty_factor = np.where(
        disqualification_score > threshold,
        np.clip(1.0 - (disqualification_score - threshold) / (1.0 - threshold), 0, 1),
        1.0,
    )
    return (atlas_score * penalty_factor).round(4)


def _category_to_count_col(category: str) -> str:
    """Map a canonical skill category to the candidate feature column name."""
    mapping = {
        "retrieval": "retrieval_skill_count",
        "vector_database": "vector_db_skill_count",
        "embeddings": None,  # No dedicated column; covered by machine_learning via ai_skill_count
        "ranking": "ranking_skill_count",
        "llm": "llm_skill_count",
        "evaluation": None,  # No direct column
        "programming": "programming_skill_count",
        "machine_learning": "ai_skill_count",
        "search": "search_skill_count",
        "distributed_systems": None,
        "product_engineering": None,
        "fine_tuning": None,
    }
    return mapping.get(category, None)


def _dimension_to_feature_col(dimension: str, df: pd.DataFrame) -> str | None:
    """Map a JD fit dimension to a candidate feature column name."""
    mapping = {
        # experience_band uses a 0-1 scale in fit profile, but we need a 0-1 feature
        # for the threshold comparison. Map to seniority_score which is 0-1.
        "experience_band": "seniority_score",
        "technical_depth": "technical_score",
        "retrieval_expertise": "retrieval_skill_count",
        "llm_expertise": "llm_skill_count",
        "startup_readiness": "startup_experience_score",
        "leadership": "leadership_score",
        "availability": "notice_period_score",
        "evaluation_rigor": None,
        "domain_fit": None,
    }
    col = mapping.get(dimension)
    if col and col in df.columns:
        return col
    return None


if __name__ == "__main__":
    # Quick test
    n = 5
    atlas = compute_atlas_score(
        pd.Series([80, 60, 40, 20, 10]),
        pd.Series([70, 50, 30, 10, 5]),
        pd.Series([60, 50, 40, 30, 20]),
        pd.Series([50, 40, 30, 20, 10]),
        pd.Series([90, 70, 50, 30, 10]),
        pd.Series([95, 80, 60, 40, 20]),
    )
    print("Atlas scores:", atlas.tolist())
