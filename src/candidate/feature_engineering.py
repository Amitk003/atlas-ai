"""Candidate Feature Engineering - extract intelligence features from raw candidate data."""

import re
import pandas as pd
import numpy as np


# Skill categorization keywords
AI_SKILL_KEYWORDS = [
    "machine learning", "deep learning", "neural network", "pytorch", "tensorflow",
    "keras", "scikit-learn", "nlp", "natural language processing",
    "computer vision", "reinforcement learning", "generative ai", "genai",
    "transformer", "bert", "gpt", "diffusion", "gan", "autoencoder",
    "fine-tuning", "transfer learning", "model training",
    "data science", "statistical modeling", "predictive modeling",
    "mlops", "ml pipeline", "xgboost", "random forest", "gradient boosting",
    "cnn", "rnn", "lstm", "object detection", "image classification",
    "speech recognition", "recommendation system", "time series", "anomaly detection",
]

RETRIEVAL_SKILL_KEYWORDS = [
    "information retrieval", "search engine", "elasticsearch", "solr",
    "vector search", "semantic search", "rag", "retrieval augmented generation",
    "embedding search", "vector database", "faiss", "pinecone", "weaviate",
    "milvus", "chroma", "qdrant", "similarity search",
    "dense retrieval", "sparse retrieval", "bm25", "tf-idf",
    "query understanding", "query expansion", "document ranking",
    "search relevance", "inverted index", "full-text search",
]

LLM_SKILL_KEYWORDS = [
    "large language model", "llm", "gpt", "chatgpt", "openai", "anthropic",
    "claude", "langchain", "llamaindex", "llama index", "prompt engineering",
    "rag", "fine-tuning llm", "instruction tuning", "rlhf",
    "text generation", "chatbot", "conversational ai",
    "tokenization", "tokenizer", "context window", "inference",
    "model serving", "quantization", "distillation", "agent", "ai agent",
    "function calling", "tool use", "chain of thought",
    "few-shot learning", "zero-shot", "in-context learning",
]

VECTOR_DB_KEYWORDS = [
    "faiss", "pinecone", "weaviate", "milvus", "chroma", "qdrant",
    "vector database", "vector search", "embedding search", "pgvector",
    "annoy", "similarity search",
]

RANKING_KEYWORDS = [
    "ranking", "learning to rank", "document ranking", "search relevance",
    "recommendation system", "collaborative filtering", "content-based filtering",
    "bm25", "tf-idf", "query understanding",
]

SEARCH_KEYWORDS = [
    "search engine", "elasticsearch", "solr", "opensearch",
    "information retrieval", "full-text search", "keyword search",
    "inverted index", "query expansion", "search relevance",
]

PROGRAMMING_KEYWORDS = [
    "python", "java", "javascript", "typescript", "go", "golang",
    "rust", "c++", "c#", "scala", "r", "ruby", "php", "swift",
    "kotlin", "perl", "haskell",
]


def _extract_all_skill_names(skills_list) -> list[str]:
    """Extract all skill names from a skills list (vectorized helper)."""
    if isinstance(skills_list, np.ndarray):
        skills_list = skills_list.tolist()
    if not isinstance(skills_list, list):
        return []
    names = []
    for skill in skills_list:
        if isinstance(skill, dict):
            n = str(skill.get("name", "")).lower().strip()
        elif isinstance(skill, str):
            n = skill.lower().strip()
        else:
            continue
        if n:
            names.append(n)
    return names


# Precompiled regex patterns for each skill category (compiled once at import time)
_SKILL_CATEGORIES: dict[str, re.Pattern] = {}
for _cat_name, _keywords in [
    ("ai_skill_count", AI_SKILL_KEYWORDS),
    ("retrieval_skill_count", RETRIEVAL_SKILL_KEYWORDS),
    ("llm_skill_count", LLM_SKILL_KEYWORDS),
    ("vector_db_skill_count", VECTOR_DB_KEYWORDS),
    ("ranking_skill_count", RANKING_KEYWORDS),
    ("search_skill_count", SEARCH_KEYWORDS),
    ("programming_skill_count", PROGRAMMING_KEYWORDS),
]:
    _SKILL_CATEGORIES[_cat_name] = re.compile(
        "|".join(re.escape(kw) for kw in _keywords), re.IGNORECASE
    )


# Precompiled regex for seniority scoring (single pass over titles)
_SENIORITY_RULES: list[tuple[re.Pattern, float]] = [
    (re.compile(r"cto|ceo|cfo|coo|chief"), 1.0),
    (re.compile(r"vice president|\bvp\b"), 0.95),
    (re.compile(r"director|head of"), 0.9),
    (re.compile(r"principal|\bstaff\b"), 0.85),
    (re.compile(r"senior|\bsr[. ]"), 0.75),
    (re.compile(r"\blead\b|tech lead|team lead"), 0.7),
    (re.compile(r"manager|\bmgr\b"), 0.65),
    (re.compile(r"\bmid\b|\bii\b|\b2\b"), 0.5),
    (re.compile(r"junior|\bjr[. ]|intern|trainee|entry"), 0.2),
]


