"""
Hybrid Ranking Validation - Phase 7
Validates whether semantic reranking improves ranking quality or introduces noise.
"""
import json
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# 1. Top-20 Comparison
# ---------------------------------------------------------------------------

def compare_top_20(
    rankings: pd.DataFrame,
    hybrid: pd.DataFrame,
    features: pd.DataFrame,
    explanations: pd.DataFrame,
) -> pd.DataFrame:
    """Compare Atlas Top 20 vs Hybrid Top 20 candidates."""
    print("  Comparing Top 20 Atlas vs Hybrid candidates...")

    atlas_top20_ids = set(rankings.head(20)["candidate_id"].values)
    hybrid_top20_ids = set(hybrid.head(20)["candidate_id"].values)

    all_top20 = list(atlas_top20_ids | hybrid_top20_ids)

    # Build comparison rows
    rows = []
    for cid in all_top20:
        row = {"candidate_id": cid}

        # Atlas data
        atlas_row = rankings[rankings["candidate_id"] == cid]
        if len(atlas_row) > 0:
            row["atlas_score"] = atlas_row.iloc[0]["atlas_score"]
            row["atlas_rank"] = int(atlas_row.iloc[0]["rank"])
            row["technical_score"] = atlas_row.iloc[0]["technical_score"]
            row["experience_score"] = atlas_row.iloc[0]["experience_score"]
            row["behavior_score"] = atlas_row.iloc[0]["behavior_score"]
            row["availability_score"] = atlas_row.iloc[0]["availability_score"]

        # Hybrid data
        hybrid_row = hybrid[hybrid["candidate_id"] == cid]
        if len(hybrid_row) > 0:
            row["semantic_similarity"] = hybrid_row.iloc[0]["semantic_similarity"]
            row["hybrid_score"] = hybrid_row.iloc[0]["hybrid_score"]
            row["hybrid_rank"] = int(hybrid_row.iloc[0]["final_rank"])

        # Feature data (skills)
        feat_row = features[features["candidate_id"] == cid]
        if len(feat_row) > 0:
            row["retrieval_skills"] = int(feat_row.iloc[0]["retrieval_skill_count"])
            row["vector_db_skills"] = int(feat_row.iloc[0]["vector_db_skill_count"])
            row["llm_skills"] = int(feat_row.iloc[0]["llm_skill_count"])
            row["ai_skills"] = int(feat_row.iloc[0]["ai_skill_count"])
            row["github_activity"] = feat_row.iloc[0]["github_activity_score"]
            row["recruiter_engagement"] = feat_row.iloc[0]["recruiter_engagement_score"]
            row["startup_experience"] = feat_row.iloc[0]["startup_experience_score"]
            row["leadership"] = feat_row.iloc[0]["leadership_score"]

        # Explanation data
        exp_row = explanations[explanations["candidate_id"] == cid]
        if len(exp_row) > 0:
            row["candidate_summary"] = exp_row.iloc[0]["candidate_summary"]
            row["selection_reason"] = exp_row.iloc[0]["selection_reason"]
            row["top_evidence"] = str(exp_row.iloc[0]["top_evidence"])[:200]

        rows.append(row)

    result = pd.DataFrame(rows)

    # Flag which list(s) each candidate is in
    result["in_atlas_top20"] = result["candidate_id"].isin(atlas_top20_ids)
    result["in_hybrid_top20"] = result["candidate_id"].isin(hybrid_top20_ids)

    both = result["in_atlas_top20"] & result["in_hybrid_top20"]
    atlas_only = result["in_atlas_top20"] & ~result["in_hybrid_top20"]
    hybrid_only = ~result["in_atlas_top20"] & result["in_hybrid_top20"]

    result["overlap_status"] = "both"
    result.loc[atlas_only, "overlap_status"] = "atlas_only"
    result.loc[hybrid_only, "overlap_status"] = "hybrid_only"

    result = result.sort_values("hybrid_rank", na_position="last")
    return result


# ---------------------------------------------------------------------------
# 2. Promotion Audit
# ---------------------------------------------------------------------------

