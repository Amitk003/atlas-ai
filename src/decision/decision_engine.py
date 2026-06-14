"""
Recruiter Decision Intelligence Layer - Phase 8
Transforms rankings into recruiter decisions with hire recommendations,
confidence scores, decision explanations, and risk summaries.
"""
import time
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd
import numpy as np


# ---------------------------------------------------------------------------
# 1. Hire Recommendation
# ---------------------------------------------------------------------------

def classify_hire_recommendation(
    hybrid_score: float,
    confidence: float,
    risk_level: str,
    hybrid_p75: float = 50.0,
    hybrid_p90: float = 60.0,
) -> str:
    """Classify hire recommendation based on composite signals.
    
    Thresholds are relative to the candidate pool using percentile-based
    cutoffs rather than fixed absolute values.
    """
    if hybrid_score >= hybrid_p90 and confidence >= 75 and risk_level != "High Risk":
        return "Strong Hire"
    elif hybrid_score >= hybrid_p75 and confidence >= 60 and risk_level != "High Risk":
        return "Hire"
    elif hybrid_score >= 40 and confidence >= 40:
        return "Consider"
    else:
        return "Reject"


# ---------------------------------------------------------------------------
# 2. Confidence Score
# ---------------------------------------------------------------------------

def compute_confidence(
    atlas_score: float,
    semantic_similarity: float,
    requirement_match: float,
    behavior_score: float,
    disqualification_score: float,
    # Normalization bounds (percentile-based from actual data)
    atlas_min: float = 50.0, atlas_max: float = 65.0,
    semantic_min: float = 0.0, semantic_max: float = 100.0,
    req_min: float = 34.0, req_max: float = 62.0,
    beh_min: float = 18.0, beh_max: float = 78.0,
    disq_min: float = 3.0, disq_max: float = 45.0,
) -> float:
    """
    Compute a 0-100 confidence score based on multiple signals.
    
    Weights:
    - Atlas Score (0.25): Core quality signal
    - Semantic Similarity (0.20): JD relevance
    - Requirement Match (0.25): Hard skill alignment
    - Behavioral Signals (0.15): Engagement/visibility
    - Risk Inverse (0.15): Lower disqualification = higher confidence
    """
    def _norm(val, lo, hi):
        return max(0.0, min(1.0, (val - lo) / (hi - lo))) * 100

    norm_atlas = _norm(atlas_score, atlas_min, atlas_max)
    norm_semantic = _norm(semantic_similarity, semantic_min, semantic_max)
    norm_requirement = _norm(requirement_match, req_min, req_max)
    norm_behavior = _norm(behavior_score, beh_min, beh_max)
    norm_risk_inverse = 100 - _norm(disqualification_score, disq_min, disq_max)

    confidence = (
        0.25 * norm_atlas
        + 0.20 * norm_semantic
        + 0.25 * norm_requirement
        + 0.15 * norm_behavior
        + 0.15 * norm_risk_inverse
    )

    return round(confidence, 1)


# ---------------------------------------------------------------------------
# 3. Risk Level Classification
# ---------------------------------------------------------------------------

def classify_risk(
    disqualification_score: float,
    availability_score: float,
    anomaly_penalty: float,
    duplicate_penalty: float,
    # Normalization bounds (from actual data)
    disq_min: float = 3.0, disq_max: float = 45.0,
    avail_min: float = 35.0, avail_max: float = 100.0,
) -> str:
    """Classify risk level based on disqualification, availability, and anomaly signals.
    
    Uses percentile-based thresholds rather than absolute scores,
    since risk_score is constant across all candidates.
    """
    # Normalize disqualification to 0-1 (higher = more risky)
    disq_norm = max(0, min(1, (disqualification_score - disq_min) / (disq_max - disq_min)))
    # Normalize availability to 0-1 (higher = more available)
    avail_norm = max(0, min(1, (availability_score - avail_min) / (avail_max - avail_min)))
    # Penalty signals (already 0-1 normalized)
    anomaly = min(anomaly_penalty, 1.0)
    duplicate = min(duplicate_penalty, 1.0)

    composite = disq_norm * 0.5 + (1 - avail_norm) * 0.25 + anomaly * 0.15 + duplicate * 0.10

    if composite < 0.30:
        return "Low Risk"
    elif composite < 0.55:
        return "Medium Risk"
    else:
        return "High Risk"


