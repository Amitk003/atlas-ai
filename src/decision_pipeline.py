"""
Decision Intelligence Pipeline - Phase 8
Transforms rankings into recruiter decisions with hire recommendations,
confidence scores, decision explanations, and risk summaries.
"""
import sys
import os
import time
import pandas as pd
from src.config import REPORTS_FINAL_DIR
from src.decision.decision_engine import generate_decisions_batch, generate_decision_board_report


def main():
    start = time.time()

    # ── Load inputs ────────────────────────────────────────────────────────
    print("Loading data...")
    hybrid = pd.read_parquet("data_processed/candidate_hybrid_rankings.parquet")
    explanations = pd.read_parquet("data_processed/candidate_explanations.parquet")
    features = pd.read_parquet("data_processed/candidate_features.parquet")

    print(f"  Hybrid rankings: {hybrid.shape}")
    print(f"  Explanations: {explanations.shape}")
    print(f"  Features: {features.shape}")

    # ── Generate decisions ─────────────────────────────────────────────────
    decisions = generate_decisions_batch(hybrid, explanations, features)

    # ── Export outputs ─────────────────────────────────────────────────────
    print("\nExporting outputs...")

    os.makedirs("reports", exist_ok=True)

    # Parquet output
    output_cols = ["candidate_id", "hybrid_rank", "decision", "confidence", "risk_level", "decision_reasoning"]
    decisions[output_cols].to_parquet("data_processed/candidate_decisions.parquet", index=False)
    print("  -> data_processed/candidate_decisions.parquet")

    # Markdown report
    report = generate_decision_board_report(decisions)
    with open(str(REPORTS_FINAL_DIR / "top_100_decision_board.md"), "w", encoding="utf-8") as f:
        f.write(report)
    print(f"  -> {REPORTS_FINAL_DIR}/top_100_decision_board.md")

    elapsed = time.time() - start

    # ── Summary ────────────────────────────────────────────────────────────
    print(f"\nPhase 8 complete in {elapsed:.1f}s")
    print("\n" + "=" * 60)
    print("DECISION INTELLIGENCE SUMMARY")
    print("=" * 60)
    print(f"Total candidates processed: {len(decisions)}")

    dec_counts = decisions["decision"].value_counts()
    print("\nDecision Distribution:")
    for dec, count in dec_counts.items():
        print(f"  {dec}: {count} ({count/len(decisions)*100:.1f}%)")

    risk_counts = decisions["risk_level"].value_counts()
    print("\nRisk Distribution:")
    for risk, count in risk_counts.items():
        print(f"  {risk}: {count} ({count/len(decisions)*100:.1f}%)")

    print(f"\nMean confidence: {decisions['confidence'].mean():.1f}%")
    print(f"Median confidence: {decisions['confidence'].median():.1f}%")
    print("=" * 60)


if __name__ == "__main__":
    main()
