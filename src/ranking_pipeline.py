"""Ranking Pipeline - End-to-end candidate ranking using features + JD requirements."""

import json
import os
import sys
import time
import pandas as pd
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

# Reproducibility
np.random.seed(42)

from src.config import REPORTS_ANALYSIS_DIR, REPORTS_FINAL_DIR
from src.candidate.candidate_skill_mapper import map_candidate_skills, get_all_categories
from src.job.requirement_matcher import (
    compute_requirement_match_scores,
    compute_experience_match,
    compute_leadership_match,
    compute_startup_match,
)
from src.ranking.atlas_scorer import (
    compute_atlas_score,
    compute_disqualification_score,
    apply_disqualification,
)


def run_ranking_pipeline(
    features_path: str = "data_processed/candidate_features.parquet",
    candidates_path: str = "data_processed/normalized_candidates.parquet",
    jd_path: str = "data_processed/jd_requirements.json",
    output_dir: str = "data_processed",
):
    """Run the full candidate ranking pipeline."""
    start = time.time()

    os.makedirs(output_dir, exist_ok=True)
    REPORTS_ANALYSIS_DIR.mkdir(exist_ok=True)
    REPORTS_FINAL_DIR.mkdir(exist_ok=True)

    print("=" * 60)
    print("CANDIDATE-JD MATCHING & RANKING ENGINE")
    print("=" * 60)

    # === Load inputs ===
    print("\n[1/6] Loading inputs...")
    features = pd.read_parquet(features_path)
    print(f"  Features: {features.shape[0]:,} candidates, {features.shape[1]} columns")

    raw = pd.read_parquet(candidates_path)
    print(f"  Raw candidates: {raw.shape[0]:,} candidates")

    with open(jd_path, "r", encoding="utf-8") as f:
        jd = json.load(f)

    jd_weights = jd["requirement_weights"]
    jd_fit = jd["candidate_fit_dimensions"]
    print(f"  JD weights: {len(jd_weights)} categories")
    print(f"  Top requirements: {sorted(jd_weights.items(), key=lambda x: -x[1])[:5]}")

    # === Step 1: Candidate Skill Mapping ===
    print("\n[2/6] Mapping candidate skills to canonical categories...")
    skills_col = raw["skills"]
    candidate_categories = map_candidate_skills(skills_col)
    candidate_categories.index = features.index  # Align indices

    # Save candidate_skill_profile.json (summary)
    skill_profile = {
        "total_candidates": len(candidate_categories),
        "categories": get_all_categories(),
        "category_stats": {},
    }
    for cat in get_all_categories():
        if cat in candidate_categories.columns:
            col = candidate_categories[cat]
            skill_profile["category_stats"][cat] = {
                "mean": round(float(col.mean()), 4),
                "max": int(col.max()),
                "nonzero_count": int((col > 0).sum()),
                "nonzero_pct": round(float((col > 0).mean() * 100), 2),
            }

    skill_profile_path = os.path.join(output_dir, "candidate_skill_profile.json")
    with open(skill_profile_path, "w", encoding="utf-8") as f:
        json.dump(skill_profile, f, indent=2)
    print(f"  Saved: {skill_profile_path}")

    # === Step 2: Requirement Match Scores ===
    print("\n[3/6] Computing requirement match scores...")
    match_df = compute_requirement_match_scores(candidate_categories, jd_weights)

    # === Step 3: Atlas Score ===
    print("\n[4/6] Computing Atlas Scores...")

    # Experience match
    exp_match = compute_experience_match(
        features["years_experience"],
        features["seniority_score"],
        jd_fit,
    )

    # Leadership match
    lead_match = compute_leadership_match(features["leadership_score"], jd_fit)

    # Startup match
    startup_match = compute_startup_match(features["startup_experience_score"], jd_fit)

    # Build requirement_match_score (combine skill match + experience + leadership + startup)
    # Weighted: skill match 50%, experience 20%, leadership 15%, startup 15%
    match_df["requirement_match_score"] = (
        match_df["requirement_match_score"] * 0.50
        + exp_match * 0.20
        + lead_match * 0.15
        + startup_match * 0.15
    )

    # Scale requirement match to 0-100
    req_match_100 = (match_df["requirement_match_score"] * 100).clip(0, 100)

    # Compute raw Atlas Score
    atlas_raw = compute_atlas_score(
        requirement_match_score=req_match_100,
        technical_score=features["technical_score"],
        experience_score=features["experience_score"],
        behavior_score=features["behavior_score"],
        availability_score=features["availability_score"],
        risk_score=features["risk_score"],
    )

    # === Step 4: Disqualification Engine ===
    print("\n[5/6] Applying disqualification engine...")
    disq_score = compute_disqualification_score(features, jd)
    atlas_final = apply_disqualification(atlas_raw, disq_score)

    # === Step 5: Build Rankings ===
    print("\n[6/6] Building rankings...")

    rankings = pd.DataFrame({
        "candidate_id": features["candidate_id"],
        "atlas_score": atlas_final,
        "requirement_match_score": req_match_100.round(4),
        "technical_score": features["technical_score"],
        "experience_score": features["experience_score"],
        "behavior_score": features["behavior_score"],
        "availability_score": features["availability_score"],
        "risk_score": features["risk_score"],
        "disqualification_score": (disq_score * 100).round(4),
    })

    # Add rank
    rankings["rank"] = rankings["atlas_score"].rank(ascending=False, method="min").astype(int)
    rankings = rankings.sort_values("atlas_score", ascending=False).reset_index(drop=True)

    # Save rankings parquet
    rankings_path = os.path.join(output_dir, "candidate_rankings.parquet")
    rankings.to_parquet(rankings_path, index=False)
    print(f"  Saved: {rankings_path}")

    # === Reports ===
    print("\n  Generating reports...")

    # Top 100 candidates
    top100 = rankings.head(100)
    top100_path = str(REPORTS_FINAL_DIR / "top_100_candidates.csv")
    top100.to_csv(top100_path, index=False)
    print(f"  Saved: {top100_path}")

    # Top skill matches (candidates with highest retrieval/ranking/embeddings match)
    top_skills = _build_top_skill_matches(match_df, features, rankings, jd_weights)
    top_skills_path = str(REPORTS_ANALYSIS_DIR / "top_skill_matches.csv")
    top_skills.to_csv(top_skills_path, index=False)
    print(f"  Saved: {top_skills_path}")

    # Ranking summary markdown
    summary_path = str(REPORTS_ANALYSIS_DIR / "ranking_summary.md")
    _write_ranking_summary(summary_path, rankings, jd, skill_profile, time.time() - start)
    print(f"  Saved: {summary_path}")

    elapsed = time.time() - start
    print(f"\n{'=' * 60}")
    print(f"RANKING COMPLETE in {elapsed:.1f}s")
    print(f"{'=' * 60}")

    # Print top 20
    print(f"\nTop 20 Candidates:")
    print(top100[["rank", "candidate_id", "atlas_score", "requirement_match_score",
                   "technical_score", "experience_score"]].head(20).to_string(index=False))

    print(f"\nScore distributions:")
    for col in ["atlas_score", "requirement_match_score", "disqualification_score"]:
        s = rankings[col]
        print(f"  {col:30s}: mean={s.mean():.1f}, std={s.std():.1f}, min={s.min():.1f}, max={s.max():.1f}")

    return rankings


