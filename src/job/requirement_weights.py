"""Requirement Weights Generator - Convert parsed JD requirements into weighted skill/category targets."""

from typing import Any
from src.job.jd_parser import JDRequirements
from src.job.skill_normalizer import normalize_skill, SKILL_CATEGORIES


def generate_requirement_weights(reqs: JDRequirements) -> dict[str, float]:
    """Generate normalized weights (0-1) for each skill category based on the JD.

    Logic:
    - must_have skills get weight 1.0
    - nice_to_have skills get weight 0.6
    - preferred skills get weight 0.4
    - non-mentioned categories get weight 0.0
    - leadership/startup/domain add their own weights
    """
    weights = {}

    # Initialize all categories at 0
    for category in SKILL_CATEGORIES:
        weights[category] = 0.0

    # Map must_have skills -> weight 1.0
    for skill_text in reqs.must_have_skills:
        category = _resolve_skill_to_category(skill_text)
        if category:
            weights[category] = max(weights.get(category, 0), 1.0)

    # Map nice_to_have skills -> weight 0.6
    for skill_text in reqs.nice_to_have_skills:
        category = _resolve_skill_to_category(skill_text)
        if category and weights.get(category, 0) < 0.6:
            weights[category] = 0.6

    # Map preferred skills -> weight 0.4
    for skill_text in reqs.preferred_skills:
        category = _resolve_skill_to_category(skill_text)
        if category and weights.get(category, 0) < 0.4:
            weights[category] = 0.4

    # Add leadership weight
    leadership = reqs.leadership_requirements
    if leadership.get("required"):
        weights["leadership"] = 0.8 if leadership.get("level") in ("founding_ic", "team_lead") else 0.5
    elif leadership.get("signals"):
        weights["leadership"] = 0.4

    # Add startup weight
    startup = reqs.startup_requirements
    if startup.get("required"):
        weights["startup"] = 0.8
    elif startup.get("preferred"):
        weights["startup"] = 0.6
    elif startup.get("signals"):
        weights["startup"] = 0.4

    # Add domain weights based on inferred domains
    domain = reqs.domain_requirements
    for dom in domain.get("domains", []):
        if dom == "hr_tech":
            weights["hr_tech"] = 0.5
        elif dom == "talent_intelligence":
            weights["talent_intelligence"] = 0.5
        elif dom == "marketplace":
            weights["marketplace"] = 0.5

    # Add evaluation weight (often mentioned in AI/ML JDs)
    eval_keywords = ["evaluation", "ndcg", "mrr", "a/b test", "metrics"]
    for skill_text in reqs.must_have_skills + reqs.nice_to_have_skills:
        if any(kw in skill_text.lower() for kw in eval_keywords):
            weights["evaluation"] = max(weights.get("evaluation", 0), 0.9)
            break

    # Add programming weight (usually implicit)
    prog_keywords = ["python", "java", "javascript", "coding", "code quality"]
    for skill_text in reqs.must_have_skills + reqs.nice_to_have_skills:
        if any(kw in skill_text.lower() for kw in prog_keywords):
            weights["programming"] = max(weights.get("programming", 0), 0.8)
            break

    # Remove zero-weight categories for cleanliness
    weights = {k: v for k, v in weights.items() if v > 0}

    return weights


def _resolve_skill_to_category(skill_text: str) -> str | None:
    """Resolve a free-text skill description to a canonical category.

    Uses multiple strategies:
    1. Direct normalize_skill lookup
    2. Keyword matching against known tech terms
    3. Semantic grouping based on context
    """
    if not skill_text:
        return None

    text_lower = skill_text.lower()

    # Strategy 1: Direct normalization of the full text
    category = normalize_skill(skill_text)
    if category:
        return category

    # Strategy 2: Extract and normalize individual tech terms from the text
    # Look for specific tech names embedded in descriptions
    tech_terms = [
        ("sentence-transformers", "embeddings"),
        ("sentence transformers", "embeddings"),
        ("openai embeddings", "embeddings"),
        ("bge", "embeddings"),
        ("e5", "embeddings"),
        ("embedding", "embeddings"),
        ("vector database", "vector_database"),
        ("vector databases", "vector_database"),
        ("hybrid search", "retrieval"),
        ("pinecone", "vector_database"),
        ("weaviate", "vector_database"),
        ("qdrant", "vector_database"),
        ("milvus", "vector_database"),
        ("opensearch", "retrieval"),
        ("elasticsearch", "retrieval"),
        ("faiss", "vector_database"),
        ("bm25", "retrieval"),
        ("ndcg", "evaluation"),
        ("mrr", "evaluation"),
        ("map", "evaluation"),
        ("a/b test", "evaluation"),
        ("lora", "fine_tuning"),
        ("qlora", "fine_tuning"),
        ("peft", "fine_tuning"),
        ("xgboost", "ranking"),
        ("learning to rank", "ranking"),
        ("ranking", "ranking"),
        ("retrieval", "retrieval"),
        ("search", "retrieval"),
        ("retrieval systems", "retrieval"),
        ("python", "programming"),
        ("distributed systems", "distributed_systems"),
        ("open-source", "machine_learning"),
        ("hr-tech", "product_engineering"),
        ("recruiting", "product_engineering"),
        ("marketplace", "product_engineering"),
        ("langchain", "llm"),
        ("llm", "llm"),
        ("fine-tuning", "fine_tuning"),
        ("ml", "machine_learning"),
        ("ai", "machine_learning"),
    ]

    for term, cat in tech_terms:
        if term in text_lower:
            return cat

    # Strategy 3: Broad semantic matching
    if any(w in text_lower for w in ["evaluat", "benchmark", "metric"]):
        return "evaluation"
    if any(w in text_lower for w in ["infra", "scale", "deploy"]):
        return "distributed_systems"
    if any(w in text_lower for w in ["product", "ship", "build"]):
        return "product_engineering"

    return None


def format_weights_for_display(weights: dict[str, float]) -> str:
    """Format weights as a readable string."""
    sorted_weights = sorted(weights.items(), key=lambda x: -x[1])
    lines = []
    for category, weight in sorted_weights:
        bar = "█" * int(weight * 20) + "░" * (20 - int(weight * 20))
        lines.append(f"  {category:25s} [{bar}] {weight:.2f}")
    return "\n".join(lines)


if __name__ == "__main__":
    # Quick test
    from src.job.jd_parser import parse_jd_from_file
    reqs = parse_jd_from_file("jd_full.txt")
    weights = generate_requirement_weights(reqs)
    print("=== Requirement Weights ===")
    print(format_weights_for_display(weights))
