"""Skills analysis - frequency distribution and categorization."""

import pandas as pd
import numpy as np
from collections import Counter
from typing import Any

from src.config import REPORTS_DIR, REPORTS_ANALYSIS_DIR, AI_ML_KEYWORDS, RETRIEVAL_SEARCH_KEYWORDS, LLM_KEYWORDS


def extract_skills_from_column(series: pd.Series) -> list[str]:
    """Extract all skills from a column that may contain lists or strings."""
    all_skills = []
    for val in series.dropna():
        if isinstance(val, list):
            all_skills.extend([str(s).strip() for s in val if s])
        elif isinstance(val, str):
            # Could be comma-separated or single
            parts = [s.strip() for s in val.split(",")]
            all_skills.extend([s for s in parts if s])
        elif isinstance(val, dict):
            all_skills.extend([str(v).strip() for v in val.values() if v])
    return all_skills


def categorize_skill(skill: str) -> list[str]:
    """Categorize a skill into predefined categories."""
    skill_lower = skill.lower().strip()
    categories = []

    for kw in AI_ML_KEYWORDS:
        if kw in skill_lower or skill_lower in kw:
            categories.append("AI/ML")
            break

    for kw in RETRIEVAL_SEARCH_KEYWORDS:
        if kw in skill_lower or skill_lower in kw:
            categories.append("Retrieval/Search")
            break

    for kw in LLM_KEYWORDS:
        if kw in skill_lower or skill_lower in kw:
            categories.append("LLM")
            break

    # Programming languages
    programming = ["python", "java", "javascript", "typescript", "go", "golang",
                   "rust", "c++", "c#", "scala", "r", "ruby", "php", "swift",
                   "kotlin", "perl", "haskell", "clojure", "elixir"]
    if skill_lower in programming:
        categories.append("Programming")

    # Frameworks/Libraries
    frameworks = ["react", "vue", "angular", "django", "flask", "fastapi", "spring",
                  "rails", "laravel", "nextjs", "node.js", "express"]
    if skill_lower in frameworks or skill_lower.replace(" ", "") in [f.replace(".", "") for f in frameworks]:
        categories.append("Framework")

    # Cloud/Infrastructure
    cloud = ["aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
             "terraform", "ansible", "jenkins", "ci/cd", "github actions"]
    if skill_lower in cloud:
        categories.append("Cloud/Infrastructure")

    # Databases
    databases = ["postgresql", "postgres", "mysql", "mongodb", "redis", "elasticsearch",
                 "cassandra", "dynamodb", "neo4j", "sql", "nosql", "sqlite"]
    if skill_lower in databases:
        categories.append("Database")

    if not categories:
        categories.append("General/Other")

    return categories


def find_skill_matches(skill: str, keyword_list: list[str]) -> bool:
    """Check if a skill matches any keyword in the list."""
    skill_lower = skill.lower().strip()
    for kw in keyword_list:
        if kw in skill_lower or skill_lower in kw:
            return True
    return False


def run_skills_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Run complete skills analysis."""
    print("=" * 60)
    print("SKILLS ANALYSIS")
    print("=" * 60)

    # Find skills columns
    skill_cols = [c for c in df.columns if any(kw in c.lower() for kw in ["skill", "tag", "ability", "competenc"])]

    if not skill_cols:
        # Try to find list-typed columns that might be skills
        for col in df.columns:
            sample = df[col].dropna().head(10)
            if not sample.empty and isinstance(sample.iloc[0], list):
                skill_cols.append(col)

    if not skill_cols:
        print("No skill columns detected!")
        return {"available": False}

    print(f"\nSkill columns detected: {skill_cols}")

    all_skills = []
    for col in skill_cols:
        skills = extract_skills_from_column(df[col])
        all_skills.extend(skills)
        print(f"  {col}: {len(skills)} skills extracted")

    if not all_skills:
        print("No skills found!")
        return {"available": False}

    skill_series = pd.Series(all_skills).str.strip().str.lower()
    skill_counts = skill_series.value_counts()

    print(f"\nTotal skill mentions: {len(all_skills)}")
    print(f"Unique skills: {len(skill_counts)}")

    # Top 100 skills
    top_100 = skill_counts.head(100)
    print(f"\nTop 20 skills:")
    for skill, count in top_100.head(20).items():
        print(f"  {skill}: {count}")

    # Save skill distribution
    skill_dist_df = pd.DataFrame({
        "skill": skill_counts.index,
        "count": skill_counts.values,
        "pct": (skill_counts.values / len(all_skills) * 100).round(2),
    })
    skill_dist_df.to_csv(REPORTS_ANALYSIS_DIR / "skill_distribution.csv", index=False)

    # Categorize skills
    print("\nCategorizing skills...")
    categorized = Counter()
    ai_ml_skills = Counter()
    retrieval_skills = Counter()
    llm_skills = Counter()

    for skill in skill_counts.index:
        categories = categorize_skill(skill)
        for cat in categories:
            categorized[cat] += skill_counts[skill]

        if find_skill_matches(skill, AI_ML_KEYWORDS):
            ai_ml_skills[skill] = skill_counts[skill]
        if find_skill_matches(skill, RETRIEVAL_SEARCH_KEYWORDS):
            retrieval_skills[skill] = skill_counts[skill]
        if find_skill_matches(skill, LLM_KEYWORDS):
            llm_skills[skill] = skill_counts[skill]

    print(f"\nCategory distribution:")
    for cat, count in categorized.most_common():
        print(f"  {cat}: {count}")

    print(f"\nAI/ML skills: {len(ai_ml_skills)}")
    for skill, count in ai_ml_skills.most_common(10):
        print(f"  {skill}: {count}")

    print(f"\nRetrieval/Search skills: {len(retrieval_skills)}")
    for skill, count in retrieval_skills.most_common(10):
        print(f"  {skill}: {count}")

    print(f"\nLLM skills: {len(llm_skills)}")
    for skill, count in llm_skills.most_common(10):
        print(f"  {skill}: {count}")

    return {
        "available": True,
        "skill_columns": skill_cols,
        "total_mentions": len(all_skills),
        "unique_skills": len(skill_counts),
        "top_100_skills": top_100.to_dict(),
        "skill_distribution": skill_dist_df,
        "categories": dict(categorized),
        "ai_ml_skills": dict(ai_ml_skills.most_common(50)),
        "retrieval_skills": dict(retrieval_skills.most_common(50)),
        "llm_skills": dict(llm_skills.most_common(50)),
    }