def _build_top_skill_matches(
    match_df: pd.DataFrame,
    features: pd.DataFrame,
    rankings: pd.DataFrame,
    jd_weights: dict,
) -> pd.DataFrame:
    """Build a report of top candidates per skill category."""
    # Get the top weighted categories
    top_cats = sorted(jd_weights.items(), key=lambda x: -x[1])[:6]

    rows = []
    for category, weight in top_cats:
        match_col = f"{category}_match"
        if match_col not in match_df.columns:
            continue

        # Top 20 candidates for this category
        cat_scores = match_df[match_col].sort_values(ascending=False).head(20)
        for idx, score in cat_scores.items():
            if score > 0:
                rows.append({
                    "category": category,
                    "jd_weight": weight,
                    "candidate_id": features.loc[idx, "candidate_id"] if idx in features.index else None,
                    "match_score": round(float(score), 4),
                    "atlas_score": round(float(rankings.loc[idx, "atlas_score"]), 4) if idx in rankings.index else 0,
                })

    return pd.DataFrame(rows)


def _write_ranking_summary(
    filepath: str,
    rankings: pd.DataFrame,
    jd: dict,
    skill_profile: dict,
    elapsed: float,
):
    """Write ranking summary markdown report."""
    lines = []
    lines.append("# Candidate Ranking Summary")
    lines.append(f"\n**Generated:** {time.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**Processing time:** {elapsed:.1f}s")
    lines.append(f"**Total candidates ranked:** {len(rankings):,}")
    lines.append(f"**Job:** {jd.get('job_title', 'Unknown')} at {jd.get('company', 'Unknown')}")

    # Atlas Score distribution
    lines.append("\n## Atlas Score Distribution\n")
    lines.append("| Percentile | Atlas Score |")
    lines.append("|------------|-------------|")
    for pct in [10, 25, 50, 75, 90, 95, 99]:
        val = rankings["atlas_score"].quantile(pct / 100)
        lines.append(f"| P{pct} | {val:.2f} |")

    # Score component distributions
    lines.append("\n## Score Component Distributions\n")
    lines.append("| Component | Mean | Std | Min | Max |")
    lines.append("|-----------|------|-----|-----|-----|")
    for col in ["atlas_score", "requirement_match_score", "technical_score",
                "experience_score", "behavior_score", "availability_score",
                "risk_score", "disqualification_score"]:
        if col in rankings.columns:
            s = rankings[col]
            lines.append(f"| {col} | {s.mean():.1f} | {s.std():.1f} | {s.min():.1f} | {s.max():.1f} |")

    # Top 20 candidates
    lines.append("\n## Top 20 Candidates\n")
    lines.append("| Rank | Candidate ID | Atlas Score | Req Match | Technical | Experience |")
    lines.append("|------|-------------|-------------|-----------|-----------|------------|")
    for _, row in rankings.head(20).iterrows():
        lines.append(
            f"| {int(row['rank'])} | {row['candidate_id']} | "
            f"{row['atlas_score']:.2f} | {row['requirement_match_score']:.1f} | "
            f"{row['technical_score']:.1f} | {row['experience_score']:.1f} |"
        )

    # Skill category coverage
    lines.append("\n## Skill Category Coverage\n")
    lines.append("| Category | JD Weight | Candidates with Skill | Coverage % |")
    lines.append("|----------|-----------|----------------------|------------|")
    cat_stats = skill_profile.get("category_stats", {})
    jd_weights = jd.get("requirement_weights", {})
    for cat, weight in sorted(jd_weights.items(), key=lambda x: -x[1]):
        stats = cat_stats.get(cat, {})
        nonzero = stats.get("nonzero_count", 0)
        pct = stats.get("nonzero_pct", 0)
        lines.append(f"| {cat} | {weight:.2f} | {nonzero:,} | {pct:.1f}% |")

    # Disqualification summary
    lines.append("\n## Disqualification Summary\n")
    disq = rankings["disqualification_score"]
    lines.append(f"- **Candidates with zero penalty:** {(disq == 0).sum():,} ({(disq == 0).mean() * 100:.1f}%)")
    lines.append(f"- **Candidates with mild penalty (1-30):** {((disq > 0) & (disq <= 30)).sum():,}")
    lines.append(f"- **Candidates with moderate penalty (30-60):** {((disq > 30) & (disq <= 60)).sum():,}")
    lines.append(f"- **Candidates with severe penalty (60+):** {(disq > 60).sum():,}")

    # Top requirement match details
    lines.append("\n## Requirement Match Weights\n")
    lines.append("| Category | Weight | Description |")
    lines.append("|----------|--------|-------------|")
    fit_dims = jd.get("candidate_fit_dimensions", {})
    for cat, weight in sorted(jd_weights.items(), key=lambda x: -x[1]):
        lines.append(f"| {cat} | {weight:.2f} | Required competency |")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    run_ranking_pipeline()
