"""Narrative Builder - Generate recruiter-style candidate summaries."""

import pandas as pd
import numpy as np


# Title templates by seniority level
TITLE_TEMPLATES = {
    1.0: "C-level executive",
    0.95: "VP-level leader",
    0.9: "Director",
    0.85: "Principal/Staff engineer",
    0.75: "Senior engineer",
    0.7: "Lead engineer",
    0.65: "Engineering manager",
    0.5: "Mid-level engineer",
    0.3: "Early-career professional",
    0.2: "Junior engineer",
}


def build_candidate_narrative(
    row: pd.Series,
    skills_list: list,
    jd_requirements: dict,
) -> str:
    """Build a concise recruiter-style narrative for a single candidate.

    Args:
        row: Candidate features + profile data (merged row).
        skills_list: List of skill dicts/names from the raw data.
        jd_requirements: JD requirements for context.

    Returns:
        A 2-4 sentence narrative summary.
    """
    parts = []

    # 1. Title + experience
    title = _safe_str(row.get("profile.current_title", ""))
    years = row.get("profile.years_of_experience", 0)
    seniority = row.get("seniority_score", 0.5)

    title_desc = _seniority_to_title(seniority)
    if title:
        parts.append(f"{title_desc} ({title})")
    elif years > 0:
        parts.append(f"{title_desc} with {years:.0f} years of experience")
    else:
        parts.append(f"{title_desc}")

    # 2. Skill highlights
    skill_highlights = _extract_skill_highlights(skills_list, jd_requirements)
    if skill_highlights:
        parts.append(f"with expertise in {', '.join(skill_highlights[:3])}")

    # 3. Experience signals
    exp_signals = []
    if row.get("startup_experience_score", 0) >= 0.5:
        exp_signals.append("startup experience")
    if row.get("leadership_score", 0) >= 0.5:
        exp_signals.append("leadership background")
    if row.get("career_progression_score", 0) >= 0.7:
        exp_signals.append("strong career progression")
    if exp_signals:
        parts.append(f"Demonstrates {' and '.join(exp_signals)}")

    # 4. Behavioral signals
    behavior_signals = []
    if row.get("recruiter_engagement_score", 0) >= 0.5:
        behavior_signals.append("high recruiter engagement")
    if row.get("profile_visibility_score", 0) >= 0.5:
        behavior_signals.append("strong profile visibility")
    if row.get("github_activity_score", 0) >= 0.3:
        behavior_signals.append("active GitHub presence")
    if behavior_signals:
        parts.append(f"with {' and '.join(behavior_signals)}")

    # 5. Technical depth
    tech_score = row.get("technical_score", 0)
    if tech_score >= 40:
        parts.append(f"Technical score: {tech_score:.0f}/100")
    elif tech_score >= 20:
        parts.append(f"Solid technical foundation (score: {tech_score:.0f}/100)")

    narrative = ". ".join(parts)
    if not narrative:
        narrative = f"Candidate with {years:.0f} years of experience"

    # Ensure proper sentence ending
    if not narrative.endswith("."):
        narrative += "."

    return narrative


def _seniority_to_title(seniority: float) -> str:
    """Convert a seniority score to a human-readable title."""
    best_match = "Professional"
    best_diff = 999
    for score, title in TITLE_TEMPLATES.items():
        diff = abs(seniority - score)
        if diff < best_diff:
            best_diff = diff
            best_match = title
    return best_match


