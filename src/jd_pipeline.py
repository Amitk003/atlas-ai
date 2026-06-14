"""JD Intelligence Pipeline - Parse job descriptions into structured hiring requirements."""

import json
import os
import sys
import time

sys.stdout.reconfigure(encoding="utf-8")

from src.config import REPORTS_ANALYSIS_DIR
from src.job.jd_parser import parse_jd_from_file

from src.job.requirement_weights import generate_requirement_weights, format_weights_for_display
from src.candidate.candidate_fit import (
    generate_candidate_fit_profile,
    generate_disqualification_rules,
    format_fit_profile_for_display,
)


def run_jd_pipeline(jd_path: str, output_dir: str = "data_processed"):
    """Run the full JD intelligence pipeline."""
    start = time.time()

    os.makedirs(output_dir, exist_ok=True)
    REPORTS_ANALYSIS_DIR.mkdir(exist_ok=True)

    print("=" * 60)
    print("JOB INTELLIGENCE ENGINE — JD ANALYSIS")
    print("=" * 60)

    # Step 1: Parse the JD
    print("\n[1/4] Parsing job description...")
    reqs = parse_jd_from_file(jd_path)
    print(f"  Title: {reqs.job_title}")
    print(f"  Company: {reqs.company}")
    print(f"  Experience: {reqs.experience_range}")
    print(f"  Must-have skills: {len(reqs.must_have_skills)}")
    print(f"  Nice-to-have skills: {len(reqs.nice_to_have_skills)}")
    print(f"  Disqualifiers: {len(reqs.disqualifiers)}")

    # Step 2: Generate requirement weights
    print("\n[2/4] Computing requirement weights...")
    weights = generate_requirement_weights(reqs)
    print(format_weights_for_display(weights))

    # Step 3: Generate candidate-fit dimensions
    print("\n[3/4] Generating candidate-fit dimensions...")
    fit_profile = generate_candidate_fit_profile(reqs)
    print(format_fit_profile_for_display(fit_profile))

    # Step 4: Generate disqualification rules
    print("\n[4/4] Generating disqualification rules...")
    rules = generate_disqualification_rules(reqs)
    for r in rules:
        print(f"  [{r['rule_id']}] {r['description']} (penalty={r['penalty']})")

    # === Export jd_requirements.json ===
    jd_requirements = {
        "job_title": reqs.job_title,
        "company": reqs.company,
        "location": reqs.location,
        "experience_range": reqs.experience_range,
        "must_have_skills": reqs.must_have_skills,
        "nice_to_have_skills": reqs.nice_to_have_skills,
        "preferred_skills": reqs.preferred_skills,
        "disqualifiers": reqs.disqualifiers,
        "leadership_requirements": reqs.leadership_requirements,
        "startup_requirements": reqs.startup_requirements,
        "domain_requirements": reqs.domain_requirements,
        "requirement_weights": weights,
        "candidate_fit_dimensions": fit_profile,
        "disqualification_rules": rules,
        "culture_signals": reqs.culture_signals,
        "key_activities": reqs.key_activities,
        "role_summary": reqs.role_summary,
    }

    jd_json_path = os.path.join(output_dir, "jd_requirements.json")
    with open(jd_json_path, "w", encoding="utf-8") as f:
        json.dump(jd_requirements, f, indent=2, default=str, ensure_ascii=False)
    print(f"\nExported: {jd_json_path}")

    # === Export jd_analysis.md ===
    md_path = str(REPORTS_ANALYSIS_DIR / "jd_analysis.md")
    _write_jd_analysis_md(md_path, reqs, weights, fit_profile, rules, time.time() - start)
    print(f"Exported: {md_path}")

    elapsed = time.time() - start
    print(f"\nJD Intelligence Pipeline completed in {elapsed:.1f}s")
    return jd_requirements