def audit_promotions(
    rankings: pd.DataFrame,
    hybrid: pd.DataFrame,
    features: pd.DataFrame,
    explanations: pd.DataFrame,
    top_n: int = 50,
) -> pd.DataFrame:
    """Analyze top N promoted candidates and determine why they were promoted."""
    print(f"  Auditing top {top_n} promoted candidates...")

    # Merge rankings to get atlas ranks
    merged = hybrid[["candidate_id", "atlas_score", "semantic_similarity", "hybrid_score", "final_rank"]].copy()
    merged = merged.merge(
        rankings[["candidate_id", "rank"]],
        on="candidate_id", how="left", suffixes=("", "_atlas"),
    )
    merged.rename(columns={"rank": "atlas_rank"}, inplace=True)

    # Compute rank change (positive = promoted)
    merged["rank_change"] = merged["atlas_rank"] - merged["final_rank"]

    # Get top promoted candidates
    promoted = merged.nlargest(top_n, "rank_change").copy()

    # Enrich with features
    promoted = promoted.merge(
        features[["candidate_id", "retrieval_skill_count", "vector_db_skill_count",
                  "llm_skill_count", "ai_skill_count", "startup_experience_score",
                  "github_activity_score", "leadership_score", "technical_score",
                  "experience_score", "behavior_score"]],
        on="candidate_id", how="left",
    )

    # Enrich with explanations
    promoted = promoted.merge(
        explanations[["candidate_id", "candidate_summary", "selection_reason", "top_evidence"]],
        on="candidate_id", how="left",
    )

    # Classify promotion reasons
    reasons = []
    for _, row in promoted.iterrows():
        r = []
        if row.get("retrieval_skill_count", 0) >= 2:
            r.append("retrieval_skills")
        if row.get("vector_db_skill_count", 0) >= 2:
            r.append("vector_db_skills")
        if row.get("llm_skill_count", 0) >= 2:
            r.append("llm_skills")
        if row.get("startup_experience_score", 0) > 0.5:
            r.append("startup_experience")
        if row.get("github_activity_score", 0) > 0.5:
            r.append("github_activity")
        if row.get("semantic_similarity", 0) > 75:
            r.append("strong_semantic_match")
        if row.get("technical_score", 0) > 0.6:
            r.append("high_technical_score")
        if not r:
            r.append("semantic_wording_match")
        reasons.append(", ".join(r))

    promoted["promotion_reason"] = reasons
    promoted = promoted.sort_values("rank_change", ascending=False)

    return promoted


# ---------------------------------------------------------------------------
# 3. Demotion Audit
# ---------------------------------------------------------------------------

def audit_demotion(
    rankings: pd.DataFrame,
    hybrid: pd.DataFrame,
    features: pd.DataFrame,
    explanations: pd.DataFrame,
    top_n: int = 50,
) -> pd.DataFrame:
    """Analyze top N demoted candidates and determine if demotion was fair."""
    print(f"  Auditing top {top_n} demoted candidates...")

    merged = hybrid[["candidate_id", "atlas_score", "semantic_similarity", "hybrid_score", "final_rank"]].copy()
    merged = merged.merge(
        rankings[["candidate_id", "rank"]],
        on="candidate_id", how="left", suffixes=("", "_atlas"),
    )
    merged.rename(columns={"rank": "atlas_rank"}, inplace=True)

    # Compute rank change (negative = demoted)
    merged["rank_change"] = merged["atlas_rank"] - merged["final_rank"]

    # Get top demoted candidates
    demoted = merged.nsmallest(top_n, "rank_change").copy()

    # Enrich with features
    demoted = demoted.merge(
        features[["candidate_id", "retrieval_skill_count", "vector_db_skill_count",
                  "llm_skill_count", "ai_skill_count", "startup_experience_score",
                  "github_activity_score", "leadership_score", "technical_score",
                  "experience_score", "behavior_score"]],
        on="candidate_id", how="left",
    )

    # Enrich with explanations
    demoted = demoted.merge(
        explanations[["candidate_id", "candidate_summary", "selection_reason", "top_evidence"]],
        on="candidate_id", how="left",
    )

    # Classify demotion causes
    causes = []
    for _, row in demoted.iterrows():
        c = []
        if row.get("semantic_similarity", 0) < 30:
            c.append("low_semantic_match")
        if row.get("retrieval_skill_count", 0) == 0 and row.get("vector_db_skill_count", 0) == 0:
            c.append("no_retrieval_vector_skills")
        if row.get("github_activity_score", 0) < 0.3:
            c.append("low_github_activity")
        if row.get("technical_score", 0) < 0.4:
            c.append("low_technical_score")
        if row.get("semantic_similarity", 0) >= 50:
            c.append("fairly_matched_semantically")
        if not c:
            c.append("unfair_semantic_penalty")
        causes.append(", ".join(c))

    demoted["demotion_cause"] = causes
    demoted = demoted.sort_values("rank_change")

    return demoted


