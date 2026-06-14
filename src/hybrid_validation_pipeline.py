"""
Hybrid Ranking Validation Pipeline - Phase 7
Validates whether semantic reranking improves ranking quality or introduces noise.
"""
import sys
import os
import time
import pandas as pd
from src.config import REPORTS_VALIDATION_DIR
from src.validation.hybrid_validation import run_validation, generate_validation_report, generate_weight_tuning_report


def main():
    start = time.time()

    # ── Load inputs ────────────────────────────────────────────────────────
    print("Loading data...")
    rankings = pd.read_parquet("data_processed/candidate_rankings.parquet")
    hybrid = pd.read_parquet("data_processed/candidate_hybrid_rankings.parquet")
    features = pd.read_parquet("data_processed/candidate_features.parquet")
    explanations = pd.read_parquet("data_processed/candidate_explanations.parquet")

    print(f"  Rankings: {rankings.shape}")
    print(f"  Hybrid: {hybrid.shape}")
    print(f"  Features: {features.shape}")
    print(f"  Explanations: {explanations.shape}")

    # ── Run validation ─────────────────────────────────────────────────────
    results = run_validation(rankings, hybrid, features, explanations)

    # ── Generate reports ───────────────────────────────────────────────────
    print("\nGenerating reports...")

    os.makedirs("reports", exist_ok=True)

    # Main validation report
    report = generate_validation_report(
        top20=results["top20_comparison"],
        promotions=results["promotions"],
        demotions=results["demotions"],
        correlations=results["correlations"],
        weight_results=results["weight_results"],
        summary=results["summary"],
    )
    with open(str(REPORTS_VALIDATION_DIR / "hybrid_ranking_validation.md"), "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  -> {REPORTS_VALIDATION_DIR}/hybrid_ranking_validation.md")

    # Weight tuning report
    weight_report = generate_weight_tuning_report(results["weight_results"])
    with open(str(REPORTS_VALIDATION_DIR / "hybrid_weight_tuning.md"), "w", encoding="utf-8") as f:
        f.write(weight_report)
    print(f"  -> {REPORTS_VALIDATION_DIR}/hybrid_weight_tuning.md")

    # Save correlation data
    results["correlations"].to_csv(str(REPORTS_VALIDATION_DIR / "correlation_analysis.csv"), index=False)
    print(f"  -> {REPORTS_VALIDATION_DIR}/correlation_analysis.csv")

    # Save weight optimization results
    results["weight_results"].to_csv(str(REPORTS_VALIDATION_DIR / "weight_optimization.csv"), index=False)
    print(f"  -> {REPORTS_VALIDATION_DIR}/weight_optimization.csv")

    # Save promotion/demotion audit data
    results["promotions"].to_csv(str(REPORTS_VALIDATION_DIR / "promotion_audit.csv"), index=False)
    results["demotions"].to_csv(str(REPORTS_VALIDATION_DIR / "demotion_audit.csv"), index=False)
    print(f"  -> {REPORTS_VALIDATION_DIR}/promotion_audit.csv")
    print(f"  -> {REPORTS_VALIDATION_DIR}/demotion_audit.csv")

    elapsed = time.time() - start
    print(f"\nPhase 7 complete in {elapsed:.1f}s")

    # ── Summary ────────────────────────────────────────────────────────────
    s = results["summary"]
    print("\n" + "=" * 60)
    print("HYBRID RANKING VALIDATION SUMMARY")
    print("=" * 60)
    print(f"Top 20 Overlap:     {s['top20_overlap']}/20")
    print(f"Atlas-only:         {s['atlas_only']}")
    print(f"Hybrid-only:        {s['hybrid_only']}")
    print(f"Avg Promotion:      +{s['mean_promotion_change']:.1f} positions")
    print(f"Avg Demotion:       {s['mean_demotion_change']:.1f} positions")
    print()

    # Top weight config
    wr = results["weight_results"]
    best = wr.loc[wr["mean_technical"].idxmax()]
    print(f"Best Atlas overlap:  {wr['atlas_top100_overlap'].max()}/100 at {wr.loc[wr['atlas_top100_overlap'].idxmax(), 'atlas_weight']:.2f} Atlas weight")
    print(f"Best technical:      {wr['mean_technical'].max():.4f} at {best['atlas_weight']:.2f} Atlas weight")
    print("=" * 60)


if __name__ == "__main__":
    main()
