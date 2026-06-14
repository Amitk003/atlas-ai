"""Hybrid Ranking Pipeline - Semantic retrieval and reranking layer."""

import json
import os
import sys
import time
import pandas as pd
import numpy as np

sys.stdout.reconfigure(encoding="utf-8")

# Reproducibility
np.random.seed(42)

from src.ranking.semantic_docs import (
    build_candidate_documents_batch,
    build_job_semantic_text,
)
from src.ranking.embedding_engine import (
    load_embedding_model,
    encode_texts,
    compute_cosine_similarity,
)
from src.ranking.hybrid_scorer import (
    compute_hybrid_scores,
    rerank_candidates,
    analyze_ranking_changes,
    generate_hybrid_analysis_md,
)


def run_hybrid_pipeline(
    rankings_path: str = "data_processed/candidate_rankings.parquet",
    explanations_path: str = "data_processed/candidate_explanations.parquet",
    jd_path: str = "data_processed/jd_requirements.json",
    output_dir: str = "data_processed",
    top_n: int = 1000,
    model_name: str = "BAAI/bge-base-en-v1.5",
):
    """Run the full hybrid ranking pipeline."""
    start = time.time()

    os.makedirs(output_dir, exist_ok=True)
    from src.config import REPORTS_VALIDATION_DIR
    REPORTS_VALIDATION_DIR.mkdir(exist_ok=True)

    print("=" * 60)
    print("SEMANTIC RETRIEVAL & RERANKING LAYER")
    print("=" * 60)

    # === Load inputs ===
    print("\n[1/7] Loading inputs...")
    rankings = pd.read_parquet(rankings_path)
    explanations = pd.read_parquet(explanations_path)
    with open(jd_path, "r", encoding="utf-8") as f:
        jd = json.load(f)
    print(f"  Rankings: {len(rankings):,} candidates")
    print(f"  Explanations: {len(explanations):,} records")
    print(f"  JD: {jd.get('job_title', 'Unknown')} at {jd.get('company', 'Unknown')}")

    # === Step 1: Build Job Semantic Document ===
    print("\n[2/7] Building job semantic document...")
    jd_text = build_job_semantic_text(jd)
    print(f"  JD document: {len(jd_text)} chars")
    print(f"  Preview: {jd_text[:200]}...")

    # === Step 2: Build Candidate Semantic Documents ===
    print("\n[3/7] Building candidate semantic documents...")
    # Deduplicate explanations (keep first occurrence per candidate_id)
    exp_dedup = explanations.drop_duplicates(subset="candidate_id", keep="first")
    candidate_docs = build_candidate_documents_batch(exp_dedup, top_n=top_n)
    print(f"  Built {len(candidate_docs)} candidate documents")

    # === Step 3: Load Embedding Model ===
    print("\n[4/7] Loading embedding model...")
    model = load_embedding_model(model_name)

    # === Step 4: Encode JD ===
    print("\n[5/7] Encoding texts...")
    jd_embedding = encode_texts(model, [jd_text], batch_size=1)[0]
    candidate_embeddings = encode_texts(
        model,
        candidate_docs["candidate_semantic_text"].tolist(),
        batch_size=64,
    )

    # === Step 5: Compute Semantic Similarity ===
    print("\n[6/7] Computing semantic similarity and hybrid scores...")
    semantic_scores = compute_cosine_similarity(jd_embedding, candidate_embeddings)

    # Normalize to 0-100
    sem_min, sem_max = semantic_scores.min(), semantic_scores.max()
    if sem_max > sem_min:
        semantic_scores_norm = (semantic_scores - sem_min) / (sem_max - sem_min) * 100
    else:
        semantic_scores_norm = np.full_like(semantic_scores, 50.0)

    # Hybrid scores
    atlas_scores = candidate_docs["atlas_score"].values.astype(float)
    hybrid_scores = compute_hybrid_scores(atlas_scores, semantic_scores_norm)

    # Build results
    hybrid_results = pd.DataFrame({
        "candidate_id": candidate_docs["candidate_id"].values,
        "atlas_score": atlas_scores,
        "semantic_similarity": np.round(semantic_scores_norm, 4),
        "hybrid_score": hybrid_scores,
    })
    hybrid_results = hybrid_results.sort_values("hybrid_score", ascending=False).reset_index(drop=True)
    hybrid_results["hybrid_rank"] = range(1, len(hybrid_results) + 1)

    print(f"  Top 5 hybrid scores:")
    for _, row in hybrid_results.head(5).iterrows():
        print(f"    {row['candidate_id']}: atlas={row['atlas_score']:.1f}, "
              f"semantic={row['semantic_similarity']:.1f}, hybrid={row['hybrid_score']:.1f}")

    # === Step 6: Rerank and Analyze ===
    print("\n[7/7] Reranking and analyzing...")

    # Full reranked results (top 1000)
    reranked = rerank_candidates(rankings, hybrid_results, top_n=top_n)

    # Save hybrid rankings
    parquet_path = os.path.join(output_dir, "candidate_hybrid_rankings.parquet")
    reranked.to_parquet(parquet_path, index=False)
    print(f"  Saved: {parquet_path}")

    # Analyze changes
    analysis = analyze_ranking_changes(rankings, reranked, top_n=100)

    # Generate analysis report
    analysis_md = generate_hybrid_analysis_md(analysis, reranked, jd)
    md_path = str(REPORTS_VALIDATION_DIR / "hybrid_ranking_analysis.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(analysis_md)
    print(f"  Saved: {md_path}")

    # === Summary ===
    elapsed = time.time() - start
    print(f"\n{'=' * 60}")
    print(f"HYBRID RANKING PIPELINE COMPLETE in {elapsed:.1f}s")
    print(f"{'=' * 60}")

    print(f"\nResults:")
    print(f"  Candidates reranked: {len(reranked):,}")
    print(f"  Top 100 overlap: {analysis['unchanged_count']}/100 ({analysis['overlap_pct']}%)")
    print(f"  Promoted into Top 100: {analysis['promoted_count']}")
    print(f"  Demoted from Top 100: {analysis['demoted_count']}")

    print(f"\nTop 10 Hybrid Candidates:")
    for _, row in reranked.head(10).iterrows():
        print(f"  #{int(row['final_rank']):3d} {row['candidate_id']}: "
              f"atlas={row['atlas_score']:.1f}, semantic={row['semantic_similarity']:.1f}, "
              f"hybrid={row['hybrid_score']:.1f}")

    print(f"\nReports generated:")
    print(f"  - {parquet_path}")
    print(f"  - {md_path}")

    return reranked


if __name__ == "__main__":
    run_hybrid_pipeline()
