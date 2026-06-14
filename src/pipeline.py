"""
Atlas AI - Data Intelligence Layer Pipeline
============================================

Phase 0: Complete dataset understanding before any ranking or AI modeling.

This pipeline:
1. Ingests and normalizes all candidate data
2. Explores the dataset structure and fields
3. Analyzes candidate intelligence (experience, titles, education)
4. Analyzes skills distribution and categorization
5. Analyzes career progression and distributions
6. Analyzes behavioral signals with correlations and outliers
7. Performs data quality checks
8. Generates comprehensive reports

Usage:
    python pipeline.py [--data-dir PATH]
"""

import sys
import argparse
import time
import pandas as pd
from pathlib import Path
from tqdm import tqdm

from src.config import DATA_DIR, REPORTS_DIR, PROCESSED_DIR, REPORTS_ANALYSIS_DIR
from src.data.data_loader import load_raw, flatten_nested_dict, discover_data_files
from src.data.exploration import generate_exploration_report
from src.candidate.candidate_analysis import run_candidate_analysis
from src.candidate.skills_analysis import run_skills_analysis
from src.candidate.career_analysis import run_career_analysis
from src.candidate.behavioral_analysis import run_behavioral_analysis
from src.data.quality_analysis import run_quality_analysis
from src.reporting.report_generator import generate_all_reports


def format_duration(seconds: float) -> str:
    """Format seconds into a human-readable string."""
    if seconds < 60:
        return f"{seconds:.0f}s"
    m, s = divmod(int(seconds), 60)
    return f"{m}m {s}s"


def run_pipeline(data_dir: Path = DATA_DIR) -> None:
    """Run the complete data intelligence pipeline."""
    start_time = time.time()
    step_times = []

    print("=" * 70)
    print("  ATLAS AI - DATA INTELLIGENCE LAYER")
    print("  Phase 0: Dataset Understanding")
    print("=" * 70)

    # Ensure output directories exist
    REPORTS_DIR.mkdir(exist_ok=True)
    PROCESSED_DIR.mkdir(exist_ok=True)

    total_steps = 8

    def run_step(step_num: int, label: str, fn):
        step_start = time.time()
        elapsed_so_far = time.time() - start_time
        if step_times:
            avg = sum(step_times) / len(step_times)
            eta = avg * (total_steps - step_num)
            eta_str = f"  ETA: ~{format_duration(eta)}"
        else:
            eta_str = ""
        print(f"\n[{step_num}/{total_steps}] {label}  (elapsed: {format_duration(elapsed_so_far)}{eta_str})")
        print("-" * 40)
        result = fn()
        step_elapsed = time.time() - step_start
        step_times.append(step_elapsed)
        print(f"  -> done in {format_duration(step_elapsed)}")
        return result

    # Step 1: Data Ingestion
    raw_records = run_step(1, "LOADING DATA", lambda: load_raw(data_dir))
    flat_records = [flatten_nested_dict(r) for r in tqdm(raw_records, desc="Normalizing")]
    df = pd.DataFrame(flat_records)
    print(f"  Normalized: {df.shape[0]:,} candidates, {df.shape[1]} columns")

    # Step 2: Dataset Exploration
    exploration = run_step(2, "EXPLORING DATASET", lambda: generate_exploration_report(df, raw_records))

    # Step 3: Candidate Intelligence Analysis
    candidate_analysis = run_step(3, "ANALYZING CANDIDATES", lambda: run_candidate_analysis(df))

    # Step 4: Skills Analysis
    skills_analysis = run_step(4, "ANALYZING SKILLS", lambda: run_skills_analysis(df))

    # Step 5: Career Analysis
    col_map = candidate_analysis.get("column_map", {})
    career_analysis = run_step(5, "ANALYZING CAREERS", lambda: run_career_analysis(df, col_map))

    # Step 6: Behavioral Signal Analysis
    behavioral_analysis = run_step(6, "ANALYZING BEHAVIORAL SIGNALS", lambda: run_behavioral_analysis(df))

    # Step 7: Data Quality Analysis
    quality_analysis = run_step(7, "ANALYZING DATA QUALITY", lambda: run_quality_analysis(df))

    # Step 8: Generate Reports
    artifacts = run_step(8, "GENERATING REPORTS", lambda: generate_all_reports(
        exploration, candidate_analysis, skills_analysis,
        career_analysis, behavioral_analysis, quality_analysis, df
    ))

    elapsed = time.time() - start_time

    print("\n" + "=" * 70)
    print("  PHASE 0 COMPLETE")
    print(f"  Total time: {format_duration(elapsed)}")
    print("=" * 70)
    print(f"\nOutput artifacts:")
    print(f"  Reports:     {REPORTS_DIR}")
    print(f"  Processed:   {PROCESSED_DIR}")
    print(f"\nKey files:")
    for name, path in artifacts.items():
        print(f"  - {path}")


def main():
    parser = argparse.ArgumentParser(description="Atlas AI Data Intelligence Pipeline")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DATA_DIR,
        help=f"Path to data directory (default: {DATA_DIR})",
    )
    args = parser.parse_args()

    if not args.data_dir.exists():
        print(f"Error: Data directory not found: {args.data_dir}")
        print(f"Please place your dataset files in: {DATA_DIR}")
        print(f"Supported formats: .json, .jsonl, .csv, .parquet, .ndjson")
        sys.exit(1)

    # Check if there are any data files
    files = discover_data_files(args.data_dir)
    if not files:
        print(f"Error: No data files found in {args.data_dir}")
        print(f"Supported formats: .json, .jsonl, .csv, .parquet, .ndjson")
        sys.exit(1)

    run_pipeline(args.data_dir)


if __name__ == "__main__":
    main()
