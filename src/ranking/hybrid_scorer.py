"""Hybrid Scorer - Combine Atlas Score with semantic similarity for reranking."""

import pandas as pd
import numpy as np
from typing import Any


def compute_hybrid_scores(
    atlas_scores: np.ndarray,
    semantic_scores: np.ndarray,
    atlas_weight: float = 0.70,
    semantic_weight: float = 0.30,
) -> np.ndarray:
    """Compute hybrid score as weighted combination.

    Hybrid Score = atlas_weight * atlas_score + semantic_weight * semantic_similarity
    """
    return np.round(atlas_weight * atlas_scores + semantic_weight * semantic_scores, 4)


def rerank_candidates(
    original_rankings: pd.DataFrame,
    hybrid_results: pd.DataFrame,
    top_n: int = 1000,
) -> pd.DataFrame:
    """Apply hybrid reranking to the top N Atlas candidates.

    Merges original rankings with hybrid scores and produces
    a unified ranking DataFrame.
    """
    print("  Merging and reranking...")

    # Merge
    merged = original_rankings.head(top_n).merge(
        hybrid_results[["candidate_id", "semantic_similarity", "hybrid_score", "hybrid_rank"]],
        on="candidate_id",
        how="left",
    )

    # Sort by hybrid score
    merged = merged.sort_values("hybrid_score", ascending=False).reset_index(drop=True)
    merged["final_rank"] = range(1, len(merged) + 1)

    print(f"  Reranked {len(merged)} candidates")
    return merged


def analyze_ranking_changes(
    original_rankings: pd.DataFrame,
    hybrid_rankings: pd.DataFrame,
    top_n: int = 100,
) -> dict:
    """Compare original Top N vs Hybrid Top N.

    Returns dict with promoted, demoted, and unchanged candidates.
    """
    print("  Analyzing ranking changes...")

    orig_top = set(original_rankings.head(top_n)["candidate_id"])
    hybrid_top = set(hybrid_rankings.head(top_n)["candidate_id"])

    promoted = hybrid_top - orig_top
    demoted = orig_top - hybrid_top
    unchanged = orig_top & hybrid_top

    # Get details for promoted/demoted
    promoted_details = []
    for cid in promoted:
        hybrid_row = hybrid_rankings[hybrid_rankings["candidate_id"] == cid]
        orig_row = original_rankings[original_rankings["candidate_id"] == cid]
        if len(hybrid_row) > 0 and len(orig_row) > 0:
            h = hybrid_row.iloc[0]
            o = orig_row.iloc[0]
            promoted_details.append({
                "candidate_id": cid,
                "original_rank": int(o.get("rank", -1)),
                "hybrid_rank": int(h.get("final_rank", -1)),
                "atlas_score": float(h.get("atlas_score", 0)),
                "semantic_similarity": float(h.get("semantic_similarity", 0)),
                "hybrid_score": float(h.get("hybrid_score", 0)),
                "change": f"#{int(o.get('rank', -1))} → #{int(h.get('final_rank', -1))}",
            })

    demoted_details = []
    for cid in demoted:
        hybrid_row = hybrid_rankings[hybrid_rankings["candidate_id"] == cid]
        orig_row = original_rankings[original_rankings["candidate_id"] == cid]
        if len(hybrid_row) > 0 and len(orig_row) > 0:
            h = hybrid_row.iloc[0]
            o = orig_row.iloc[0]
            demoted_details.append({
                "candidate_id": cid,
                "original_rank": int(o.get("rank", -1)),
                "hybrid_rank": int(h.get("final_rank", -1)),
                "atlas_score": float(h.get("atlas_score", 0)),
                "semantic_similarity": float(h.get("semantic_similarity", 0)),
                "hybrid_score": float(h.get("hybrid_score", 0)),
                "change": f"#{int(o.get('rank', -1))} → #{int(h.get('final_rank', -1))}",
            })

    # Sort by rank change magnitude
    promoted_details.sort(key=lambda x: x["hybrid_rank"])
    demoted_details.sort(key=lambda x: x["original_rank"])

    return {
        "promoted": promoted_details,
        "demoted": demoted_details,
        "unchanged_count": len(unchanged),
        "promoted_count": len(promoted),
        "demoted_count": len(demoted),
        "overlap_pct": round(len(unchanged) / top_n * 100, 1),
    }


