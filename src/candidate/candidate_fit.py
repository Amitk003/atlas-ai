"""Candidate-Fit Dimensions Generator - Create target profile dimensions from JD requirements."""

from typing import Any
from src.job.jd_parser import JDRequirements
from src.job.requirement_weights import generate_requirement_weights


def generate_candidate_fit_profile(reqs: JDRequirements) -> dict[str, Any]:
    """Generate target candidate-fit dimensions from parsed JD requirements.

    Returns a dict with dimension names -> target values (0-1 scale).

    Dimensions:
    - technical_depth: Overall technical sophistication required
    - retrieval_expertise: How deep in retrieval/search/embeddings the role needs
    - llm_expertise: LLM/fine-tuning depth needed
    - startup_readiness: How much startup hustle is needed
    - leadership: Leadership/mentoring expectations
    - experience_band: Seniority level target
    - domain_fit: HR-tech/marketplace domain knowledge needed
    - availability: Notice period / availability expectations
    """
    weights = generate_requirement_weights(reqs)
    dimensions = {}

    # --- Technical Depth ---
    # High if role requires deep ML + evaluation + distributed systems
    tech_categories = [
        "machine_learning", "embeddings", "ranking", "evaluation",
        "distributed_systems", "programming",
    ]
    tech_weight_sum = sum(weights.get(c, 0) for c in tech_categories)
    dimensions["technical_depth"] = round(min(tech_weight_sum / len(tech_categories), 1.0), 3)

    # --- Retrieval Expertise ---
    # Specific to retrieval + vector_database + embeddings
    retrieval_categories = ["retrieval", "vector_database", "embeddings"]
    ret_weight_sum = sum(weights.get(c, 0) for c in retrieval_categories)
    dimensions["retrieval_expertise"] = round(min(ret_weight_sum / len(retrieval_categories), 1.0), 3)

    # --- LLM Expertise ---
    llm_categories = ["llm", "fine_tuning"]
    llm_weight_sum = sum(weights.get(c, 0) for c in llm_categories)
    dimensions["llm_expertise"] = round(min(llm_weight_sum / len(llm_categories), 1.0), 3)

    # --- Startup Readiness ---
    dimensions["startup_readiness"] = round(weights.get("startup", 0), 3)

    # --- Leadership ---
    dimensions["leadership"] = round(weights.get("leadership", 0), 3)

    # --- Experience Band ---
    exp = reqs.experience_range
    min_yrs = exp.get("min_years") or 5
    max_yrs = exp.get("max_years") or 9
    # Normalize: 0=entry, 0.5=mid, 1.0=staff+
    avg_years = (min_yrs + max_yrs) / 2
    dimensions["experience_band"] = round(min(avg_years / 15, 1.0), 3)
    dimensions["experience_min_years"] = min_yrs
    dimensions["experience_max_years"] = max_yrs
    dimensions["experience_flexible"] = exp.get("flexible", False)

    # --- Domain Fit ---
    domain_cats = ["hr_tech", "talent_intelligence", "marketplace", "product_engineering"]
    domain_weight_sum = sum(weights.get(c, 0) for c in domain_cats)
    dimensions["domain_fit"] = round(min(domain_weight_sum / 2, 1.0), 3)

    # --- Availability ---
    notice_days = exp.get("preferred_notice_days", 30)
    dimensions["notice_period_preference_days"] = notice_days
    # Availability score: lower notice = higher availability needed
    if notice_days <= 15:
        dimensions["availability"] = 0.9
    elif notice_days <= 30:
        dimensions["availability"] = 0.7
    else:
        dimensions["availability"] = 0.5

    # --- Evaluation Rigor ---
    dimensions["evaluation_rigor"] = round(weights.get("evaluation", 0), 3)

    return dimensions


