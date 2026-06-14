"""
Generate final_submission/top_100_candidates.csv

Uses the validated hybrid formula:
  score = 0.80 * atlas_score + 0.20 * semantic_similarity

Columns: candidate_id, rank, score, reasoning
"""

import sys
import os
import ast

import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")


VECTOR_DB_SKILLS = {"pinecone", "qdrant", "milvus", "pgvector", "faiss", "weaviate", "elasticsearch", "opensearch", "vector search", "vector database"}

def build_reasoning(row):
    """Build a concise one-liner reasoning from candidate data."""
    parts = []

    # Guard against missing data
    reason = row.get("selection_reason", "")
    if pd.isna(reason) or not isinstance(reason, str) or len(reason.strip()) == 0:
        return "Strong candidate with high atlas and semantic alignment"

    # Extract strongest skills from top_evidence
    evidence_str = row.get("top_evidence", "")
    skills = []
    if isinstance(evidence_str, str) and evidence_str.startswith("{"):
        try:
            evidence = ast.literal_eval(evidence_str)
            skills = evidence.get("strongest_skills", [])[:3]
        except Exception:
            pass

    # Build reasoning from skills
    if skills:
        parts.append(f"Strong {', '.join(skills[:2]).lower()} expertise")

    # Check for key signals — use skills list for vector DB detection to avoid substring false positives
    reason_lower = reason.lower()
    skills_lower = [s.lower() for s in skills]
    signals = []
    if any(v in skills_lower for v in VECTOR_DB_SKILLS) or any(v in reason_lower for v in ["vector db", "pinecone", "qdrant", "milvus", "pgvector", "faiss", "weaviate"]):
        signals.append("vector database experience")
    if "startup" in reason_lower:
        signals.append("startup background")
    if "github" in reason_lower:
        signals.append("high GitHub activity")
    if any(kw in reason_lower for kw in ["leader", "senior", "staff", "principal"]):
        signals.append("senior-level experience")
    if "evaluat" in reason_lower:
        signals.append("evaluation framework expertise")
    if "retriev" in reason_lower:
        signals.append("retrieval systems expertise")
    if any(kw in reason_lower for kw in ["llm", "fine-tun", "qlora", "lora"]):
        signals.append("LLM/fine-tuning experience")
    if any(kw in reason_lower for kw in ["recruiter engagement", "recruiter response", "engagement score"]):
        signals.append("strong recruiter engagement")
    if any(kw in reason_lower for kw in ["open to work", "open_to_work"]):
        signals.append("actively open to work")
    if any(kw in reason_lower for kw in ["availability", "notice period"]):
        signals.append("strong availability")
    if "low risk" in reason_lower:
        signals.append("low risk profile")

    # Take top signals
    if signals:
        parts.append(", ".join(signals[:4]))

    if not parts:
        # Fallback: use the raw selection reason, truncated to 200 chars
        parts.append(reason[:200])

    result = ". ".join(parts).strip().rstrip(".")
    return result if result else "Strong candidate with high atlas and semantic alignment"


def main():
    # Load data
    hybrid = pd.read_parquet("data_processed/candidate_hybrid_rankings.parquet")
    exp = pd.read_parquet("data_processed/candidate_explanations.parquet")

    # Recompute hybrid score: 0.80 Atlas + 0.20 Semantic
    hybrid["final_score"] = (
        0.80 * hybrid["atlas_score"] + 0.20 * hybrid["semantic_similarity"]
    ).round(4)

    # Sort by final_score descending, take top 100
    top100 = hybrid.sort_values("final_score", ascending=False).head(100).copy()

    # Assign rank
    top100["rank"] = range(1, len(top100) + 1)

    # Merge with explanations for reasoning
    top100 = top100.merge(
        exp[["candidate_id", "selection_reason", "top_evidence", "candidate_summary"]],
        on="candidate_id",
        how="left",
    )

    # Build reasoning for each candidate
    top100["reasoning"] = top100.apply(build_reasoning, axis=1)

    # Build final DataFrame
    output = top100[["candidate_id", "rank", "final_score", "reasoning"]].copy()
    output.columns = ["candidate_id", "rank", "score", "reasoning"]

    # Export
    os.makedirs("final_submission", exist_ok=True)
    output_path = "final_submission/top_100_candidates.csv"
    output.to_csv(output_path, index=False)

    print(f"Exported {len(output)} candidates to {output_path}")
    print(f"\nTop 10:")
    for _, r in output.head(10).iterrows():
        print(f"  #{int(r['rank'])} {r['candidate_id']} score={r['score']:.4f}")
        print(f"     {r['reasoning']}")


if __name__ == "__main__":
    main()