def generate_hybrid_analysis_md(
    analysis: dict,
    hybrid_rankings: pd.DataFrame,
    jd_requirements: dict,
) -> str:
    """Generate markdown analysis of hybrid ranking results."""
    lines = []
    lines.append("# Hybrid Ranking Analysis Report\n")
    lines.append(f"**Job:** {jd_requirements.get('job_title', 'Unknown')} at {jd_requirements.get('company', 'Unknown')}")
    lines.append(f"**Method:** 70% Atlas Score + 30% Semantic Similarity (bge-base-en-v1.5)")
    lines.append(f"**Candidates analyzed:** {len(hybrid_rankings):,}\n")

    # Summary stats
    lines.append("## Summary\n")
    lines.append(f"- **Overlap between original and hybrid Top 100:** {analysis['unchanged_count']}/100 ({analysis['overlap_pct']}%)")
    lines.append(f"- **Promoted into Top 100:** {analysis['promoted_count']}")
    lines.append(f"- **Demoted from Top 100:** {analysis['demoted_count']}\n")

    # Score distributions
    lines.append("## Score Distributions (Hybrid Top 100)\n")
    top100 = hybrid_rankings.head(100)
    for col in ["atlas_score", "semantic_similarity", "hybrid_score"]:
        if col in top100.columns:
            s = top100[col]
            lines.append(f"- **{col}**: mean={s.mean():.1f}, std={s.std():.1f}, min={s.min():.1f}, max={s.max():.1f}")

    # Promoted candidates
    if analysis["promoted"]:
        lines.append("\n## Candidates Promoted into Top 100\n")
        lines.append("These candidates were ranked below 100 by Atlas Score alone but moved up due to high semantic similarity with the JD.\n")
        lines.append("| Candidate ID | Original Rank | Hybrid Rank | Atlas | Semantic | Hybrid | Reason |")
        lines.append("|-------------|--------------|-------------|-------|----------|--------|--------|")
        for d in analysis["promoted"][:20]:
            reason = "High semantic match" if d["semantic_similarity"] > 60 else "Moderate semantic boost"
            lines.append(
                f"| {d['candidate_id']} | {d['original_rank']} | {d['hybrid_rank']} | "
                f"{d['atlas_score']:.1f} | {d['semantic_similarity']:.1f} | "
                f"{d['hybrid_score']:.1f} | {reason} |"
            )

    # Demoted candidates
    if analysis["demoted"]:
        lines.append("\n## Candidates Demoted from Top 100\n")
        lines.append("These candidates were in the Top 100 by Atlas Score but dropped due to lower semantic similarity.\n")
        lines.append("| Candidate ID | Original Rank | Hybrid Rank | Atlas | Semantic | Hybrid | Reason |")
        lines.append("|-------------|--------------|-------------|-------|----------|--------|--------|")
        for d in analysis["demoted"][:20]:
            reason = "Low semantic match" if d["semantic_similarity"] < 40 else "Moderate semantic penalty"
            lines.append(
                f"| {d['candidate_id']} | {d['original_rank']} | {d['hybrid_rank']} | "
                f"{d['atlas_score']:.1f} | {d['semantic_similarity']:.1f} | "
                f"{d['hybrid_score']:.1f} | {reason} |"
            )

    # Insights
    lines.append("\n## Key Insights\n")
    if analysis["promoted"]:
        avg_sem_promoted = np.mean([d["semantic_similarity"] for d in analysis["promoted"]])
        lines.append(f"- Promoted candidates have avg semantic similarity of **{avg_sem_promoted:.1f}** (vs threshold)")
    if analysis["demoted"]:
        avg_sem_demoted = np.mean([d["semantic_similarity"] for d in analysis["demoted"]])
        lines.append(f"- Demoted candidates have avg semantic similarity of **{avg_sem_demoted:.1f}**")

    lines.append(f"- Semantic reranking promotes candidates whose **experience and skills align more closely** "
                 f"with the JD's specific requirements, even if their keyword-based scores are lower.")
    lines.append(f"- This catches candidates who may not use the exact same terminology as the JD "
                 f"but have equivalent or relevant experience (e.g., 'recommendation systems' vs 'ranking').")

    return "\n".join(lines)