def _extract_skill_highlights(skills_list, jd_requirements: dict) -> list[str]:
    """Extract the most relevant skills from a candidate's skill list."""
    if isinstance(skills_list, np.ndarray):
        skills_list = skills_list.tolist()
    if not isinstance(skills_list, list):
        return []

    # Get JD must-have and nice-to-have keywords for relevance
    must_have_text = " ".join(jd_requirements.get("must_have_skills", [])).lower()
    nice_have_text = " ".join(jd_requirements.get("nice_to_have_skills", [])).lower()

    skill_names = []
    for skill in skills_list:
        if isinstance(skill, dict):
            name = str(skill.get("name", "")).strip()
        elif isinstance(skill, str):
            name = skill.strip()
        else:
            continue
        if name:
            skill_names.append(name)

    # Score each skill by relevance to JD
    scored = []
    for name in skill_names:
        name_lower = name.lower()
        score = 0
        if name_lower in must_have_text or any(w in name_lower for w in must_have_text.split()):
            score += 3
        if name_lower in nice_have_text or any(w in name_lower for w in nice_have_text.split()):
            score += 1
        scored.append((name, score))

    # Sort by relevance, then return top skills
    scored.sort(key=lambda x: -x[1])
    return [name for name, _ in scored[:5]]


def build_narratives_batch(
    rankings: pd.DataFrame,
    raw_candidates: pd.DataFrame,
    features: pd.DataFrame,
    jd_requirements: dict,
) -> pd.DataFrame:
    """Build narratives for all candidates in batch.

    Returns DataFrame with candidate_id and candidate_summary columns.
    """
    print("  Building candidate narratives...")

    # Build a single merged DataFrame on candidate_id
    profile_cols = ["candidate_id", "profile.current_title", "profile.years_of_experience",
                    "profile.location", "skills"]
    feat_cols = ["candidate_id", "seniority_score", "leadership_score",
                 "startup_experience_score", "career_progression_score",
                 "recruiter_engagement_score", "profile_visibility_score",
                 "github_activity_score", "technical_score", "behavior_score"]

    merged = rankings[["candidate_id", "atlas_score", "rank"]].copy()
    merged = merged.merge(
        raw_candidates[[c for c in profile_cols if c in raw_candidates.columns]],
        on="candidate_id", how="left",
    )
    merged = merged.merge(
        features[[c for c in feat_cols if c in features.columns]],
        on="candidate_id", how="left",
    )
    merged = merged.reset_index(drop=True)

    narratives = []
    for i, row in merged.iterrows():
        if i > 0 and i % 20000 == 0:
            print(f"    Built {i:,} narratives...")

        skills = row.get("skills", [])
        if isinstance(skills, np.ndarray):
            skills = skills.tolist()
        elif not isinstance(skills, list):
            skills = []

        narrative = build_candidate_narrative(row, skills, jd_requirements)
        narratives.append(narrative)

    result = pd.DataFrame({
        "candidate_id": merged["candidate_id"].values,
        "candidate_summary": narratives,
    })

    print(f"  Built {len(narratives)} narratives")
    return result


def _safe_str(val) -> str:
    """Safely convert a value to string."""
    if pd.isna(val):
        return ""
    return str(val).strip()


if __name__ == "__main__":
    # Quick test with top candidate
    import json

    rankings = pd.read_parquet("data_processed/candidate_rankings.parquet")
    raw = pd.read_parquet("data_processed/normalized_candidates.parquet")
    features = pd.read_parquet("data_processed/candidate_features.parquet")

    with open("data_processed/jd_requirements.json", "r", encoding="utf-8") as f:
        jd = json.load(f)

    top = rankings.sort_values("atlas_score", ascending=False).head(3)
    for _, row in top.iterrows():
        cid = row["candidate_id"]
        profile = raw[raw["candidate_id"] == cid]
        if len(profile) == 0:
            continue
        p = profile.iloc[0]
        skills = p.get("skills", [])
        if isinstance(skills, np.ndarray):
            skills = skills.tolist()
        feat_row = features[features["candidate_id"] == cid].iloc[0]
        merged = {**row.to_dict(), **p.to_dict(), **feat_row.to_dict()}
        print(f"\n{cid} (Atlas: {row['atlas_score']:.1f}):")
        print(f"  {build_candidate_narrative(merged, skills, jd)}")
