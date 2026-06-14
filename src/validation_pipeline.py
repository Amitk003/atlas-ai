"""Validation Pipeline - Ranking validation and signal importance analysis."""

import json
import os
import sys
import time
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

from src.config import REPORTS_VALIDATION_DIR
from src.ranking.ranking_analysis import (
    compare_cohorts,
    compute_feature_importance,
    analyze_candidate_separation,
    compute_behavioral_signal_importance,
)
from src.validation.sensitivity_analysis import (
    run_sensitivity_analysis,
    generate_sensitivity_summary,
    generate_improvement_recommendations,
)


def run_validation_pipeline(
    rankings_path: str = "data_processed/candidate_rankings.parquet",
    features_path: str = "data_processed/candidate_features.parquet",
    jd_path: str = "data_processed/jd_requirements.json",
):
    """Run the full ranking validation pipeline."""
    start = time.time()

    REPORTS_VALIDATION_DIR.mkdir(exist_ok=True)

    print("=" * 60)
    print("RANKING VALIDATION & SIGNAL IMPORTANCE")
    print("=" * 60)

    # === Load inputs ===
    print("\n[1/7] Loading inputs...")
    rankings = pd.read_parquet(rankings_path)
    features = pd.read_parquet(features_path)
    print(f"  Rankings: {len(rankings):,} candidates")
    print(f"  Features: {len(features):,} candidates")

    # === Step 1: Cohort Comparison ===
    print("\n[2/7] Computing cohort comparisons...")
    cohort_comparison = compare_cohorts(rankings, features)
    print("  Cohort comparison:")
    for _, row in cohort_comparison.iterrows():
        print(f"    {row['cohort']:15s} (n={int(row['count']):>7,}): "
              f"atlas={row.get('mean_atlas_score', 0):.1f}, "
              f"technical={row.get('mean_technical_score', 0):.1f}, "
              f"experience={row.get('mean_experience_score', 0):.1f}, "
              f"behavior={row.get('mean_behavior_score', 0):.1f}")

    # === Step 2: Feature Importance ===
    print("\n[3/7] Computing feature importance...")
    feature_importance = compute_feature_importance(rankings, features)
    print("  Top 10 features by correlation with Atlas Score:")
    for _, row in feature_importance.head(10).iterrows():
        print(f"    {row['rank']:2d}. {row['feature']:30s}: r={row['correlation_with_atlas']:.4f}")

    # Save feature importance
    fi_path = str(REPORTS_VALIDATION_DIR / "feature_importance.csv")
    feature_importance.to_csv(fi_path, index=False)
    print(f"  Saved: {fi_path}")

    # === Step 3: Candidate Separation ===
    print("\n[4/7] Analyzing candidate separation...")
    separation = analyze_candidate_separation(rankings, features)
    print("  Strongest differentiators (Top 100 vs 101-500):")
    for d in separation["strongest_differentiators"][:5]:
        print(f"    {d['feature']:30s}: {d['top100_mean']:.2f} vs {d['rank101_500_mean']:.2f} "
              f"(+{d['relative_diff_pct']:.1f}%)")
    print("  Weakest differentiators:")
    for d in separation["weakest_differentiators"][:5]:
        print(f"    {d['feature']:30s}: {d['top100_mean']:.2f} vs {d['rank101_500_mean']:.2f} "
              f"({d['relative_diff_pct']:+.1f}%)")

    # === Step 4: Behavioral Signal Importance ===
    print("\n[5/7] Computing behavioral signal importance...")
    behavioral_importance = compute_behavioral_signal_importance(rankings, features)
    print("  Behavioral signal importance:")
    for _, row in behavioral_importance.iterrows():
        print(f"    {row['rank']:2d}. {row['signal']:30s}: r={row['correlation_with_atlas']:.4f}, "
              f"lift={row['lift_in_top100_pct']:+.1f}%")

    # Save behavioral signal importance
    bsi_path = str(REPORTS_VALIDATION_DIR / "behavioral_signal_importance.csv")
    behavioral_importance.to_csv(bsi_path, index=False)
    print(f"  Saved: {bsi_path}")

    # === Step 5: Sensitivity Analysis ===
    print("\n[6/7] Running sensitivity analysis...")
    sensitivity = run_sensitivity_analysis(rankings)

    # Save sensitivity summary as markdown
    sensitivity_md = generate_sensitivity_summary(sensitivity)
    sens_path = str(REPORTS_VALIDATION_DIR / "sensitivity_analysis.md")
    with open(sens_path, "w", encoding="utf-8") as f:
        f.write(sensitivity_md)
    print(f"  Saved: {sens_path}")

    # === Step 6: Recommendations ===
    print("\n[7/7] Generating improvement recommendations...")
    recommendations_md = generate_improvement_recommendations(
        cohort_comparison, feature_importance, separation,
        behavioral_importance, sensitivity,
    )
    rec_path = str(REPORTS_VALIDATION_DIR / "ranking_improvement_opportunities.md")
    with open(rec_path, "w", encoding="utf-8") as f:
        f.write(recommendations_md)
    print(f"  Saved: {rec_path}")

    # === Summary ===
    elapsed = time.time() - start
    print(f"\n{'=' * 60}")
    print(f"VALIDATION PIPELINE COMPLETE in {elapsed:.1f}s")
    print(f"{'=' * 60}")

    print(f"\nReports generated:")
    print(f"  - {fi_path}")
    print(f"  - {bsi_path}")
    print(f"  - {sens_path}")
    print(f"  - {rec_path}")

    return {
        "cohort_comparison": cohort_comparison,
        "feature_importance": feature_importance,
        "separation": separation,
        "behavioral_importance": behavioral_importance,
        "sensitivity": sensitivity,
    }


if __name__ == "__main__":
    run_validation_pipeline()
