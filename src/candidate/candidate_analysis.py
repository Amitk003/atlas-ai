"""Candidate intelligence analysis - experience, titles, education, etc."""

import pandas as pd
import numpy as np
from collections import Counter
from typing import Any

from src.config import REPORTS_DIR


def detect_columns(df: pd.DataFrame) -> dict[str, str | None]:
    """Auto-detect key column names from the DataFrame."""
    col_map = {
        "title": None,
        "company": None,
        "education": None,
        "degree": None,
        "school": None,
        "skills": None,
        "certifications": None,
        "languages": None,
        "experience_years": None,
        "location": None,
        "industry": None,
    }

    col_lower = {c.lower(): c for c in df.columns}

    # Title detection
    for pattern in ["title", "job_title", "position", "current_title", "role"]:
        if pattern in col_lower:
            col_map["title"] = col_lower[pattern]
            break

    # Company detection
    for pattern in ["company", "organization", "employer", "current_company", "org"]:
        if pattern in col_lower:
            col_map["company"] = col_lower[pattern]
            break

    # Education detection
    for pattern in ["education", "education_level", "degree_level", "tier"]:
        if pattern in col_lower:
            col_map["education"] = col_lower[pattern]
            break

    # Degree detection
    for pattern in ["degree", "degree_name", "highest_degree"]:
        if pattern in col_lower:
            col_map["degree"] = col_lower[pattern]
            break

    # School detection
    for pattern in ["school", "university", "institution", "school_name"]:
        if pattern in col_lower:
            col_map["school"] = col_lower[pattern]
            break

    # Skills detection
    for pattern in ["skills", "skill", "abilities", "competencies", "tags"]:
        if pattern in col_lower:
            col_map["skills"] = col_lower[pattern]
            break

    # Certifications detection
    for pattern in ["certifications", "certification", "certs", "licenses", "credentials"]:
        if pattern in col_lower:
            col_map["certifications"] = col_lower[pattern]
            break

    # Languages detection
    for pattern in ["languages", "language", "spoken_languages", "language_skills"]:
        if pattern in col_lower:
            col_map["languages"] = col_lower[pattern]
            break

    # Experience years detection
    for pattern in ["years_experience", "experience", "yoe", "total_experience", "years"]:
        if pattern in col_lower:
            col_map["experience_years"] = col_lower[pattern]
            break

    # Location detection
    for pattern in ["location", "city", "region", "country", "address"]:
        if pattern in col_lower:
            col_map["location"] = col_lower[pattern]
            break

    # Industry detection
    for pattern in ["industry", "sector", "field"]:
        if pattern in col_lower:
            col_map["industry"] = col_lower[pattern]
            break

    return col_map


