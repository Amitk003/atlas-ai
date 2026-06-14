"""Ranking Analysis - Cohort comparison, feature importance, and separation analysis."""

import pandas as pd
import numpy as np
from typing import Any


def compare_cohorts(rankings: pd.DataFrame, features: pd.DataFrame) -> pd.DataFrame:
    """Compare score distributions across ranking cohorts.

    Creates cohorts: Top 10, Top 50, Top 100, Top 500, Remaining.
    For each cohort computes mean of all score components.
    """
    print("  Computing cohort comparisons...")

    merged = rankings.merge(features, on="candidate_id", how="left", suffixes=("", "_feat"))

    cohorts = {
        "Top 10": merged[merged["rank"] <= 10],
        "Top 50": merged[(merged["rank"] > 10) & (merged["rank"] <= 50)],
        "Top 100": merged[(merged["rank"] > 50) & (merged["rank"] <= 100)],
        "Top 500": merged[(merged["rank"] > 100) & (merged["rank"] <= 500)],
        "Remaining": merged[merged["rank"] > 500],
    }

    score_cols = [
        "atlas_score", "requirement_match_score", "technical_score",
        "experience_score", "behavior_score", "availability_score",
        "risk_score", "disqualification_score",
    ]

    # Also include feature-level metrics
    feature_cols = [
        "ai_skill_count", "retrieval_skill_count", "llm_skill_count",
        "vector_db_skill_count", "ranking_skill_count", "programming_skill_count",
        "years_experience", "seniority_score", "leadership_score",
        "startup_experience_score", "career_progression_score",
        "recruiter_engagement_score", "profile_visibility_score",
        "github_activity_score", "responsiveness_score",
        "open_to_work", "duplicate_penalty", "anomaly_penalty",
    ]

    all_cols = [c for c in score_cols + feature_cols if c in merged.columns]

    rows = []
    for name, cohort in cohorts.items():
        row = {"cohort": name, "count": len(cohort)}
        for col in all_cols:
            if col in cohort.columns:
                row[f"mean_{col}"] = round(float(cohort[col].mean()), 4)
                row[f"std_{col}"] = round(float(cohort[col].std()), 4)
        rows.append(row)

    return pd.DataFrame(rows)


def compute_feature_importance(rankings: pd.DataFrame, features: pd.DataFrame) -> pd.DataFrame:
    """Compute feature importance by measuring correlation with Atlas Score.

    Uses Pearson correlation as the primary importance metric.
    Also computes the contribution of each score component.
    """
    print("  Computing feature importance...")

    merged = rankings.merge(features, on="candidate_id", how="left")

    # Atlas score weights (from atlas_scorer.py)
    weights = {
        "requirement_match_score": 0.40,
        "technical_score": 0.20,
        "experience_score": 0.15,
        "behavior_score": 0.15,
        "availability_score": 0.05,
        "risk_score": 0.05,
    }

    # Compute correlation of each feature with atlas_score
    feature_cols = [c for c in features.columns if c != "candidate_id"]
    correlations = {}
    for col in feature_cols:
        if col in merged.columns and merged[col].dtype in ("float64", "int64", "float32", "int32"):
            # Skip constant columns to avoid divide-by-zero in Pearson correlation
            if merged[col].std() == 0:
                correlations[col] = 0.0
            else:
                corr = merged["atlas_score"].corr(merged[col])
                correlations[col] = round(float(corr), 4) if not np.isnan(corr) else 0.0

    # Compute variance contribution
    var_contributions = {}
    for col in feature_cols:
        if col in merged.columns and merged[col].dtype in ("float64", "int64", "float32", "int32"):
            var_contributions[col] = round(float(merged[col].var()), 4)

    # Build importance dataframe
    rows = []
    for col in feature_cols:
        if col in correlations:
            rows.append({
                "feature": col,
                "correlation_with_atlas": correlations.get(col, 0),
                "variance": var_contributions.get(col, 0),
                "atlas_weight": weights.get(col, 0),
                "mean_value": round(float(merged[col].mean()), 4),
                "std_value": round(float(merged[col].std()), 4),
            })

    importance = pd.DataFrame(rows)
    importance["abs_correlation"] = importance["correlation_with_atlas"].abs()
    importance = importance.sort_values("abs_correlation", ascending=False).reset_index(drop=True)
    importance["rank"] = range(1, len(importance) + 1)

    return importance


