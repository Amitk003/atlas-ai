"""Explanation Pipeline - Generate recruiter-style explanations for ranked candidates."""

import json
import os
import sys
import time
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

from src.explainability.narrative_builder import build_narratives_batch
from src.explainability.evidence_extractor import extract_evidence_batch
from src.explainability.explanation_generator import generate_selection_reasons_batch
from src.explainability.gap_analyzer import analyze_gaps_batch


def run_explanation_pipeline(
    rankings_path: str = "data_processed/candidate_rankings.parquet",
    candidates_path: str = "data_processed/normalized_candidates.parquet",
    features_path: str = "data_processed/candidate_features.parquet",
    jd_path: str = "data_processed/jd_requirements.json",
    output_dir: str = "data_processed",
    top_n: int = 100,
):
    """Run the full explanation pipeline."""
    start = time.time()

    os.makedirs(output_dir, exist_ok=True)
    from src.config import REPORTS_FINAL_DIR
    REPORTS_FINAL_DIR.mkdir(exist_ok=True)

    print("=" * 60)
    print("CANDIDATE NARRATIVE & EXPLAINABILITY ENGINE")
    print("=" * 60)

    # === Load inputs ===
    print("\n[1/6] Loading inputs...")
    rankings = pd.read_parquet(rankings_path)
    raw = pd.read_parquet(candidates_path)
    features = pd.read_parquet(features_path)
    with open(jd_path, "r", encoding="utf-8") as f:
        jd = json.load(f)
    print(f"  Rankings: {len(rankings):,} candidates")
    print(f"  Raw profiles: {len(raw):,} candidates")
    print(f"  Features: {len(features):,} candidates")
    print(f"  JD: {jd.get('job_title', 'Unknown')} at {jd.get('company', 'Unknown')}")

    # === Step 1: Build Narratives ===
    print("\n[2/6] Building candidate narratives...")
    narratives = build_narratives_batch(rankings, raw, features, jd)

    # === Step 2: Extract Evidence ===
    print("\n[3/6] Extracting candidate evidence...")
    evidence = extract_evidence_batch(rankings, raw, features, jd)

    # === Step 3: Generate Selection Reasons ===
    print("\n[4/6] Generating selection reasons...")
    reasons = generate_selection_reasons_batch(rankings, raw, features, jd)

    # === Step 4: Analyze Gaps ===
    print("\n[5/6] Analyzing candidate gaps...")
    gaps = analyze_gaps_batch(rankings, raw, features, jd)

    # === Step 5: Combine and Export ===
    print("\n[6/6] Generating outputs...")

    # Combine all explanations
    explanations = rankings[["candidate_id", "atlas_score", "rank"]].copy()
    explanations = explanations.merge(narratives, on="candidate_id", how="left")
    explanations = explanations.merge(evidence, on="candidate_id", how="left")
    explanations = explanations.merge(reasons, on="candidate_id", how="left")
    explanations = explanations.merge(gaps, on="candidate_id", how="left")

    # Sort by rank
    explanations = explanations.sort_values("rank").reset_index(drop=True)

    # Save parquet
    parquet_path = os.path.join(output_dir, "candidate_explanations.parquet")
    explanations.to_parquet(parquet_path, index=False)
    print(f"  Saved: {parquet_path}")

    # === Generate Top 100 Dossier ===
    print("\n  Generating top 100 dossier...")
    top100 = explanations.head(top_n)
    from src.config import REPORTS_FINAL_DIR
    dossier_path = str(REPORTS_FINAL_DIR / "top_100_dossier.md")
    _write_top_100_dossier(dossier_path, top100, jd, time.time() - start)
    print(f"  Saved: {dossier_path}")

    # === Print Summary ===
    elapsed = time.time() - start
    print(f"\n{'=' * 60}")
    print(f"EXPLANATION PIPELINE COMPLETE in {elapsed:.1f}s")
    print(f"{'=' * 60}")

    # Show top 5 examples
    print(f"\nTop 5 Candidate Explanations:")
    print("-" * 60)
    for _, row in top100.head(5).iterrows():
        print(f"\nRank #{int(row['rank'])} | {row['candidate_id']} | Atlas: {row['atlas_score']:.1f}")
        print(f"  Summary: {row['candidate_summary'][:120]}...")
        print(f"  Reason: {row['selection_reason'][:120]}...")
        print(f"  Gaps: {row['missing_requirements'][:100]}...")

    # Gap distribution
    gap_counts = explanations["missing_requirements"].str.split("; ").apply(len)
    print(f"\nGap distribution:")
    print(f"  Mean gaps per candidate: {gap_counts.mean():.1f}")
    print(f"  Median: {gap_counts.median():.0f}")
    print(f"  Max: {gap_counts.max()}")

    return explanations


def _write_top_100_dossier(
    filepath: str,
    top100: pd.DataFrame,
    jd: dict,
    elapsed: float,
):
    """Write the top 100 candidate dossier as markdown."""
    lines = []
    lines.append("# Top 100 Candidate Dossier")
    lines.append(f"\n**Job:** {jd.get('job_title', 'Unknown')} at {jd.get('company', 'Unknown')}")
    lines.append(f"**Generated:** {time.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**Processing time:** {elapsed:.1f}s")
    lines.append(f"**Total candidates analyzed:** {len(top100):,}")

    # Must-have skills reference
    lines.append("\n## Job Requirements Reference\n")
    lines.append("**Must-have skills:**")
    for s in jd.get("must_have_skills", []):
        lines.append(f"- {s}")
    lines.append("\n**Nice-to-have skills:**")
    for s in jd.get("nice_to_have_skills", []):
        lines.append(f"- {s}")

    # Candidate dossiers
    lines.append("\n---\n")
    for _, row in top100.iterrows():
        rank = int(row.get("rank", 0))
        cid = row.get("candidate_id", "Unknown")
        atlas = row.get("atlas_score", 0)
        summary = row.get("candidate_summary", "")
        reason = row.get("selection_reason", "")
        evidence_str = row.get("top_evidence", "")
        gaps = row.get("missing_requirements", "")

        lines.append(f"## #{rank} — {cid}")
        lines.append(f"\n**Atlas Score:** {atlas:.1f}/100")
        lines.append(f"\n### Summary\n{summary}")
        lines.append(f"\n### Selection Reason\n{reason}")

        # Parse evidence dict string
        lines.append(f"\n### Evidence\n{evidence_str}")

        # Risks / gaps
        lines.append(f"\n### Potential Risks / Gaps\n{gaps}")

        lines.append("\n---\n")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    run_explanation_pipeline()
