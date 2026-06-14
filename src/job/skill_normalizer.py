"""Skill Normalizer - Map diverse skill names to canonical categories."""

import re
from typing import Optional


# Canonical skill categories with exhaustive alias maps
SKILL_CATEGORIES = {
    "retrieval": {
        "aliases": [
            "information retrieval", "search engine", "elasticsearch", "solr",
            "vector search", "semantic search", "retrieval augmented generation",
            "rag", "embedding search", "dense retrieval", "sparse retrieval",
            "bm25", "tf-idf", "query understanding", "query expansion",
            "document ranking", "search relevance", "inverted index",
            "full-text search", "keyword search", "hybrid search",
            "retrieval systems", "vector search systems",
        ],
        "keywords_in_name": ["retriev", "search", "bm25", "tf-idf", "rag"],
    },
    "vector_database": {
        "aliases": [
            "faiss", "pinecone", "weaviate", "milvus", "chroma", "qdrant",
            "vector database", "vector db", "embedding search",
            "pgvector", "annoy", "similarity search", "ann index",
            "approximate nearest neighbor", "hnsw", "ivf",
        ],
        "keywords_in_name": ["faiss", "pinecone", "weaviate", "milvus", "chroma",
                             "qdrant", "vector db", "pgvector", "annoy"],
    },
    "embeddings": {
        "aliases": [
            "embeddings", "sentence-transformers", "sentence transformers",
            "openai embeddings", "bge", "e5", "embedding model",
            "text embeddings", "embedding drift", "embedding generation",
            "embedding index", "word2vec", "fasttext", "glove",
            "text embedding", "embedding infrastructure",
        ],
        "keywords_in_name": ["embedding", "sentence-transform", "bge", "word2vec"],
    },
    "ranking": {
        "aliases": [
            "ranking", "learning to rank", "ltr", "document ranking",
            "search relevance", "recommendation system", "recommendations",
            "collaborative filtering", "content-based filtering",
            "cross-encoder", "re-ranking", "reranking", "rerank",
            "xgboost ranking", "lambda MART", "ndcg",
        ],
        "keywords_in_name": ["rank", "ltr", "ndcg", "recommend"],
    },
    "llm": {
        "aliases": [
            "large language model", "llm", "gpt", "chatgpt", "openai",
            "anthropic", "claude", "langchain", "llamaindex", "llama index",
            "prompt engineering", "fine-tuning llm", "instruction tuning",
            "rlhf", "text generation", "chatbot", "conversational ai",
            "tokenization", "tokenizer", "context window", "inference",
            "model serving", "quantization", "distillation", "ai agent",
            "function calling", "tool use", "chain of thought",
            "few-shot learning", "zero-shot", "in-context learning",
            "gpt-4", "gpt-3", "llama", "mistral", "falcon",
        ],
        "keywords_in_name": ["llm", "gpt", "langchain", "llama", "prompt",
                             "chatbot", "transformer", "bert"],
    },
    "fine_tuning": {
        "aliases": [
            "fine-tuning", "fine tuning", "finetuning", "finetune",
            "lora", "qlora", "peft", "adapter tuning",
            "instruction tuning", "rlhf", "dpo", "ppo",
            "transfer learning", "model training", "hugging face",
            "huggingface",
        ],
        "keywords_in_name": ["fine-tun", "finetun", "lora", "qlora", "peft",
                             "hugging"],
    },
    "machine_learning": {
        "aliases": [
            "machine learning", "deep learning", "neural network",
            "pytorch", "tensorflow", "keras", "scikit-learn",
            "nlp", "natural language processing", "computer vision",
            "reinforcement learning", "generative ai", "genai",
            "transformer", "diffusion", "gan", "autoencoder",
            "data science", "statistical modeling", "predictive modeling",
            "mlops", "ml pipeline", "xgboost", "random forest",
            "gradient boosting", "cnn", "rnn", "lstm",
            "anomaly detection", "time series",
        ],
        "keywords_in_name": ["machine learn", "deep learn", "neural", "pytorch",
                             "tensorflow", "keras", "sklearn", "scikit",
                             "nlp", "cv", "ml", "ai"],
    },
    "programming": {
        "aliases": [
            "python", "java", "javascript", "typescript", "go", "golang",
            "rust", "c++", "c#", "scala", "r", "ruby", "php", "swift",
            "kotlin", "perl", "haskell", "sql", "spark", "kafka",
        ],
        "keywords_in_name": ["python", "java", "javascript", "typescript",
                             "golang", "rust", "scala", "kotlin", "swift"],
    },
    "evaluation": {
        "aliases": [
            "evaluation frameworks", "ndcg", "mrr", "map",
            "offline evaluation", "online evaluation", "a/b testing",
            "ab testing", "metrics", "precision", "recall", "f1",
            "offline-to-online correlation", "evaluation infrastructure",
        ],
        "keywords_in_name": ["evaluat", "ndcg", "mrr", "metric", "a/b"],
    },
    "distributed_systems": {
        "aliases": [
            "distributed systems", "large-scale inference",
            "distributed computing", "microservices", "kubernetes",
            "docker", "cloud", "aws", "gcp", "azure", "infrastructure",
        ],
        "keywords_in_name": ["distributed", "kubernetes", "docker", "cloud",
                             "infrastructure", "microservice"],
    },
    "product_engineering": {
        "aliases": [
            "product engineering", "full stack", "full-stack", "backend",
            "api", "rest", "graphql", "frontend", "react", "node",
            "ship", "deploy", "ci/cd", "production",
        ],
        "keywords_in_name": ["product", "full stack", "backend", "frontend",
                             "ship", "deploy", "api"],
    },
}