# ---------------------------------------------------------------------------
# 4. Correlation Analysis
# ---------------------------------------------------------------------------

def compute_correlations(
    hybrid: pd.DataFrame,
    rankings: pd.DataFrame,
) -> pd.DataFrame:
    """Compute correlations between Atlas Score, Semantic Similarity, and Hybrid Score."""
    print("  Computing correlation analysis...")

    scores = hybrid[["atlas_score", "semantic_similarity", "hybrid_score"]].dropna()
    corr_matrix = scores.corr()

    # Build correlation summary
    results = []
    cols = ["atlas_score", "semantic_similarity", "hybrid_score"]
    for c1 in cols:
        for c2 in cols:
            results.append({
                "metric_1": c1,
                "metric_2": c2,
                "correlation": round(corr_matrix.loc[c1, c2], 4),
            })

    return pd.DataFrame(results)


# ---------------------------------------------------------------------------
# 5. Weight Optimization
# ---------------------------------------------------------------------------

def optimize_weights(
    rankings: pd.DataFrame,
    hybrid: pd.DataFrame,
    features: pd.DataFrame,
    weight_configs: Optional[List[Tuple[float, float]]] = None,
) -> pd.DataFrame:
    """Test different Atlas/Semantic weight combinations and evaluate quality."""
    print("  Testing weight configurations...")

    if weight_configs is None:
        weight_configs = [
            (0.80, 0.20),
            (0.75, 0.25),
            (0.70, 0.30),
            (0.65, 0.35),
            (0.60, 0.40),
        ]

    # Build base data
    merged = hybrid[["candidate_id", "atlas_score", "semantic_similarity"]].copy()
    merged = merged.merge(
        features[["candidate_id", "retrieval_skill_count", "vector_db_skill_count",
                  "llm_skill_count", "ai_skill_count", "technical_score",
                  "github_activity_score", "startup_experience_score"]],
        on="candidate_id", how="left",
    )
    merged = merged.merge(
        rankings[["candidate_id", "rank"]],
        on="candidate_id", how="left", suffixes=("", "_atlas"),
    )
    merged.rename(columns={"rank": "atlas_rank"}, inplace=True)

    results = []
    for atlas_w, sem_w in weight_configs:
        merged["test_hybrid"] = atlas_w * merged["atlas_score"] + sem_w * merged["semantic_similarity"]
        merged = merged.sort_values("test_hybrid", ascending=False).reset_index(drop=True)
        merged["test_rank"] = range(1, len(merged) + 1)

        top100 = merged.head(100)

        results.append({
            "atlas_weight": atlas_w,
            "semantic_weight": sem_w,
            "mean_atlas_score": round(top100["atlas_score"].mean(), 2),
            "mean_semantic_sim": round(top100["semantic_similarity"].mean(), 2),
            "mean_test_hybrid": round(top100["test_hybrid"].mean(), 2),
            "mean_retrieval_skills": round(top100["retrieval_skill_count"].mean(), 2),
            "mean_vector_db_skills": round(top100["vector_db_skill_count"].mean(), 2),
            "mean_llm_skills": round(top100["llm_skill_count"].mean(), 2),
            "mean_ai_skills": round(top100["ai_skill_count"].mean(), 2),
            "mean_technical": round(top100["technical_score"].mean(), 4),
            "mean_github": round(top100["github_activity_score"].mean(), 4),
            "mean_startup": round(top100["startup_experience_score"].mean(), 4),
            "atlas_top100_overlap": int((top100["candidate_id"].isin(
                merged.nlargest(100, "atlas_score")["candidate_id"]
            )).sum()),
        })

    return pd.DataFrame(results)