def generate_disqualification_rules(reqs: JDRequirements) -> list[dict]:
    """Generate actionable disqualification rules from JD text.

    Returns list of rule dicts:
    {
        "rule_id": str,
        "description": str,
        "dimension": str,
        "threshold": float,
        "operator": "lt" | "gt" | "eq" | "contains",
        "penalty": float  # 0-1, how much to penalize
    }
    """
    rules = []

    # Rule 1: Pure research without production
    rules.append({
        "rule_id": "no_production_experience",
        "description": "Pure research background without production deployment",
        "dimension": "experience_band",
        "threshold": 0.3,
        "operator": "lt",
        "penalty": 0.8,
    })

    # Rule 2: Recent-only LLM experience (< 12 months)
    rules.append({
        "rule_id": "shallow_llm_experience",
        "description": "Only recent LLM/LangChain projects without pre-LLM ML experience",
        "dimension": "llm_expertise",
        "threshold": 0.8,
        "operator": "lt",
        "penalty": 0.5,
    })

    # Rule 3: No code in 18 months (architecture-only)
    rules.append({
        "rule_id": "no_recent_coding",
        "description": "Hasn't written production code in last 18 months",
        "dimension": "technical_depth",
        "threshold": 0.5,
        "operator": "lt",
        "penalty": 0.7,
    })

    # Rule 4: Title chasers (short tenures)
    rules.append({
        "rule_id": "title_chaser",
        "description": "Frequent job hopping for title progression",
        "dimension": "startup_readiness",
        "threshold": 0.4,
        "operator": "lt",
        "penalty": 0.6,
    })

    # Rule 5: Framework-only experience
    rules.append({
        "rule_id": "framework_only",
        "description": "Framework enthusiast without systems thinking",
        "dimension": "technical_depth",
        "threshold": 0.4,
        "operator": "lt",
        "penalty": 0.7,
    })

    # Rule 6: Consulting-only background
    rules.append({
        "rule_id": "consulting_only",
        "description": "Entire career in consulting/services firms",
        "dimension": "startup_readiness",
        "threshold": 0.3,
        "operator": "lt",
        "penalty": 0.5,
    })

    # Rule 7: Unavailable candidate
    rules.append({
        "rule_id": "unavailable_candidate",
        "description": "Not active on platform / very low response rate",
        "dimension": "availability",
        "threshold": 0.2,
        "operator": "lt",
        "penalty": 0.9,
    })

    return rules


def format_fit_profile_for_display(profile: dict) -> str:
    """Format the fit profile as a readable summary."""
    lines = ["Candidate-Fit Target Profile:", ""]

    # Core dimensions
    core_dims = [
        "technical_depth", "retrieval_expertise", "llm_expertise",
        "startup_readiness", "leadership", "domain_fit",
        "evaluation_rigor", "availability",
    ]

    for dim in core_dims:
        if dim in profile:
            val = profile[dim]
            bar_len = int(val * 20)
            bar = "█" * bar_len + "░" * (20 - bar_len)
            lines.append(f"  {dim:25s} [{bar}] {val:.3f}")

    # Experience info
    lines.append("")
    min_y = profile.get("experience_min_years", "?")
    max_y = profile.get("experience_max_years", "?")
    flex = profile.get("experience_flexible", False)
    lines.append(f"  Experience: {min_y}-{max_y} years {'(flexible)' if flex else ''}")
    lines.append(f"  Notice period: <= {profile.get('notice_period_preference_days', 30)} days")

    return "\n".join(lines)


if __name__ == "__main__":
    from src.job.jd_parser import parse_jd_from_file
    reqs = parse_jd_from_file("jd_full.txt")
    profile = generate_candidate_fit_profile(reqs)
    print(format_fit_profile_for_display(profile))

    print("\n=== Disqualification Rules ===")
    rules = generate_disqualification_rules(reqs)
    for r in rules:
        print(f"  [{r['rule_id']}] {r['description']}")
        print(f"    dimension={r['dimension']}, threshold={r['threshold']}, penalty={r['penalty']}")