def compute_seniority_score(title: str) -> float:
    """Compute a seniority score from a job title (0-1)."""
    if not isinstance(title, str):
        return 0.3
    t = title.lower()
    for pattern, score in _SENIORITY_RULES:
        if pattern.search(t):
            return score
    return 0.5


def _seniority_score_vectorized(titles: pd.Series) -> pd.Series:
    """Vectorized seniority scoring using numpy select."""
    t = titles.fillna("").str.lower()
    result = pd.Series(0.5, index=titles.index, dtype=float)
    for pattern, score in reversed(_SENIORITY_RULES):
        mask = t.str.contains(pattern, regex=True, na=False)
        result[mask] = score
    return result


def compute_leadership_score(title: str, career_history) -> float:
    """Compute leadership score from title and career history (0-1)."""
    score = 0.0

    # Title-based leadership
    title_score = compute_seniority_score(title)
    if title_score >= 0.65:
        score += 0.4

    # Career history leadership indicators
    if isinstance(career_history, np.ndarray):
        career_history = career_history.tolist()
    if isinstance(career_history, list):
        for role in career_history:
            if isinstance(role, dict):
                role_title = str(role.get("title", "")).lower()
                if any(kw in role_title for kw in ["manager", "director", "lead", "vp", "cto", "head"]):
                    score += 0.15
                    break

    return min(score, 1.0)


def compute_career_progression_score(career_history) -> float:
    """Compute career progression score from career history (0-1)."""
    if isinstance(career_history, np.ndarray):
        career_history = career_history.tolist()
    if not isinstance(career_history, list) or len(career_history) < 2:
        return 0.3  # Limited data

    scores = []
    for role in career_history:
        if isinstance(role, dict):
            title = str(role.get("title", ""))
            scores.append(compute_seniority_score(title))

    if len(scores) < 2:
        return 0.3

    # Check if there's upward progression
    progression = 0.0
    for i in range(1, len(scores)):
        if scores[i] > scores[i - 1]:
            progression += 0.1
        elif scores[i] == scores[i - 1]:
            progression += 0.05

    # Normalize by number of transitions
    max_possible = (len(scores) - 1) * 0.1
    if max_possible > 0:
        progression = progression / max_possible

    return min(progression + 0.3, 1.0)  # Base 0.3 + progression


def compute_startup_experience_score(career_history) -> float:
    """Compute startup experience score (0-1)."""
    if isinstance(career_history, np.ndarray):
        career_history = career_history.tolist()
    if not isinstance(career_history, list):
        return 0.0

    startup_count = 0
    total = 0
    for role in career_history:
        if isinstance(role, dict):
            total += 1
            size = str(role.get("company_size", "")).lower()
            if size in ["1-10", "11-50", "51-200"]:
                startup_count += 1

    if total == 0:
        return 0.0
    return min(startup_count / total, 1.0)