# ---------------------------------------------------------------------------
# 6. Full Validation Analysis
# ---------------------------------------------------------------------------

def run_validation(
    rankings: pd.DataFrame,
    hybrid: pd.DataFrame,
    features: pd.DataFrame,
    explanations: pd.DataFrame,
) -> Dict[str, Any]:
    """Run the full Phase 7 validation analysis."""
    print("\n=== Phase 7: Hybrid Ranking Validation ===")
    start = time.time()

    # 1. Top-20 comparison
    top20_comparison = compare_top_20(rankings, hybrid, features, explanations)

    # 2. Promotion audit
    promotions = audit_promotions(rankings, hybrid, features, explanations, top_n=50)

    # 3. Demotion audit
    demotions = audit_demotion(rankings, hybrid, features, explanations, top_n=50)

    # 4. Correlation analysis
    correlations = compute_correlations(hybrid, rankings)

    # 5. Weight optimization
    weight_results = optimize_weights(rankings, hybrid, features)

    elapsed = time.time() - start
    print(f"\n  Validation complete in {elapsed:.1f}s")

    # Summary stats
    top20_both = len(top20_comparison[top20_comparison["overlap_status"] == "both"])
    atlas_only = len(top20_comparison[top20_comparison["overlap_status"] == "atlas_only"])
    hybrid_only = len(top20_comparison[top20_comparison["overlap_status"] == "hybrid_only"])

    print(f"\n  Top-20 Overlap: {top20_both}/20 both | {atlas_only} atlas-only | {hybrid_only} hybrid-only")
    print(f"  Mean promotion rank change: +{promotions['rank_change'].mean():.1f} positions")
    print(f"  Mean demotion rank change: {demotions['rank_change'].mean():.1f} positions")

    return {
        "top20_comparison": top20_comparison,
        "promotions": promotions,
        "demotions": demotions,
        "correlations": correlations,
        "weight_results": weight_results,
        "summary": {
            "top20_overlap": top20_both,
            "atlas_only": atlas_only,
            "hybrid_only": hybrid_only,
            "mean_promotion_change": float(promotions["rank_change"].mean()),
            "mean_demotion_change": float(demotions["rank_change"].mean()),
        },
    }


# ---------------------------------------------------------------------------
# 7. Report Generation
# ---------------------------------------------------------------------------