def normalize_skill(skill_name: str) -> Optional[str]:
    """Map a single skill name to its canonical category.

    Returns the canonical category name, or None if no match.
    """
    if not isinstance(skill_name, str) or not skill_name.strip():
        return None

    name_lower = skill_name.lower().strip()

    # Direct alias match (fastest path)
    for category, config in SKILL_CATEGORIES.items():
        for alias in config["aliases"]:
            if name_lower == alias.lower():
                return category

    # Substring match against alias list
    for category, config in SKILL_CATEGORIES.items():
        for alias in config["aliases"]:
            if alias.lower() in name_lower or name_lower in alias.lower():
                return category

    # Keyword-in-name match (fallback)
    for category, config in SKILL_CATEGORIES.items():
        for kw in config["keywords_in_name"]:
            if kw.lower() in name_lower:
                return category

    return None


def normalize_skill_list(skills_list) -> dict[str, int]:
    """Count skills per canonical category from a list of skill dicts/names.

    Handles both Python lists and numpy arrays (from parquet round-trips).
    Returns dict mapping category_name -> count.
    """
    import numpy as np

    if isinstance(skills_list, np.ndarray):
        skills_list = skills_list.tolist()
    if not isinstance(skills_list, list):
        return {}

    counts = {}
    for skill in skills_list:
        name = ""
        if isinstance(skill, dict):
            name = str(skill.get("name", "")).strip()
        elif isinstance(skill, str):
            name = skill.strip()
        else:
            continue

        if not name:
            continue

        category = normalize_skill(name)
        if category:
            counts[category] = counts.get(category, 0) + 1

    return counts


def get_all_categories() -> list[str]:
    """Return all canonical category names."""
    return list(SKILL_CATEGORIES.keys())


def get_category_aliases(category: str) -> list[str]:
    """Return all known aliases for a category."""
    if category in SKILL_CATEGORIES:
        return SKILL_CATEGORIES[category]["aliases"]
    return []


def compute_skill_overlap(
    candidate_categories: dict[str, int],
    required_categories: dict[str, float],
) -> float:
    """Compute how well a candidate's skill profile matches required skills.

    Args:
        candidate_categories: category -> count from normalize_skill_list
        required_categories: category -> weight (0-1) from requirement weights

    Returns:
        Overlap score 0-1.
    """
    if not required_categories:
        return 0.0

    total_weight = sum(required_categories.values())
    if total_weight == 0:
        return 0.0

    matched_weight = 0.0
    for category, weight in required_categories.items():
        if category in candidate_categories and candidate_categories[category] > 0:
            # Bonus for having more than 1 mention
            multiplier = min(candidate_categories[category], 3) / 1.5
            matched_weight += weight * min(multiplier, 1.0)

    return round(matched_weight / total_weight, 4)


if __name__ == "__main__":
    # Test normalization
    test_skills = [
        "python", "faiss", "pinecone", "embeddings",
        "bm25", "fine-tuning", "react", "kubernetes",
        "vector search", "sentence-transformers",
    ]

    print("=== Skill Normalization Test ===")
    for skill in test_skills:
        category = normalize_skill(skill)
        print(f"  {skill:30s} -> {category}")

    print("\n=== Category Counts ===")
    counts = normalize_skill_list(test_skills)
    for cat, count in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"  {cat:25s}: {count}")
