"""
Atlas AI — Master Pipeline
===========================

Runs all 9 phases of the Atlas AI pipeline end-to-end in sequence,
followed by the executive report generator and submission CSV.

Phases:
  0. Data Intelligence Layer          (pipeline.py)
  1. Feature Engineering              (feature_pipeline.py)
  2. JD Intelligence                  (jd_pipeline.py)
  3. Atlas Ranking Engine             (ranking_pipeline.py)
  4. Explainability Layer             (explanation_pipeline.py)
  5. Ranking Validation               (validation_pipeline.py)
  6. Semantic Retrieval & Reranking   (hybrid_pipeline.py)
  7. Hybrid Validation                (hybrid_validation_pipeline.py)
  8. Decision Intelligence            (decision_pipeline.py)
  9. Executive Report + Submission CSV

Usage:
    python run_all.py [--jd PATH]

The --jd flag overrides the default JD file (jd_full.txt).
"""

import sys
import os
import time
import argparse

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def format_duration(seconds: float) -> str:
    """Format seconds into a human-readable string like '1m 23s' or '45s'."""
    if seconds < 60:
        return f"{seconds:.0f}s"
    m, s = divmod(int(seconds), 60)
    return f"{m}m {s}s"


def progress_bar(current: int, total: int, width: int = 30) -> str:
    """Render a text-based progress bar."""
    filled = int(width * current / total)
    bar = "=" * filled + ">" + " " * (width - filled - 1)
    pct = current / total * 100
    return f"[{bar}] {current}/{total} ({pct:.0f}%)"


# ── Phase wrappers ──────────────────────────────────────────────────────

def run_phase_0():
    """Phase 0: Data Intelligence Layer."""
    from src.pipeline import run_pipeline
    run_pipeline()


def run_phase_1():
    """Phase 1: Feature Engineering & Signal Discovery."""
    from src.feature_pipeline import run_pipeline
    run_pipeline()


def run_phase_2(jd_path: str):
    """Phase 2: JD Intelligence."""
    from src.jd_pipeline import run_jd_pipeline
    run_jd_pipeline(jd_path)


def run_phase_3():
    """Phase 3: Atlas Ranking Engine."""
    from src.ranking_pipeline import run_ranking_pipeline
    run_ranking_pipeline()


def run_phase_4():
    """Phase 4: Narrative & Explainability."""
    from src.explanation_pipeline import run_explanation_pipeline
    run_explanation_pipeline()


def run_phase_5():
    """Phase 5: Ranking Validation & Signal Importance."""
    from src.validation_pipeline import run_validation_pipeline
    run_validation_pipeline()


def run_phase_6():
    """Phase 6: Semantic Retrieval & Reranking."""
    from src.hybrid_pipeline import run_hybrid_pipeline
    run_hybrid_pipeline()


def run_phase_7():
    """Phase 7: Hybrid Ranking Validation."""
    from src.hybrid_validation_pipeline import main as run_hybrid_validation
    run_hybrid_validation()


def run_phase_8():
    """Phase 8: Decision Intelligence."""
    from src.decision_pipeline import main as run_decision
    run_decision()


def run_phase_9():
    """Phase 9: Executive Report + Submission CSV."""
    from src.reporting.executive_report import main as run_executive_report
    from src.generate_submission import main as run_submission

    print("\n" + "=" * 70)
    print("  PHASE 9: EXECUTIVE REPORT")
    print("=" * 70)
    run_executive_report()

    print("\n" + "=" * 70)
    print("  PHASE 9: SUBMISSION CSV")
    print("=" * 70)
    run_submission()


# ── Main orchestrator ───────────────────────────────────────────────────

PHASES = [
    ("Phase 0", "Data Intelligence Layer", run_phase_0),
    ("Phase 1", "Feature Engineering", run_phase_1),
    ("Phase 2", "JD Intelligence", None),       # needs jd_path arg
    ("Phase 3", "Atlas Ranking Engine", run_phase_3),
    ("Phase 4", "Explainability Layer", run_phase_4),
    ("Phase 5", "Ranking Validation", run_phase_5),
    ("Phase 6", "Semantic Retrieval", run_phase_6),
    ("Phase 7", "Hybrid Validation", run_phase_7),
    ("Phase 8", "Decision Intelligence", run_phase_8),
    ("Phase 9", "Executive Report + Submission", run_phase_9),
]