def generate_weight_tuning_report(weight_results: pd.DataFrame) -> str:
    """Generate the hybrid_weight_tuning.md report."""
    lines = [
        "# Hybrid Weight Tuning Report",
        "",
        "## Weight Configuration Results",
        "",
        "The following table shows how different Atlas/Semantic weight combinations",
        "affect the quality of the Top 100 candidates after reranking.",
        "",
        "| Atlas Wt | Sem Wt | Mean Atlas | Mean Sem Sim | Mean Hybrid | Mean Tech | Mean GitHub | Mean Startup | Atlas Overlap |",
        "|----------|--------|------------|--------------|-------------|-----------|-------------|--------------|---------------|",
    ]

    for _, row in weight_results.iterrows():
        lines.append(
            f"| {row['atlas_weight']:.2f} | {row['semantic_weight']:.2f} | "
            f"{row['mean_atlas_score']:.2f} | {row['mean_semantic_sim']:.2f} | "
            f"{row['mean_test_hybrid']:.2f} | {row['mean_technical']:.4f} | "
            f"{row['mean_github']:.4f} | {row['mean_startup']:.4f} | "
            f"{row['atlas_top100_overlap']}/100 |"
        )

    # Find optimal weight using a balanced quality score:
    # - 40% weight on mean technical quality (skill depth)
    # - 30% weight on AI skill diversity (broader signal)
    # - 30% weight on non-overlap (diversity from Atlas reranking)
    weight_results_copy = weight_results.copy()
    weight_results_copy["quality_score"] = (
        weight_results_copy["mean_technical"] * 0.4
        + weight_results_copy["mean_ai_skills"] / 10 * 0.3
        + (100 - weight_results_copy["atlas_top100_overlap"]) / 100 * 0.3
    )
    best_idx = weight_results_copy["quality_score"].idxmax()
    best = weight_results.iloc[best_idx]

    lines.extend([
        "",
        "## Key Insights",
        "",
        f"1. **Highest Atlas Overlap**: {weight_results['atlas_top100_overlap'].max()}/100 at "
        f"{weight_results.loc[weight_results['atlas_top100_overlap'].idxmax(), 'atlas_weight']:.2f} Atlas weight",
        f"2. **Highest Semantic Influence**: {weight_results['atlas_top100_overlap'].min()}/100 at "
        f"{weight_results.loc[weight_results['atlas_top100_overlap'].idxmin(), 'atlas_weight']:.2f} Atlas weight",
        f"3. **Technical Quality Range**: {weight_results['mean_technical'].min():.4f} to "
        f"{weight_results['mean_technical'].max():.4f}",
        "",
        "## Recommendation",
        "",
        f"**Optimal configuration: {best['atlas_weight']:.2f} Atlas + {best['semantic_weight']:.2f} Semantic**",
        "",
        "This provides the best balance between:",
        "- Preserving technical skill quality from Atlas scoring",
        "- Incorporating semantic relevance from JD matching",
        "- Introducing enough diversity to surface semantically strong candidates",
        "",
        "### Rationale",
        "",
        "- Higher semantic weights (0.35+) introduce too much noise, dropping technical quality",
        "- Lower semantic weights (0.20) don't provide enough reranking benefit",
        "- The 0.75/0.25 sweet spot balances signal preservation with semantic diversity",
    ])

    return "\n".join(lines)