def analyze_candidate_separation(
    rankings: pd.DataFrame,
    features: pd.DataFrame,
) -> dict:
    """Compare Top 100 vs Candidates ranked 101-500.

    Identifies strongest and weakest differentiators.
    """
    print("  Analyzing candidate separation...")

    merged = rankings.merge(features, on="candidate_id", how="left")

    top100 = merged[merged["rank"] <= 100]
    next400 = merged[(merged["rank"] > 100) & (merged["rank"] <= 500)]

    feature_cols = [
        "technical_score", "experience_score", "behavior_score",
        "availability_score", "risk_score", "requirement_match_score",
        "ai_skill_count", "retrieval_skill_count", "llm_skill_count",
        "vector_db_skill_count", "ranking_skill_count", "programming_skill_count",
        "years_experience", "seniority_score", "leadership_score",
        "startup_experience_score", "career_progression_score",
        "recruiter_engagement_score", "profile_visibility_score",
        "github_activity_score", "responsiveness_score",
        "disqualification_score",
    ]

    separations = []
    for col in feature_cols:
        if col in merged.columns:
            top_mean = float(top100[col].mean()) if len(top100) > 0 else 0
            next_mean = float(next400[col].mean()) if len(next400) > 0 else 0
            diff = top_mean - next_mean
            # Relative difference (percentage)
            if next_mean > 0:
                rel_diff = diff / next_mean * 100
            else:
                rel_diff = 0 if diff == 0 else 100

            separations.append({
                "feature": col,
                "top100_mean": round(top_mean, 4),
                "rank101_500_mean": round(next_mean, 4),
                "absolute_diff": round(diff, 4),
                "relative_diff_pct": round(rel_diff, 2),
            })

    sep_df = pd.DataFrame(separations)
    sep_df["abs_relative_diff"] = sep_df["relative_diff_pct"].abs()
    sep_df = sep_df.sort_values("abs_relative_diff", ascending=False)

    strongest = sep_df.head(5).to_dict("records")
    weakest = sep_df.tail(5).to_dict("records")

    return {
        "strongest_differentiators": strongest,
        "weakest_differentiators": weakest,
        "full_separation": sep_df,
    }


def compute_behavioral_signal_importance(
    rankings: pd.DataFrame,
    features: pd.DataFrame,
) -> pd.DataFrame:
    """Determine which behavioral signals most influence highly-ranked candidates."""
    print("  Computing behavioral signal importance...")

    merged = rankings.merge(features, on="candidate_id", how="left")

    behavioral_cols = [
        "recruiter_engagement_score", "profile_visibility_score",
        "github_activity_score", "interview_success_score",
        "responsiveness_score", "open_to_work",
        "notice_period_score", "recent_activity_score",
    ]

    rows = []
    top100 = merged[merged["rank"] <= 100]
    all_candidates = merged

    for col in behavioral_cols:
        if col in merged.columns:
            top100_mean = float(top100[col].mean()) if len(top100) > 0 else 0
            all_mean = float(all_candidates[col].mean()) if len(all_candidates) > 0 else 0
            if merged[col].std() == 0:
                corr = 0.0
            else:
                corr = float(merged["atlas_score"].corr(merged[col]))
                if np.isnan(corr):
                    corr = 0.0

            # Signal separation: how much more prevalent in top 100
            if all_mean > 0:
                lift = (top100_mean - all_mean) / all_mean * 100
            else:
                lift = 0

            rows.append({
                "signal": col,
                "top100_mean": round(top100_mean, 4),
                "overall_mean": round(all_mean, 4),
                "correlation_with_atlas": round(corr, 4),
                "lift_in_top100_pct": round(lift, 2),
            })

    result = pd.DataFrame(rows)
    result["abs_correlation"] = result["correlation_with_atlas"].abs()
    result = result.sort_values("abs_correlation", ascending=False).reset_index(drop=True)
    result["rank"] = range(1, len(result) + 1)

    return result
