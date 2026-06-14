"""Semantic Document Builder - Create text representations for candidates and jobs."""

import pandas as pd
import numpy as np
from typing import Any


def build_candidate_semantic_text(row: pd.Series) -> str:
    """Build a semantic text document for a single candidate.

    Combines: candidate_summary, selection_reason, top_evidence
    into a single searchable text block.
    """
    parts = []

    # Summary
    summary = str(row.get("candidate_summary", "")).strip()
    if summary:
        parts.append(summary)

    # Selection reason
    reason = str(row.get("selection_reason", "")).strip()
    if reason:
        parts.append(reason)

    # Evidence
    evidence = str(row.get("top_evidence", "")).strip()
    if evidence:
        # Clean up dict-like formatting
        evidence = evidence.replace("{", "").replace("}", "").replace("'", "").replace('"', "")
        parts.append(f"Key evidence: {evidence}")

    text = " ".join(parts)

    # Ensure minimum length for embedding quality
    if len(text) < 20:
        text = f"Candidate {row.get('candidate_id', 'unknown')} with atlas score {row.get('atlas_score', 0)}"

    return text


def build_job_semantic_text(jd_requirements: dict) -> str:
    """Build a semantic text document for the job description.

    Combines: must-have requirements, preferred requirements,
    fit dimensions, and disqualifiers into a single text block.
    """
    parts = []

    # Job title and company
    title = jd_requirements.get("job_title", "")
    company = jd_requirements.get("company", "")
    if title:
        parts.append(f"Job: {title}")
    if company:
        parts.append(f"Company: {company}")

    # Must-have skills
    must_have = jd_requirements.get("must_have_skills", [])
    if must_have:
        parts.append("Must have: " + "; ".join(str(s) for s in must_have))

    # Nice-to-have skills
    nice_have = jd_requirements.get("nice_to_have_skills", [])
    if nice_have:
        parts.append("Nice to have: " + "; ".join(str(s) for s in nice_have))

    # Experience requirements
    exp = jd_requirements.get("experience_range", {})
    if exp:
        min_y = exp.get("min_years", "?")
        max_y = exp.get("max_years", "?")
        parts.append(f"Experience: {min_y}-{max_y} years")

    # Fit dimensions
    fit = jd_requirements.get("candidate_fit_dimensions", {})
    if fit:
        dim_strs = [f"{k}: {v}" for k, v in fit.items() if isinstance(v, (int, float))]
        if dim_strs:
            parts.append("Target profile: " + "; ".join(dim_strs))

    # Disqualifiers
    disq = jd_requirements.get("disqualifiers", [])
    if disq:
        parts.append("Disqualifiers: " + "; ".join(str(d) for d in disq))

    # Leadership requirements
    leadership = jd_requirements.get("leadership_requirements", {})
    if leadership.get("required"):
        parts.append("Leadership required: mentoring and team growth")

    # Startup requirements
    startup = jd_requirements.get("startup_requirements", {})
    if startup.get("required"):
        parts.append("Startup experience required: scrappy, fast-paced, Series A environment")

    # Culture signals
    culture = jd_requirements.get("culture_signals", [])
    if culture:
        parts.append("Culture: " + ", ".join(culture))

    return " ".join(parts)


def build_candidate_documents_batch(
    explanations: pd.DataFrame,
    top_n: int = 1000,
) -> pd.DataFrame:
    """Build semantic documents for the top N candidates.

    Returns DataFrame with candidate_id and candidate_semantic_text.
    """
    print("  Building candidate semantic documents...")

    # Take top N by atlas_score
    top_candidates = explanations.nlargest(top_n, "atlas_score").copy()

    texts = []
    for idx, row in top_candidates.iterrows():
        text = build_candidate_semantic_text(row)
        texts.append(text)

    result = pd.DataFrame({
        "candidate_id": top_candidates["candidate_id"].values,
        "atlas_score": top_candidates["atlas_score"].values,
        "rank": top_candidates["rank"].values,
        "candidate_semantic_text": texts,
    })

    print(f"  Built {len(texts)} candidate documents")
    return result


if __name__ == "__main__":
    # Quick test
    import json

    exp = pd.read_parquet("data_processed/candidate_explanations.parquet")
    with open("data_processed/jd_requirements.json", "r", encoding="utf-8") as f:
        jd = json.load(f)

    print("=== Job Semantic Text ===")
    job_text = build_job_semantic_text(jd)
    print(job_text[:500])
    print()

    print("=== Top 3 Candidate Semantic Texts ===")
    top3 = exp[exp["rank"] <= 3]
    for _, row in top3.iterrows():
        print(f"\n{row['candidate_id']}:")
        print(f"  {build_candidate_semantic_text(row)[:200]}")