def engineer_candidate_features(df: pd.DataFrame) -> pd.DataFrame:
    """Engineer all candidate features from the normalized DataFrame."""
    print("=" * 60)
    print("CANDIDATE FEATURE ENGINEERING")
    print("=" * 60)

    features = pd.DataFrame()
    features["candidate_id"] = df["candidate_id"]

    # === TECHNICAL FEATURES ===
    print("\n[1/6] Computing technical features...")

    skills = df["skills"]
    # VECTORIZED: Single .apply() pass extracts skill names, then regex counts per category.
    # This replaces 7 separate .apply() calls with 1 pass + vectorized regex.
    skills_text = skills.apply(lambda x: " | ".join(_extract_all_skill_names(x)))
    for col, pattern in _SKILL_CATEGORIES.items():
        features[col] = skills_text.str.count(pattern)
    print(f"  Skill counts computed in single pass ({len(_SKILL_CATEGORIES)} categories)")

    # === EXPERIENCE FEATURES ===
    print("[2/6] Computing experience features...")

    features["years_experience"] = df["profile.years_of_experience"].fillna(0)
    # VECTORIZED: numpy-based seniority scoring (replaces .apply(compute_seniority_score))
    features["seniority_score"] = _seniority_score_vectorized(df["profile.current_title"])
    features["leadership_score"] = df.apply(
        lambda r: compute_leadership_score(r["profile.current_title"], r["career_history"]),
        axis=1
    )
    features["career_progression_score"] = df["career_history"].apply(compute_career_progression_score)
    features["startup_experience_score"] = df["career_history"].apply(compute_startup_experience_score)

    # === BEHAVIOR FEATURES ===
    print("[3/6] Computing behavior features...")

    # VECTORIZED: GitHub activity (replaces .apply() lambda with numpy)
    github_raw = df["redrob_signals.github_activity_score"].fillna(-1)
    features["github_activity_score"] = np.where(github_raw >= 0, github_raw / 100, 0.0)

    # Recruiter engagement (combination of views, saves, search appearances)
    views = df["redrob_signals.profile_views_received_30d"].fillna(0)
    saves = df["redrob_signals.saved_by_recruiters_30d"].fillna(0)
    search = df["redrob_signals.search_appearance_30d"].fillna(0)
    features["recruiter_engagement_score"] = (
        np.clip(views / 100, 0, 1) * 0.4 +
        np.clip(saves / 15, 0, 1) * 0.3 +
        np.clip(search / 200, 0, 1) * 0.3
    )

    # Profile visibility (connections + endorsements + completeness)
    connections = df["redrob_signals.connection_count"].fillna(0)
    endorsements = df["redrob_signals.endorsements_received"].fillna(0)
    completeness = df["redrob_signals.profile_completeness_score"].fillna(0)
    features["profile_visibility_score"] = (
        np.clip(connections / 500, 0, 1) * 0.3 +
        np.clip(endorsements / 50, 0, 1) * 0.3 +
        completeness / 100 * 0.4
    )

    # Interview success
    features["interview_success_score"] = df["redrob_signals.interview_completion_rate"].fillna(0.5)

    # Responsiveness (inverse of response time, plus response rate)
    response_rate = df["redrob_signals.recruiter_response_rate"].fillna(0)
    avg_response_time = df["redrob_signals.avg_response_time_hours"].fillna(200)
    features["responsiveness_score"] = (
        response_rate * 0.6 +
        np.clip(1 - avg_response_time / 200, 0, 1) * 0.4
    )

    # === AVAILABILITY FEATURES ===
    print("[4/6] Computing availability features...")

    features["notice_period_score"] = df["redrob_signals.notice_period_days"].fillna(90)
    # Recent activity: days since last active (lower = more active)
    # We'll use a simple inverse: if active in last 30 days = 1.0
    features["recent_activity_score"] = 1.0  # Placeholder - would need date diff

    open_to_work = df["redrob_signals.open_to_work_flag"].fillna(False)
    features["open_to_work"] = open_to_work.astype(int)

    # === RISK FEATURES ===
    print("[5/6] Computing risk features...")

    # Duplicate penalty (based on candidate_id duplicates)
    id_counts = df["candidate_id"].value_counts()
    features["duplicate_penalty"] = df["candidate_id"].map(
        lambda x: 0.5 if id_counts.get(x, 1) > 1 else 0.0
    )

    # Anomaly penalty (extreme values in key metrics)
    features["anomaly_penalty"] = 0.0  # Placeholder

    # Timeline consistency (based on career history)
    features["timeline_consistency_score"] = 0.7  # Placeholder

    # === COMPOSITE SCORES ===
    print("[6/6] Computing composite scores...")

    # VECTORIZED: All 5 composite scores as pure column math (no .apply(axis=1))
    features["technical_score"] = np.minimum(features["ai_skill_count"] * 2.5, 25) \
        + np.minimum(features["retrieval_skill_count"] * 3.0, 20) \
        + np.minimum(features["llm_skill_count"] * 3.0, 20) \
        + np.minimum(features["vector_db_skill_count"] * 3.3, 10) \
        + np.minimum(features["ranking_skill_count"] * 3.3, 10) \
        + np.minimum(features["search_skill_count"] * 3.3, 10) \
        + np.minimum(features["programming_skill_count"] * 1.0, 5)
    features["technical_score"] = np.minimum(features["technical_score"], 100).round(2)

    features["experience_score"] = np.minimum(features["years_experience"] * 2.5, 25) \
        + features["seniority_score"] * 25 \
        + features["leadership_score"] * 20 \
        + features["career_progression_score"] * 15 \
        + features["startup_experience_score"] * 15
    features["experience_score"] = np.minimum(features["experience_score"], 100).round(2)

    features["behavior_score"] = np.where(features["github_activity_score"] >= 0, \
        np.minimum(features["github_activity_score"] * 0.2, 20), 0) \
        + np.minimum(features["recruiter_engagement_score"] * 25, 25) \
        + np.minimum(features["profile_visibility_score"] * 25, 25) \
        + np.minimum(features["interview_success_score"] * 15, 15) \
        + np.minimum(features["responsiveness_score"] * 15, 15)
    features["behavior_score"] = np.minimum(features["behavior_score"], 100).round(2)

    notice = features["notice_period_score"]
    avail_base = np.select(
        [notice <= 15, notice <= 30, notice <= 60, notice <= 90],
        [40, 35, 25, 15], default=5
    ).astype(float)
    features["availability_score"] = avail_base \
        + np.minimum(features["recent_activity_score"] * 30, 30) \
        + features["open_to_work"] * 30
    features["availability_score"] = np.minimum(features["availability_score"], 100).round(2)

    features["risk_score"] = 100.0 \
        - features["duplicate_penalty"] * 30 \
        - features["anomaly_penalty"] * 30 \
        + features["timeline_consistency_score"] * 40 - 40
    features["risk_score"] = np.clip(features["risk_score"], 0, 100).round(2)

    # Print summary
    print(f"\nGenerated {len(features.columns)} features for {len(features)} candidates")
    print(f"\nComposite score distributions:")
    for col in ["technical_score", "experience_score", "behavior_score",
                "availability_score", "risk_score"]:
        print(f"  {col:25s}: mean={features[col].mean():.1f}, "
              f"std={features[col].std():.1f}, "
              f"min={features[col].min():.1f}, "
              f"max={features[col].max():.1f}")

    return features