def _write_jd_analysis_md(
    filepath: str,
    reqs,
    weights: dict,
    fit_profile: dict,
    rules: list,
    elapsed: float,
):
    """Write a comprehensive markdown analysis of the JD."""
    lines = []
    lines.append("# JD Analysis Report")
    lines.append(f"\n**Generated:** {time.strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"**Processing time:** {elapsed:.1f}s\n")

    # Header
    lines.append("## Job Overview\n")
    lines.append(f"| Field | Value |")
    lines.append(f"|-------|-------|")
    lines.append(f"| **Title** | {reqs.job_title} |")
    lines.append(f"| **Company** | {reqs.company} |")
    lines.append(f"| **Location** | {reqs.location} |")
    exp = reqs.experience_range
    lines.append(f"| **Experience** | {exp.get('min_years', '?')}-{exp.get('max_years', '?')} years {'(flexible)' if exp.get('flexible') else ''} |")
    lines.append(f"| **Notice period** | <= {exp.get('preferred_notice_days', 30)} days preferred |")

    # Must-have skills
    lines.append("\n## Must-Have Skills\n")
    if reqs.must_have_skills:
        for skill in reqs.must_have_skills:
            lines.append(f"- {skill}")
    else:
        lines.append("_No specific skills extracted._")

    # Nice-to-have skills
    lines.append("\n## Nice-to-Have Skills\n")
    if reqs.nice_to_have_skills:
        for skill in reqs.nice_to_have_skills:
            lines.append(f"- {skill}")
    else:
        lines.append("_No specific skills extracted._")

    # Disqualifiers
    lines.append("\n## Explicit Disqualifiers\n")
    if reqs.disqualifiers:
        for d in reqs.disqualifiers:
            lines.append(f"1. {d}")
    else:
        lines.append("_None extracted._")

    # Requirement weights
    lines.append("\n## Requirement Weights\n")
    lines.append("| Category | Weight |")
    lines.append("|----------|--------|")
    sorted_weights = sorted(weights.items(), key=lambda x: -x[1])
    for cat, w in sorted_weights:
        bar = "█" * int(w * 20) + "░" * (20 - int(w * 20))
        lines.append(f"| **{cat}** | {bar} {w:.2f} |")

    # Candidate-fit dimensions
    lines.append("\n## Candidate-Fit Target Profile\n")
    lines.append("| Dimension | Target | Description |")
    lines.append("|-----------|--------|-------------|")
    dim_descriptions = {
        "technical_depth": "Overall ML/systems sophistication",
        "retrieval_expertise": "Deep in retrieval/embeddings/search",
        "llm_expertise": "LLM/fine-tuning depth",
        "startup_readiness": "Scrappy, ship-fast mentality",
        "leadership": "Mentoring/team-building",
        "domain_fit": "HR-tech/marketplace knowledge",
        "evaluation_rigor": "Metrics/eval frameworks",
        "availability": "Notice period / availability",
    }
    for dim, desc in dim_descriptions.items():
        if dim in fit_profile:
            val = fit_profile[dim]
            bar = "█" * int(val * 20) + "░" * (20 - int(val * 20))
            lines.append(f"| **{dim}** | {bar} {val:.3f} | {desc} |")

    lines.append(f"\n**Experience band:** {fit_profile.get('experience_min_years', '?')}-{fit_profile.get('experience_max_years', '?')} years")
    lines.append(f"**Flexibility:** {'Yes — will consider outside the band' if fit_profile.get('experience_flexible') else 'Strict range'}")

    # Disqualification rules
    lines.append("\n## Disqualification Rules\n")
    lines.append("| Rule | Description | Dimension | Threshold | Penalty |")
    lines.append("|------|-------------|-----------|-----------|---------|")
    for r in rules:
        lines.append(
            f"| `{r['rule_id']}` | {r['description']} | {r['dimension']} | "
            f"{r['operator']} {r['threshold']} | {r['penalty']:.1f} |"
        )

    # Role summary
    if reqs.role_summary:
        lines.append("\n## Role Summary\n")
        lines.append(f"> {reqs.role_summary}")

    # Key activities
    if reqs.key_activities:
        lines.append("\n## First 90 Days\n")
        for i, activity in enumerate(reqs.key_activities, 1):
            lines.append(f"{i}. {activity}")

    # Culture signals
    if reqs.culture_signals:
        lines.append("\n## Culture Signals\n")
        for sig in reqs.culture_signals:
            lines.append(f"- {sig}")

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    jd_path = sys.argv[1] if len(sys.argv) > 1 else "jd_full.txt"
    run_jd_pipeline(jd_path)