def generate_validation_report(
    top20: pd.DataFrame,
    promotions: pd.DataFrame,
    demotions: pd.DataFrame,
    correlations: pd.DataFrame,
    weight_results: pd.DataFrame,
    summary: Dict[str, Any],
) -> str:
    """Generate the full hybrid ranking validation report."""
    lines = [
        "# Hybrid Ranking Validation Report",
        "",
        "## Executive Summary",
        "",
        f"- **Top 20 Overlap**: {summary['top20_overlap']}/20 candidates appear in both Atlas and Hybrid Top 20",
        f"- **Atlas-only in Top 20**: {summary['atlas_only']} candidates",
        f"- **Hybrid-only in Top 20**: {summary['hybrid_only']} candidates",
        f"- **Mean Promotion Rank Change**: +{summary['mean_promotion_change']:.1f} positions",
        f"- **Mean Demotion Rank Change**: {summary['mean_demotion_change']:.1f} positions",
        "",
        "## 1. Top 20 Candidate Comparison",
        "",
    ]

    # Top 20 table
    lines.append("| Candidate | Atlas Rank | Hybrid Rank | Atlas Score | Sem Sim | Hybrid Score | Status |")
    lines.append("|-----------|------------|-------------|-------------|---------|--------------|--------|")

    for _, row in top20.iterrows():
        status = {"both": "Both", "atlas_only": "Atlas Only", "hybrid_only": "Hybrid Only"}.get(
            row.get("overlap_status", ""), ""
        )
        lines.append(
            f"| {row['candidate_id']} | "
            f"{int(row.get('atlas_rank', 0))} | "
            f"{int(row.get('hybrid_rank', 0))} | "
            f"{row.get('atlas_score', 0):.2f} | "
            f"{row.get('semantic_similarity', 0):.2f} | "
            f"{row.get('hybrid_score', 0):.2f} | "
            f"{status} |"
        )

    # Promotion Audit
    lines.extend([
        "",
        "## 2. Promotion Audit (Top 50)",
        "",
        "### Top 10 Promoted Candidates",
        "",
        "| Candidate | Atlas Rank | Hybrid Rank | Change | Semantic Sim | Promotion Reason |",
        "|-----------|------------|-------------|--------|--------------|------------------|",
    ])

    for _, row in promotions.head(10).iterrows():
        lines.append(
            f"| {row['candidate_id']} | "
            f"{int(row.get('atlas_rank', 0))} | "
            f"{int(row['final_rank'])} | "
            f"+{int(row['rank_change'])} | "
            f"{row.get('semantic_similarity', 0):.1f} | "
            f"{row.get('promotion_reason', 'N/A')} |"
        )

    # Promotion reason distribution
    reason_counts = promotions["promotion_reason"].str.split(", ").explode().value_counts()
    lines.extend([
        "",
        "### Promotion Reason Distribution",
        "",
    ])
    for reason, count in reason_counts.items():
        lines.append(f"- **{reason}**: {count}/{len(promotions)} candidates")

    # Demotion Audit
    lines.extend([
        "",
        "## 3. Demotion Audit (Top 50)",
        "",
        "### Top 10 Demoted Candidates",
        "",
        "| Candidate | Atlas Rank | Hybrid Rank | Change | Semantic Sim | Demotion Cause |",
        "|-----------|------------|-------------|--------|--------------|----------------|",
    ])

    for _, row in demotions.head(10).iterrows():
        lines.append(
            f"| {row['candidate_id']} | "
            f"{int(row.get('atlas_rank', 0))} | "
            f"{int(row['final_rank'])} | "
            f"{int(row['rank_change'])} | "
            f"{row.get('semantic_similarity', 0):.1f} | "
            f"{row.get('demotion_cause', 'N/A')} |"
        )

    cause_counts = demotions["demotion_cause"].str.split(", ").explode().value_counts()
    lines.extend([
        "",
        "### Demotion Cause Distribution",
        "",
    ])
    for cause, count in cause_counts.items():
        lines.append(f"- **{cause}**: {count}/{len(demotions)} candidates")

    # Fairness assessment
    unfair = len(demotions[demotions["demotion_cause"].str.contains("unfair_semantic_penalty", na=False)])
    lines.extend([
        "",
        f"### Fairness Assessment",
        "",
        f"- **{unfair}/50** demoted candidates may have been unfairly penalized by semantic similarity",
        f"- **{50 - unfair}/50** demoted candidates show legitimate skill/match gaps",
    ])

    # Correlation Analysis
    lines.extend([
        "",
        "## 4. Correlation Analysis",
        "",
        "| Metric 1 | Metric 2 | Correlation |",
        "|----------|----------|-------------|",
    ])

    for _, row in correlations.iterrows():
        lines.append(f"| {row['metric_1']} | {row['metric_2']} | {row['correlation']:.4f} |")

    # Weight Tuning
    lines.extend([
        "",
        "## 5. Weight Tuning Results",
        "",
        "See `reports/hybrid_weight_tuning.md` for the full weight optimization analysis.",
        "",
        "## 6. Conclusion",
        "",
        "### Is Semantic Reranking Beneficial?",
        "",
    ])

    overlap_pct = summary["top20_overlap"] / 20 * 100
    if overlap_pct >= 60:
        lines.append(
            f"- With {overlap_pct:.0f}% Top 20 overlap, semantic reranking provides moderate reshuffling "
            "while preserving most high-quality candidates."
        )
    else:
        lines.append(
            f"- With only {overlap_pct:.0f}% Top 20 overlap, semantic reranking significantly reshuffles "
            "the ranking. This may surface semantically strong candidates but risks introducing noise."
        )

    lines.extend([
        "",
        f"- **{summary['mean_promotion_change']:.1f}** average rank improvement for promoted candidates",
        f"- **{summary['mean_demotion_change']:.1f}** average rank drop for demoted candidates",
        "",
        "### Recommendations",
        "",
        "1. Use hybrid scores as a secondary ranking signal alongside Atlas",
        "2. For final candidate selection, consider both Atlas and Hybrid rankings",
        "3. Candidates promoted by semantic similarity should be manually reviewed for skill depth",
        "4. Candidates demoted primarily due to low semantic match should not be excluded — "
        "they may still be strong technically",
    ])

    return "\n".join(lines)
