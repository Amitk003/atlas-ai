"""Embedding Engine - Load and run sentence-transformer models for semantic similarity."""

import numpy as np
import pandas as pd
from typing import Any

# Default model - bge-base-en-v1.5 is a good balance of quality and speed
DEFAULT_MODEL = "BAAI/bge-base-en-v1.5"


def load_embedding_model(model_name: str = DEFAULT_MODEL):
    """Load a sentence-transformer model.

    Returns the model object ready for encoding.
    """
    from sentence_transformers import SentenceTransformer

    print(f"  Loading embedding model: {model_name}...")
    model = SentenceTransformer(model_name)
    try:
        dim = model.get_embedding_dimension()
    except AttributeError:
        dim = model.get_sentence_embedding_dimension()
    print(f"  Model loaded. Embedding dim: {dim}")
    return model


def encode_texts(model, texts: list[str], batch_size: int = 64) -> np.ndarray:
    """Encode a list of texts into embeddings.

    Args:
        model: SentenceTransformer model.
        texts: List of text strings.
        batch_size: Batch size for encoding.

    Returns:
        numpy array of shape (len(texts), embedding_dim).
    """
    print(f"  Encoding {len(texts)} texts...")
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=True,
        normalize_embeddings=True,  # Normalize for cosine similarity
    )
    print(f"  Encoded: shape={embeddings.shape}")
    return embeddings


def compute_cosine_similarity(query_embedding: np.ndarray, candidate_embeddings: np.ndarray) -> np.ndarray:
    """Compute cosine similarity between a query and candidate embeddings.

    Since embeddings are L2-normalized, dot product = cosine similarity.
    """
    # query_embedding: (dim,) or (1, dim)
    # candidate_embeddings: (n, dim)
    if query_embedding.ndim == 1:
        query_embedding = query_embedding.reshape(1, -1)

    similarities = np.dot(candidate_embeddings, query_embedding.T).flatten()
    return similarities


def compute_semantic_rankings(
    jd_text: str,
    candidate_texts: list[str],
    candidate_ids: list[str],
    atlas_scores: np.ndarray,
    model_name: str = DEFAULT_MODEL,
    atlas_weight: float = 0.70,
    semantic_weight: float = 0.30,
) -> pd.DataFrame:
    """End-to-end semantic ranking pipeline.

    1. Load model
    2. Encode JD and candidates
    3. Compute semantic similarity
    4. Compute hybrid score
    5. Return ranked DataFrame
    """
    # Load model
    model = load_embedding_model(model_name)

    # Encode JD
    print("  Encoding job description...")
    jd_embedding = encode_texts(model, [jd_text], batch_size=1)[0]

    # Encode candidates
    candidate_embeddings = encode_texts(model, candidate_texts, batch_size=64)

    # Compute semantic similarity
    print("  Computing semantic similarity...")
    semantic_scores = compute_cosine_similarity(jd_embedding, candidate_embeddings)

    # Normalize semantic scores to 0-100 scale
    # Min-max normalization
    sem_min = semantic_scores.min()
    sem_max = semantic_scores.max()
    if sem_max > sem_min:
        semantic_scores_norm = (semantic_scores - sem_min) / (sem_max - sem_min) * 100
    else:
        semantic_scores_norm = np.full_like(semantic_scores, 50.0)

    # Compute hybrid score
    print("  Computing hybrid scores...")
    hybrid_scores = atlas_weight * atlas_scores + semantic_weight * semantic_scores_norm

    # Build results DataFrame
    results = pd.DataFrame({
        "candidate_id": candidate_ids,
        "atlas_score": atlas_scores,
        "semantic_similarity": np.round(semantic_scores_norm, 4),
        "hybrid_score": np.round(hybrid_scores, 4),
    })

    # Sort by hybrid score
    results = results.sort_values("hybrid_score", ascending=False).reset_index(drop=True)
    results["hybrid_rank"] = range(1, len(results) + 1)

    print(f"  Hybrid rankings computed for {len(results)} candidates")
    return results


if __name__ == "__main__":
    # Quick test
    import json

    with open("data_processed/jd_requirements.json", "r", encoding="utf-8") as f:
        jd = json.load(f)

    from src.ranking.semantic_docs import build_job_semantic_text
    jd_text = build_job_semantic_text(jd)
    print(f"JD text length: {len(jd_text)} chars")
    print(f"Sample: {jd_text[:200]}")