def compute_decision_thresholds(hybrid_scores: pd.Series) -> Dict[str, float]:
    """Compute percentile-based thresholds from the actual hybrid score distribution."""
    return {
        "p75": float(hybrid_scores.quantile(0.75)),
        "p90": float(hybrid_scores.quantile(0.90)),
    }


# ---------------------------------------------------------------------------
# 4. Decision Explanation Generator
# ---------------------------------------------------------------------------

def generate_decision_reasoning(
    row: Dict[str, Any],
    decision: str,
    confidence: float,
    risk_level: str,
) -> str:
    """Generate a structured decision explanation for a candidate."""
    reasons = []
    risks = []

    # --- Reasons (positive signals) ---
    retrieval = row.get("retrieval_skill_count", 0)
    vector_db = row.get("vector_db_skill_count", 0)
    llm = row.get("llm_skill_count", 0)
    ai = row.get("ai_skill_count", 0)

    if retrieval >= 3:
        reasons.append("Strong retrieval expertise")
    elif retrieval >= 1:
        reasons.append("Retrieval system experience")

    if vector_db >= 3:
        reasons.append("Production vector database experience")
    elif vector_db >= 1:
        reasons.append("Vector database exposure")

    if llm >= 2:
        reasons.append("LLM/fine-tuning experience")
    elif llm >= 1:
        reasons.append("Basic LLM familiarity")

    if ai >= 4:
        reasons.append("Deep AI/ML skill set")

    if row.get("startup_experience_score", 0) > 0.5:
        reasons.append("Startup experience")
    if row.get("leadership_score", 0) > 0.6:
        reasons.append("Leadership capability")
    if row.get("github_activity_score", 0) > 0.6:
        reasons.append("Strong GitHub presence")
    if row.get("recruiter_engagement_score", 0) > 0.5:
        reasons.append("High recruiter engagement")
    if row.get("profile_visibility_score", 0) > 0.5:
        reasons.append("Good profile visibility")
    if row.get("semantic_similarity", 0) > 70:
        reasons.append("Strong semantic match to job requirements")
    if row.get("technical_score", 0) > 0.7:
        reasons.append("Top-quartile technical score")
    if row.get("career_progression_score", 0) > 0.6:
        reasons.append("Strong career progression")
    if row.get("open_to_work", 0) == 1:
        reasons.append("Currently open to work")

    if not reasons:
        reasons.append("Meets minimum qualification threshold")

    # --- Risks (negative signals) ---
    if row.get("disqualification_score", 0) > 0.3:
        risks.append("Multiple must-have skill gaps")
    if row.get("availability_score", 0) < 0.3:
        risks.append("Availability concerns")
    if row.get("risk_score", 0) > 0.4:
        risks.append("Elevated risk profile")
    if row.get("anomaly_penalty", 0) > 0.3:
        risks.append("Profile anomalies detected")
    if row.get("duplicate_penalty", 0) > 0.3:
        risks.append("Possible duplicate profile")
    if row.get("notice_period_score", 0) < 0.3:
        risks.append("Long notice period expected")
    if row.get("years_experience", 0) < 3:
        risks.append("Limited experience")
    if row.get("github_activity_score", 0) < 0.2:
        risks.append("Low open-source activity")

    if not risks:
        risks.append("No significant risks identified")

    # --- Format output ---
    lines = [f"**{decision} ({confidence:.0f}%)**", ""]
    lines.append("**Reasons:**")
    for r in reasons[:6]:
        lines.append(f"- {r}")

    if risks:
        lines.append("")
        lines.append("**Risks:**")
        for r in risks[:4]:
            lines.append(f"- {r}")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 5. Batch Decision Engine
# ---------------------------------------------------------------------------

FEATURE_COLS = [
    "retrieval_skill_count", "vector_db_skill_count", "llm_skill_count",
    "ai_skill_count", "startup_experience_score", "leadership_score",
    "github_activity_score", "recruiter_engagement_score",
    "profile_visibility_score", "technical_score", "experience_score",
    "behavior_score", "availability_score", "risk_score",
    "years_experience", "career_progression_score",
    "anomaly_penalty", "duplicate_penalty", "notice_period_score",
    "open_to_work",
]


