"""
Atlas AI - Candidate Intelligence Engine Pipeline
==================================================

Phase 1: Convert every candidate into a machine-readable intelligence profile.

This pipeline:
1. Loads the normalized candidate data
2. Discovers and ranks all behavioral signals
3. Engineers candidate-level features
4. Generates reports and output artifacts

Usage:
    python feature_pipeline.py
"""

import sys
import time
import numpy as np

# Reproducibility
np.random.seed(42)

from src.config import REPORTS_DIR, PROCESSED_DIR, REPORTS_ANALYSIS_DIR
from src.candidate.behavioral_discovery import discover_all_signals
from src.candidate.feature_engineering import engineer_candidate_features

import pandas as pd


def run_pipeline():
    """Run the Candidate Intelligence Engine pipeline."""
    start_time = time.time()

    print("=" * 70)
    print("  ATLAS AI - CANDIDATE INTELLIGENCE ENGINE")
    print("  Phase 1: Feature Engineering & Signal Discovery")
    print("=" * 70)

    # Ensure output directories exist
    REPORTS_DIR.mkdir(exist_ok=True)
    PROCESSED_DIR.mkdir(exist_ok=True)

    # Step 1: Load data
    print("\n[1/4] LOADING DATA...")
    print("-" * 40)
    input_path = PROCESSED_DIR / "normalized_candidates.parquet"
    if not input_path.exists():
        print(f"Error: {input_path} not found.")
        print("Run pipeline.py first to generate the normalized data.")
        sys.exit(1)

    df = pd.read_parquet(input_path)
    print(f"Loaded {len(df):,} candidates with {len(df.columns)} columns")

    # Step 2: Behavioral Signal Discovery
    print("\n[2/4] BEHAVIORAL SIGNAL DISCOVERY...")
    print("-" * 40)
    signal_results = discover_all_signals(df)

    # Save ranked signals
    ranked_path = REPORTS_ANALYSIS_DIR / "top_behavioral_signals.csv"
    signal_results["ranked_signals"].to_csv(ranked_path, index=False)
    print(f"\nSaved: {ranked_path}")

    # Step 3: Candidate Feature Engineering
    print("\n[3/4] CANDIDATE FEATURE ENGINEERING...")
    print("-" * 40)
    features = engineer_candidate_features(df)

    # Save features
    features_path = PROCESSED_DIR / "candidate_features.parquet"
    features.to_parquet(features_path, index=False)
    print(f"\nSaved: {features_path}")

    # Step 4: Generate Reports
    print("\n[4/4] GENERATING REPORTS...")
    print("-" * 40)

    # Feature summary report
    summary_lines = []
    summary_lines.append("# Atlas AI - Feature Summary Report\n")
    summary_lines.append(f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    summary_lines.append("---\n")

    summary_lines.append("## 1. Dataset Overview\n")
    summary_lines.append(f"- **Total candidates:** {len(features):,}")
    summary_lines.append(f"- **Total features:** {len(features.columns)}")
    summary_lines.append(f"- **Candidate ID column:** candidate_id\n")

    summary_lines.append("## 2. Feature Categories\n")
    summary_lines.append("### Technical Features\n")
    tech_cols = [c for c in features.columns if "skill_count" in c]
    for col in tech_cols:
        summary_lines.append(f"- **{col}:** mean={features[col].mean():.2f}, "
                           f"std={features[col].std():.2f}, "
                           f"max={features[col].max():.0f}")
    summary_lines.append("")

    summary_lines.append("### Experience Features\n")
    exp_cols = ["years_experience", "seniority_score", "leadership_score",
                "career_progression_score", "startup_experience_score"]
    for col in exp_cols:
        if col in features.columns:
            summary_lines.append(f"- **{col}:** mean={features[col].mean():.2f}, "
                               f"std={features[col].std():.2f}")
    summary_lines.append("")

    summary_lines.append("### Behavior Features\n")
    beh_cols = ["github_activity_score", "recruiter_engagement_score",
                "profile_visibility_score", "interview_success_score",
                "responsiveness_score"]
    for col in beh_cols:
        if col in features.columns:
            summary_lines.append(f"- **{col}:** mean={features[col].mean():.2f}, "
                               f"std={features[col].std():.2f}")
    summary_lines.append("")

    summary_lines.append("### Availability Features\n")
    avail_cols = ["notice_period_score", "recent_activity_score", "open_to_work"]
    for col in avail_cols:
        if col in features.columns:
            summary_lines.append(f"- **{col}:** mean={features[col].mean():.2f}, "
                               f"std={features[col].std():.2f}")
    summary_lines.append("")

    summary_lines.append("### Risk Features\n")
    risk_cols = ["duplicate_penalty", "anomaly_penalty", "timeline_consistency_score"]
    for col in risk_cols:
        if col in features.columns:
            summary_lines.append(f"- **{col}:** mean={features[col].mean():.2f}, "
                               f"std={features[col].std():.2f}")
    summary_lines.append("")

    summary_lines.append("## 3. Composite Scores\n")
    composite_cols = ["technical_score", "experience_score", "behavior_score",
                      "availability_score", "risk_score"]
    for col in composite_cols:
        if col in features.columns:
            summary_lines.append(f"- **{col}:** mean={features[col].mean():.1f}, "
                               f"std={features[col].std():.1f}, "
                               f"min={features[col].min():.1f}, "
                               f"max={features[col].max():.1f}")
    summary_lines.append("")

    summary_lines.append("## 4. Top Behavioral Signals\n")
    top_signals = signal_results["top_50"].head(20)
    summary_lines.append("| Rank | Signal | Quality | Richness | Uniqueness | Composite |")
    summary_lines.append("|------|--------|---------|----------|------------|-----------|")
    for _, row in top_signals.iterrows():
        summary_lines.append(
            f"| {int(row['rank'])} | {row['column'][:40]} | "
            f"{row['data_quality_score']:.1f} | "
            f"{row['information_richness_score']:.1f} | "
            f"{row['uniqueness_score']:.1f} | "
            f"{row['composite_score']:.1f} |"
        )
    summary_lines.append("")

    summary_lines.append("## 5. Feature Distributions\n")
    summary_lines.append("### Numeric Features\n")
    numeric_features = features.select_dtypes(include=["float64", "int64"]).columns
    for col in numeric_features[:30]:  # Limit to first 30
        summary_lines.append(f"- **{col}:** mean={features[col].mean():.3f}, "
                           f"std={features[col].std():.3f}, "
                           f"min={features[col].min():.3f}, "
                           f"max={features[col].max():.3f}")
    summary_lines.append("")

    summary_lines.append("---\n")
    summary_lines.append("*Report generated by Atlas AI Candidate Intelligence Engine*\n")

    # Save summary
    summary_path = REPORTS_ANALYSIS_DIR / "feature_summary.md"
    summary_path.write_text("\n".join(summary_lines), encoding="utf-8")
    print(f"Saved: {summary_path}")

    # Feature distributions CSV
    dist_data = []
    for col in features.columns:
        if col == "candidate_id":
            continue
        dist_data.append({
            "feature": col,
            "dtype": str(features[col].dtype),
            "mean": round(float(features[col].mean()), 4) if features[col].dtype in ["float64", "int64"] else None,
            "std": round(float(features[col].std()), 4) if features[col].dtype in ["float64", "int64"] else None,
            "min": round(float(features[col].min()), 4) if features[col].dtype in ["float64", "int64"] else None,
            "max": round(float(features[col].max()), 4) if features[col].dtype in ["float64", "int64"] else None,
            "non_null": int(features[col].notna().sum()),
            "missing_pct": round(float(features[col].isna().sum() / len(features) * 100), 2),
        })
    dist_df = pd.DataFrame(dist_data)
    dist_path = REPORTS_ANALYSIS_DIR / "feature_distributions.csv"
    dist_df.to_csv(dist_path, index=False)
    print(f"Saved: {dist_path}")

    elapsed = time.time() - start_time
    print(f"\n{'=' * 70}")
    print(f"  PIPELINE COMPLETE")
    print(f"  Total time: {elapsed:.1f} seconds")
    print(f"{'=' * 70}")
    print(f"\nOutput artifacts:")
    print(f"  Data:  {features_path}")
    print(f"  Reports:")
    print(f"    - {ranked_path}")
    print(f"    - {summary_path}")
    print(f"    - {dist_path}")


if __name__ == "__main__":
    run_pipeline()
