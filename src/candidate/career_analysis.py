"""Career analysis - titles, progression, companies, industries."""

import pandas as pd
import numpy as np
from collections import Counter
from typing import Any

from src.config import REPORTS_DIR, REPORTS_ANALYSIS_DIR


def analyze_title_distribution(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Analyze job title distribution."""
    results = {"available": False}

    title_col = col_map.get("title")
    if not title_col or title_col not in df.columns:
        return results

    results["available"] = True
    titles = df[title_col].dropna().astype(str)

    # Normalize titles for grouping
    normalized = titles.str.lower().str.strip()

    # Common title patterns
    seniority_patterns = {
        "junior": ["junior", "jr", "entry level", "entry-level", "associate"],
        "mid-level": ["mid-level", "mid level", ""],
        "senior": ["senior", "sr", "lead", "principal", "staff"],
        "director": ["director", "head of"],
        "vp": ["vice president", "vp"],
        "c-level": ["cto", "ceo", "cfo", "coo", "chief"],
        "manager": ["manager", "mgr"],
    }

    seniority_dist = Counter()
    for title_norm in normalized:
        for level, patterns in seniority_patterns.items():
            if any(p in title_norm for p in patterns if p):
                seniority_dist[level] += 1
                break
        else:
            seniority_dist["unclassified"] += 1

    results["seniority_distribution"] = dict(seniority_dist.most_common())

    # Role families
    role_families = {
        "Engineering": ["engineer", "developer", "swe", "software"],
        "Data/ML": ["data", "machine learning", "ml", "ai", "analytics"],
        "Product": ["product manager", "product owner", "pm"],
        "Design": ["design", "ux", "ui", "graphic"],
        "DevOps/SRE": ["devops", "sre", "infrastructure", "platform"],
        "Management": ["manager", "director", "vp", "lead", "head"],
        "Research": ["researcher", "research scientist", "scientist"],
        "Marketing": ["marketing", "growth", "seo", "content"],
        "Sales": ["sales", "business development", "account executive"],
    }

    family_dist = Counter()
    for title_norm in normalized:
        matched = False
        for family, patterns in role_families.items():
            if any(p in title_norm for p in patterns):
                family_dist[family] += 1
                matched = True
                break
        if not matched:
            family_dist["Other"] += 1

    results["role_family_distribution"] = dict(family_dist.most_common())

    # Title frequency
    results["top_titles"] = titles.value_counts().head(100).to_dict()

    # Save title distribution
    title_df = pd.DataFrame({
        "title": titles.value_counts().index,
        "count": titles.value_counts().values,
        "pct": (titles.value_counts().values / len(titles) * 100).round(2),
    })
    title_df.to_csv(REPORTS_ANALYSIS_DIR / "title_distribution.csv", index=False)

    print(f"  Top titles:")
    for title, count in list(results["top_titles"].items())[:10]:
        print(f"    {title}: {count}")

    print(f"\n  Seniority distribution:")
    for level, count in seniority_dist.most_common():
        print(f"    {level}: {count}")

    print(f"\n  Role family distribution:")
    for family, count in family_dist.most_common():
        print(f"    {family}: {count}")

    return results


def analyze_company_distribution(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Analyze company and industry distributions."""
    results = {"available": False}

    company_col = col_map.get("company")
    if not company_col or company_col not in df.columns:
        return results

    results["available"] = True
    companies = df[company_col].dropna().astype(str)

    results["total_unique_companies"] = companies.nunique()
    results["top_companies"] = companies.value_counts().head(50).to_dict()

    # Company concentration
    company_counts = companies.value_counts()
    results["concentration"] = {
        "top_10_companies_pct": round(company_counts.head(10).sum() / len(companies) * 100, 1),
        "top_25_companies_pct": round(company_counts.head(25).sum() / len(companies) * 100, 1),
        "top_50_companies_pct": round(company_counts.head(50).sum() / len(companies) * 100, 1),
        "single_company_candidates": int((company_counts == 1).sum()),
    }

    print(f"  Total unique companies: {results['total_unique_companies']}")
    print(f"  Top 10 companies: {results['concentration']['top_10_companies_pct']}% of candidates")

    return results


def analyze_industry_distribution(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Analyze industry distributions."""
    results = {"available": False}

    industry_col = col_map.get("industry")
    if not industry_col or industry_col not in df.columns:
        return results

    results["available"] = True
    industries = df[industry_col].dropna().astype(str)

    results["total_unique_industries"] = industries.nunique()
    results["industry_distribution"] = industries.value_counts().head(30).to_dict()

    print(f"  Total unique industries: {results['total_unique_industries']}")
    print(f"  Top industries:")
    for industry, count in list(results["industry_distribution"].items())[:10]:
        print(f"    {industry}: {count}")

    return results


def analyze_career_progression(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Analyze career progression patterns from experience data."""
    results = {"available": False}

    # Look for experience-related columns
    exp_cols = [c for c in df.columns if any(kw in c.lower() for kw in ["experience", "work_history", "positions", "career"])]

    if not exp_cols:
        print("  No experience history columns detected for progression analysis.")
        return results

    results["available"] = True
    results["experience_columns"] = exp_cols

    # Analyze experience history if available
    for col in exp_cols[:3]:  # Limit to first 3
        sample = df[col].dropna().head(100)
        if not sample.empty:
            # Check if it's list-type
            if isinstance(sample.iloc[0], list):
                results[f"{col}_sample"] = str(sample.iloc[0][:3])
            elif isinstance(sample.iloc[0], dict):
                results[f"{col}_sample"] = str(sample.iloc[0])

    return results


def run_career_analysis(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Run complete career analysis."""
    print("=" * 60)
    print("CAREER ANALYSIS")
    print("=" * 60)

    print("\nAnalyzing title distribution...")
    titles = analyze_title_distribution(df, col_map)

    print("\nAnalyzing company distribution...")
    companies = analyze_company_distribution(df, col_map)

    print("\nAnalyzing industry distribution...")
    industries = analyze_industry_distribution(df, col_map)

    print("\nAnalyzing career progression...")
    progression = analyze_career_progression(df, col_map)

    return {
        "titles": titles,
        "companies": companies,
        "industries": industries,
        "progression": progression,
    }