def generate_decisions_batch(
    hybrid_rankings: pd.DataFrame,
    explanations: pd.DataFrame,
    features: pd.DataFrame,
) -> pd.DataFrame:
    """Generate hire decisions for all candidates in hybrid rankings."""
    print("  Generating hire decisions...")

    # Merge all data
    merged = hybrid_rankings[[
        "candidate_id", "atlas_score", "semantic_similarity", "hybrid_score",
        "final_rank", "requirement_match_score",
    ]].copy()

    merged = merged.merge(
        features[["candidate_id"] + FEATURE_COLS],
        on="candidate_id", how="left",
    )

    # disqualification_score lives in rankings, not features
    merged = merged.merge(
        hybrid_rankings[["candidate_id", "disqualification_score"]],
        on="candidate_id", how="left",
    )

    merged = merged.merge(
        explanations[["candidate_id", "candidate_summary", "selection_reason", "missing_requirements"]],
        on="candidate_id", how="left",
    )

    # Fill NaN for safety
    for col in FEATURE_COLS + ["requirement_match_score", "disqualification_score"]:
        merged[col] = merged[col].fillna(0)

    # Compute percentile-based thresholds from actual hybrid scores
    thresholds = compute_decision_thresholds(merged["hybrid_score"])
    print(f"    Thresholds: P75={thresholds['p75']:.2f}, P90={thresholds['p90']:.2f}")

    # Generate decisions for each candidate
    decisions = []
    confidences = []
    risk_levels = []
    reasonings = []

    for i, row in merged.iterrows():
        row_dict = row.to_dict()

        # Risk level
        rl = classify_risk(
            disqualification_score=row["disqualification_score"],
            availability_score=row["availability_score"],
            anomaly_penalty=row["anomaly_penalty"],
            duplicate_penalty=row["duplicate_penalty"],
        )
        risk_levels.append(rl)

        # Confidence
        conf = compute_confidence(
            atlas_score=row["atlas_score"],
            semantic_similarity=row["semantic_similarity"],
            requirement_match=row.get("requirement_match_score", 0),
            behavior_score=row["behavior_score"],
            disqualification_score=row["disqualification_score"],
        )
        confidences.append(conf)

        # Decision (percentile thresholds computed outside loop)
        dec = classify_hire_recommendation(
            hybrid_score=row["hybrid_score"],
            confidence=conf,
            risk_level=rl,
            hybrid_p75=thresholds["p75"],
            hybrid_p90=thresholds["p90"],
        )
        decisions.append(dec)

        # Reasoning
        reasoning = generate_decision_reasoning(row_dict, dec, conf, rl)
        reasonings.append(reasoning)

        if (i + 1) % 200 == 0:
            print(f"    {i + 1}/{len(merged)} candidates processed...")

    # Build result
    result = pd.DataFrame({
        "candidate_id": merged["candidate_id"].values,
        "hybrid_rank": merged["final_rank"].values,
        "atlas_score": merged["atlas_score"].values,
        "semantic_similarity": merged["semantic_similarity"].values,
        "hybrid_score": merged["hybrid_score"].values,
        "decision": decisions,
        "confidence": confidences,
        "risk_level": risk_levels,
        "decision_reasoning": reasonings,
    })

    result = result.sort_values("hybrid_rank")
    return result


# ---------------------------------------------------------------------------
# 6. Report Generation
# ---------------------------------------------------------------------------

def generate_decision_board_report(decisions: pd.DataFrame) -> str:
    """Generate the top_100_decision_board.md report."""
    lines = [
        "# Top 100 Decision Board",
        "",
        "## Executive Summary",
        "",
    ]

    # Decision distribution
    dec_counts = decisions.head(100)["decision"].value_counts()
    for dec, count in dec_counts.items():
        lines.append(f"- **{dec}**: {count}/100 candidates")

    lines.append("")

    # Risk distribution
    risk_counts = decisions.head(100)["risk_level"].value_counts()
    lines.append("**Risk Distribution (Top 100):**")
    for risk, count in risk_counts.items():
        lines.append(f"- **{risk}**: {count}/100 candidates")

    lines.extend([
        "",
        "---",
        "",
        "## Candidate Decision Details",
        "",
    ])

    for _, row in decisions.head(100).iterrows():
        lines.extend([
            f"### #{int(row['hybrid_rank'])} — {row['candidate_id']}",
            "",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Atlas Score | {row['atlas_score']:.2f} |",
            f"| Semantic Similarity | {row['semantic_similarity']:.2f} |",
            f"| Hybrid Score | {row['hybrid_score']:.2f} |",
            f"| **Decision** | **{row['decision']}** |",
            f"| Confidence | {row['confidence']:.1f}% |",
            f"| Risk Level | {row['risk_level']} |",
            "",
            row["decision_reasoning"],
            "",
            "---",
            "",
        ])

    return "\n".join(lines)