def analyze_experience(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Analyze years of experience distribution."""
    results = {"available": False}

    exp_col = col_map.get("experience_years")
    if exp_col and exp_col in df.columns:
        results["available"] = True
        series = pd.to_numeric(df[exp_col], errors="coerce").dropna()
        results["stats"] = {
            "count": len(series),
            "mean": round(series.mean(), 1),
            "median": round(series.median(), 1),
            "std": round(series.std(), 1),
            "min": round(series.min(), 1),
            "max": round(series.max(), 1),
            "percentiles": {
                "p25": round(series.quantile(0.25), 1),
                "p50": round(series.quantile(0.50), 1),
                "p75": round(series.quantile(0.75), 1),
                "p90": round(series.quantile(0.90), 1),
                "p95": round(series.quantile(0.95), 1),
            }
        }
        # Distribution buckets
        bins = [0, 2, 5, 10, 15, 20, 30, 50, 100]
        labels = ["0-2", "3-5", "6-10", "11-15", "16-20", "21-30", "31-50", "50+"]
        series_binned = pd.cut(series, bins=bins, labels=labels, right=True)
        dist = series_binned.value_counts().sort_index()
        results["distribution"] = dist.to_dict()

    return results


def analyze_titles(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Analyze current job titles."""
    results = {"available": False}

    title_col = col_map.get("title")
    if title_col and title_col in df.columns:
        results["available"] = True
        titles = df[title_col].dropna().astype(str)
        results["total_unique"] = titles.nunique()
        top_titles = titles.value_counts().head(50)
        results["top_titles"] = top_titles.to_dict()

        # Normalize common titles
        normalized = titles.str.lower().str.strip()
        title_groups = Counter()
        title_aliases = {
            "software engineer": ["software engineer", "software developer", "swe", "sr software engineer"],
            "data scientist": ["data scientist", "sr data scientist", "senior data scientist", "lead data scientist"],
            "data engineer": ["data engineer", "sr data engineer", "senior data engineer"],
            "ml engineer": ["ml engineer", "machine learning engineer", "mlops engineer"],
            "product manager": ["product manager", "pm", "senior product manager", "group product manager"],
            "engineering manager": ["engineering manager", "director of engineering", "vp engineering"],
            "devops": ["devops engineer", "devops", "sre", "site reliability engineer"],
        }
        for group, aliases in title_aliases.items():
            count = sum(normalized.str.contains(alias, na=False).sum() for alias in aliases)
            if count > 0:
                title_groups[group] = count

        results["title_groups"] = dict(title_groups.most_common(20))

    return results


def analyze_companies(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Analyze company distributions."""
    results = {"available": False}

    company_col = col_map.get("company")
    if company_col and company_col in df.columns:
        results["available"] = True
        companies = df[company_col].dropna().astype(str)
        results["total_unique"] = companies.nunique()
        top_companies = companies.value_counts().head(50)
        results["top_companies"] = top_companies.to_dict()

        # Company size tiers
        company_counts = companies.value_counts()
        tiers = {
            "large_presence_50plus": int((company_counts >= 50).sum()),
            "medium_presence_10_to_49": int(((company_counts >= 10) & (company_counts < 50)).sum()),
            "small_presence_2_to_9": int(((company_counts >= 2) & (company_counts < 10)).sum()),
            "single_candidate": int((company_counts == 1).sum()),
        }
        results["company_tiers"] = tiers

    return results


def analyze_education(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Analyze education levels and institutions."""
    results = {"available": False}

    education_col = col_map.get("education")
    degree_col = col_map.get("degree")
    school_col = col_map.get("school")

    # Education level
    if education_col and education_col in df.columns:
        results["available"] = True
        edu = df[education_col].dropna().astype(str)
        results["education_levels"] = edu.value_counts().head(20).to_dict()

    # Degree types
    if degree_col and degree_col in df.columns:
        results["available"] = True
        degrees = df[degree_col].dropna().astype(str)
        results["degree_types"] = degrees.value_counts().head(20).to_dict()

    # Schools
    if school_col and school_col in df.columns:
        results["available"] = True
        schools = df[school_col].dropna().astype(str)
        results["total_unique_schools"] = schools.nunique()
        results["top_schools"] = schools.value_counts().head(30).to_dict()

    return results


def analyze_certifications(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Analyze certifications."""
    results = {"available": False}

    cert_col = col_map.get("certifications")
    if cert_col and cert_col in df.columns:
        results["available"] = True
        certs = df[cert_col].dropna()

        # Handle list-type columns
        all_certs = []
        for val in certs:
            if isinstance(val, list):
                all_certs.extend(val)
            elif isinstance(val, str):
                all_certs.append(val)

        if all_certs:
            cert_series = pd.Series(all_certs).astype(str)
            results["total_unique"] = cert_series.nunique()
            results["top_certifications"] = cert_series.value_counts().head(30).to_dict()

    return results


def analyze_languages(df: pd.DataFrame, col_map: dict) -> dict[str, Any]:
    """Analyze spoken languages."""
    results = {"available": False}

    lang_col = col_map.get("languages")
    if lang_col and lang_col in df.columns:
        results["available"] = True
        langs = df[lang_col].dropna()

        # Handle list-type columns
        all_langs = []
        for val in langs:
            if isinstance(val, list):
                all_langs.extend(val)
            elif isinstance(val, str):
                all_langs.append(val)

        if all_langs:
            lang_series = pd.Series(all_langs).astype(str)
            results["total_unique"] = lang_series.nunique()
            results["languages"] = lang_series.value_counts().head(20).to_dict()

    return results


def run_candidate_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Run complete candidate intelligence analysis."""
    print("=" * 60)
    print("CANDIDATE INTELLIGENCE ANALYSIS")
    print("=" * 60)

    col_map = detect_columns(df)
    print(f"\nDetected columns: {col_map}")

    # Run all analyses
    print("\nAnalyzing experience...")
    experience = analyze_experience(df, col_map)
    if experience["available"]:
        stats = experience.get("stats", {})
        print(f"  Mean: {stats.get('mean', 'N/A')} years")
        print(f"  Median: {stats.get('median', 'N/A')} years")
        print(f"  Range: {stats.get('min', 'N/A')} - {stats.get('max', 'N/A')} years")

    print("\nAnalyzing titles...")
    titles = analyze_titles(df, col_map)
    if titles["available"]:
        print(f"  Total unique titles: {titles.get('total_unique', 'N/A')}")

    print("\nAnalyzing companies...")
    companies = analyze_companies(df, col_map)
    if companies["available"]:
        print(f"  Total unique companies: {companies.get('total_unique', 'N/A')}")

    print("\nAnalyzing education...")
    education = analyze_education(df, col_map)

    print("\nAnalyzing certifications...")
    certifications = analyze_certifications(df, col_map)

    print("\nAnalyzing languages...")
    languages = analyze_languages(df, col_map)

    return {
        "column_map": col_map,
        "experience": experience,
        "titles": titles,
        "companies": companies,
        "education": education,
        "certifications": certifications,
        "languages": languages,
    }