def main():
    parser = argparse.ArgumentParser(description="Atlas AI — Master Pipeline")
    parser.add_argument(
        "--jd", type=str, default="src/jd_full.txt",
        help="Path to job description file (default: src/jd_full.txt)",
    )
    parser.add_argument(
        "--start", type=int, default=0,
        help="Phase to start from (0-9, default: 0)",
    )
    parser.add_argument(
        "--end", type=int, default=9,
        help="Phase to end at (0-9, default: 9)",
    )
    args = parser.parse_args()

    total_start = time.time()
    timings = []

    # Count how many phases we'll actually run
    active_phases = sum(1 for i, _ in enumerate(PHASES) if args.start <= i <= args.end)
    phase_index = 0

    print()
    print("=" * 70)
    print("  ATLAS AI — MASTER PIPELINE")
    print("  Intelligent Candidate Discovery & Ranking System")
    print("=" * 70)
    print(f"\n  JD file:      {args.jd}")
    print(f"  Phase range:  {args.start} → {args.end}")
    print(f"  Total phases: {active_phases}")
    print()

    for phase_num, (phase_id, phase_name, phase_fn) in enumerate(PHASES):
        if phase_num < args.start or phase_num > args.end:
            continue

        phase_index += 1
        phase_start = time.time()
        overall_elapsed = time.time() - total_start

        # Compute ETA based on average time per completed phase
        if len(timings) > 0:
            avg_time = sum(t[2] for t in timings) / len(timings)
            remaining_phases = active_phases - phase_index
            eta = avg_time * remaining_phases
            eta_str = f"  ETA: ~{format_duration(eta)}"
        else:
            eta_str = "  ETA: calculating..."

        print()
        print("#" * 70)
        print(f"  [{phase_index}/{active_phases}] {phase_id}: {phase_name}")
        print(f"  {progress_bar(phase_index, active_phases)}  Elapsed: {format_duration(overall_elapsed)}{eta_str}")
        print("#" * 70)

        try:
            if phase_num == 2:
                run_phase_2(args.jd)
            else:
                phase_fn()

            elapsed = time.time() - phase_start
            timings.append((phase_id, phase_name, elapsed, "OK"))
            print(f"\n  {phase_id} completed in {format_duration(elapsed)}")

        except Exception as e:
            elapsed = time.time() - phase_start
            timings.append((phase_id, phase_name, elapsed, f"FAILED: {e}"))
            print(f"\n  {phase_id} FAILED in {format_duration(elapsed)}: {e}")
            import traceback
            traceback.print_exc()
            print(f"\n  Stopping pipeline at {phase_id}. Fix the error and re-run with --start {phase_num}")
            sys.exit(1)

    # ── Summary ──────────────────────────────────────────────────────────
    total_elapsed = time.time() - total_start

    print()
    print()
    print("=" * 70)
    print("  PIPELINE COMPLETE — TIMING SUMMARY")
    print("=" * 70)
    print(f"\n  {'Phase':<12} {'Name':<30} {'Time':>8}  {'Status'}")
    print("  " + "-" * 64)

    for phase_id, name, elapsed, status in timings:
        status_str = "OK" if status == "OK" else "FAILED"
        print(f"  {phase_id:<12} {name:<30} {format_duration(elapsed):>8}  {status_str}")

    print("  " + "-" * 64)
    print(f"  {'TOTAL':<12} {'':<30} {format_duration(total_elapsed):>8}")

    print()
    print("  Output artifacts:")
    print("    data_processed/")
    print("      normalized_candidates.parquet")
    print("      candidate_features.parquet")
    print("      candidate_rankings.parquet")
    print("      candidate_explanations.parquet")
    print("      candidate_hybrid_rankings.parquet")
    print("      candidate_decisions.parquet")
    print("      jd_requirements.json")
    print("    reports/")
    print("      feature_importance.csv")
    print("      behavioral_signal_importance.csv")
    print("      sensitivity_analysis.md")
    print("      ranking_improvement_opportunities.md")
    print("      hybrid_ranking_analysis.md")
    print("      hybrid_ranking_validation.md")
    print("      hybrid_weight_tuning.md")
    print("      top_100_dossier.md")
    print("      top_100_decision_board.md")
    print("      atlas_ai_executive_report.md")
    print("    final_submission/")
    print("      top_100_candidates.csv")
    print("    docs/diagrams/")
    print("      *.mmd + *.png (5 architecture diagrams)")
    print()
    print("=" * 70)


if __name__ == "__main__":
    main()
