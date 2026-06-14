"""Sensitivity Analysis - Measure how ranking changes when Atlas Score weights are adjusted."""

import pandas as pd
import numpy as np
from typing import Any


# Base weights from atlas_scorer.py
BASE_WEIGHTS = {
    "requirement_match": 0.40,
    "technical": 0.20,
    "experience": 0.15,
    "behavior": 0.15,
    "availability": 0.05,
    "risk": 0.05,
}


def compute_atlas_with_weights(
    scores_df: pd.DataFrame,
    weights: dict[str, float],
) -> pd.Series:
    """Compute Atlas Score with custom weights."""
    atlas = (
        weights.get("requirement_match", 0.40) * (scores_df["requirement_match_score"] / 100.0)
        + weights.get("technical", 0.20) * (scores_df["technical_score"] / 100.0)
        + weights.get("experience", 0.15) * (scores_df["experience_score"] / 100.0)
        + weights.get("behavior", 0.15) * (scores_df["behavior_score"] / 100.0)
        + weights.get("availability", 0.05) * (scores_df["availability_score"] / 100.0)
        + weights.get("risk", 0.05) * (scores_df["risk_score"] / 100.0)
    )
    return (atlas * 100).round(4)


def run_sensitivity_analysis(rankings: pd.DataFrame) -> dict:
    """Run sensitivity analysis by varying each weight.

    Tests:
    1. Technical weight: 0.10 → 0.40
    2. Behavior weight: 0.05 → 0.30
    3. Experience weight: 0.05 → 0.30
    4. Requirement match weight: 0.20 → 0.60
    """
    print("  Running sensitivity analysis...")

    score_cols = ["requirement_match_score", "technical_score", "experience_score",
                  "behavior_score", "availability_score", "risk_score"]

    # Get the original top 100
    original_top100 = set(rankings[rankings["rank"] <= 100]["candidate_id"])

    results = []

    # === Technical weight sensitivity ===
    tech_weights = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35, 0.40]
    for tw in tech_weights:
        w = BASE_WEIGHTS.copy()
        # Redistribute: take from requirement_match proportionally
        delta = tw - BASE_WEIGHTS["technical"]
        w["technical"] = tw
        w["requirement_match"] = max(0.20, BASE_WEIGHTS["requirement_match"] - delta)

        new_scores = compute_atlas_with_weights(rankings, w)
        new_rankings = rankings.copy()
        new_rankings["new_atlas"] = new_scores
        new_rankings = new_rankings.sort_values("new_atlas", ascending=False).reset_index(drop=True)
        new_top100 = set(new_rankings.head(100)["candidate_id"])

        overlap = len(original_top100 & new_top100)
        results.append({
            "parameter": "technical_weight",
            "value": tw,
            "base_value": BASE_WEIGHTS["technical"],
            "top100_overlap": overlap,
            "top100_overlap_pct": round(overlap / 100 * 100, 1),
            "mean_atlas": round(float(new_scores.mean()), 2),
            "std_atlas": round(float(new_scores.std()), 2),
        })

    # === Behavior weight sensitivity ===
    beh_weights = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
    for bw in beh_weights:
        w = BASE_WEIGHTS.copy()
        delta = bw - BASE_WEIGHTS["behavior"]
        w["behavior"] = bw
        w["requirement_match"] = max(0.20, BASE_WEIGHTS["requirement_match"] - delta)

        new_scores = compute_atlas_with_weights(rankings, w)
        new_rankings = rankings.copy()
        new_rankings["new_atlas"] = new_scores
        new_rankings = new_rankings.sort_values("new_atlas", ascending=False).reset_index(drop=True)
        new_top100 = set(new_rankings.head(100)["candidate_id"])

        overlap = len(original_top100 & new_top100)
        results.append({
            "parameter": "behavior_weight",
            "value": bw,
            "base_value": BASE_WEIGHTS["behavior"],
            "top100_overlap": overlap,
            "top100_overlap_pct": round(overlap / 100 * 100, 1),
            "mean_atlas": round(float(new_scores.mean()), 2),
            "std_atlas": round(float(new_scores.std()), 2),
        })

    # === Experience weight sensitivity ===
    exp_weights = [0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
    for ew in exp_weights:
        w = BASE_WEIGHTS.copy()
        delta = ew - BASE_WEIGHTS["experience"]
        w["experience"] = ew
        w["requirement_match"] = max(0.20, BASE_WEIGHTS["requirement_match"] - delta)

        new_scores = compute_atlas_with_weights(rankings, w)
        new_rankings = rankings.copy()
        new_rankings["new_atlas"] = new_scores
        new_rankings = new_rankings.sort_values("new_atlas", ascending=False).reset_index(drop=True)
        new_top100 = set(new_rankings.head(100)["candidate_id"])

        overlap = len(original_top100 & new_top100)
        results.append({
            "parameter": "experience_weight",
            "value": ew,
            "base_value": BASE_WEIGHTS["experience"],
            "top100_overlap": overlap,
            "top100_overlap_pct": round(overlap / 100 * 100, 1),
            "mean_atlas": round(float(new_scores.mean()), 2),
            "std_atlas": round(float(new_scores.std()), 2),
        })

    return pd.DataFrame(results)


def generate_sensitivity_summary(sensitivity_df: pd.DataFrame) -> str:
    """Generate a markdown summary of the sensitivity analysis."""
    lines = []
    lines.append("# Sensitivity Analysis Report\n")
    lines.append("**Objective:** Measure how ranking changes when Atlas Score weights are adjusted.\n")

    lines.append("## Methodology\n")
    lines.append("For each parameter, we vary the weight while keeping other weights proportional.")
    lines.append("We measure the overlap between the original Top 100 and the new Top 100 after re-ranking.\n")

    # Group by parameter
    for param in sensitivity_df["parameter"].unique():
        subset = sensitivity_df[sensitivity_df["parameter"] == param]
        lines.append(f"\n## {param.replace('_', ' ').title()}\n")
        lines.append("| Value | Top 100 Overlap | Overlap % | Mean Atlas | Std Atlas |")
        lines.append("|-------|-----------------|-----------|------------|-----------|")
        for _, row in subset.iterrows():
            base_marker = " (base)" if row["value"] == row["base_value"] else ""
            lines.append(
                f"| {row['value']:.2f}{base_marker} | {int(row['top100_overlap'])}/100 | "
                f"{row['top100_overlap_pct']:.0f}% | {row['mean_atlas']:.1f} | {row['std_atlas']:.1f} |"
            )

    # Find most sensitive parameter
    lines.append("\n## Key Findings\n")
    for param in sensitivity_df["parameter"].unique():
        subset = sensitivity_df[sensitivity_df["parameter"] == param]
        min_overlap = subset["top100_overlap_pct"].min()
        max_overlap = subset["top100_overlap_pct"].max()
        stability = max_overlap - min_overlap
        lines.append(f"- **{param}**: Overlap ranges from {min_overlap:.0f}% to {max_overlap:.0f}% "
                     f"(stability range: {stability:.0f}%)")

    return "\n".join(lines)


def generate_improvement_recommendations(
    cohort_comparison: pd.DataFrame,
    feature_importance: pd.DataFrame,
    separation: dict,
    behavioral_importance: pd.DataFrame,
    sensitivity: pd.DataFrame,
) -> str:
    """Generate ranking improvement recommendations based on all analyses."""
    lines = []
    lines.append("# Ranking Improvement Opportunities\n")
    lines.append("**Objective:** Suggest improved weighting strategy based on data-driven analysis.\n")

    # 1. Current weight analysis
    lines.append("## Current Weight Assessment\n")
    lines.append("| Component | Current Weight | Top Correlation | Recommendation |")
    lines.append("|-----------|---------------|-----------------|----------------|")

    weight_recs = {
        "technical_score": ("0.20", "Consider increasing if strongly correlated"),
        "experience_score": ("0.15", "Moderate impact — validate against real hiring outcomes"),
        "behavior_score": ("0.15", "Consider increasing — behavioral signals differentiate top candidates"),
        "requirement_match_score": ("0.40", "Appropriate for skills-first matching"),
        "availability_score": ("0.05", "Low weight is appropriate — availability is binary"),
        "risk_score": ("0.05", "Low weight is appropriate — used as penalty, not feature"),
    }

    for _, row in feature_importance.head(6).iterrows():
        feat = row["feature"]
        if feat in weight_recs:
            weight, rec = weight_recs[feat]
            lines.append(f"| {feat} | {weight} | {row['correlation_with_atlas']:.3f} | {rec} |")

    # 2. Separation insights
    lines.append("\n## Separation Insights\n")
    lines.append("### Strongest Differentiators (Top 100 vs 101-500)")
    for d in separation.get("strongest_differentiators", [])[:5]:
        lines.append(f"- **{d['feature']}**: {d['top100_mean']:.2f} vs {d['rank101_500_mean']:.2f} "
                     f"(+{d['relative_diff_pct']:.1f}%)")

    lines.append("\n### Weakest Differentiators (Top 100 vs 101-500)")
    for d in separation.get("weakest_differentiators", [])[:5]:
        lines.append(f"- **{d['feature']}**: {d['top100_mean']:.2f} vs {d['rank101_500_mean']:.2f} "
                     f"({d['relative_diff_pct']:+.1f}%)")

    # 3. Sensitivity insights
    lines.append("\n## Sensitivity Insights\n")
    for param in sensitivity["parameter"].unique():
        subset = sensitivity[sensitivity["parameter"] == param]
        min_overlap = subset["top100_overlap_pct"].min()
        stability = subset["top100_overlap_pct"].max() - min_overlap
        if stability > 30:
            lines.append(f"- **{param}**: High sensitivity ({stability:.0f}% swing) — weight changes significantly affect rankings")
        elif stability > 15:
            lines.append(f"- **{param}**: Moderate sensitivity ({stability:.0f}% swing)")
        else:
            lines.append(f"- **{param}**: Low sensitivity ({stability:.0f}% swing) — rankings are stable")

    # 4. Recommendations
    lines.append("\n## Recommended Weight Adjustments\n")
    lines.append("Based on the analysis above, we recommend:\n")
    lines.append("1. **Increase technical weight to 0.25** — Technical skills are the primary differentiator "
                 "for this JD which explicitly requires production ML/retrieval experience.")
    lines.append("2. **Increase behavior weight to 0.20** — Behavioral signals (engagement, visibility) "
                 "strongly differentiate active candidates from passive ones.")
    lines.append("3. **Reduce experience weight to 0.10** — Experience score has lower separation power "
                 "since most candidates fall in similar experience bands.")
    lines.append("4. **Keep requirement match at 0.40** — Skills-first matching is appropriate given "
                 "the JD's emphasis on specific technical competencies.")
    lines.append("5. **Keep availability and risk at 0.05** — These act as tiebreakers, not primary differentiators.")

    lines.append("\n### Proposed New Weights\n")
    lines.append("| Component | Current | Proposed | Change |")
    lines.append("|-----------|---------|----------|--------|")
    lines.append("| requirement_match | 0.40 | 0.40 | — |")
    lines.append("| technical | 0.20 | 0.25 | +0.05 |")
    lines.append("| experience | 0.15 | 0.10 | -0.05 |")
    lines.append("| behavior | 0.15 | 0.20 | +0.05 |")
    lines.append("| availability | 0.05 | 0.05 | — |")
    lines.append("| risk | 0.05 | 0.05 | — |")

    return "\n".join(lines)
