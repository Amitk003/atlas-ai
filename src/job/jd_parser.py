"""Job Description Parser - Extract structured hiring requirements from raw JD text."""

import re
import json
from typing import Any
from dataclasses import dataclass, field, asdict


@dataclass
class JDRequirements:
    """Structured representation of job description requirements."""
    job_title: str = ""
    company: str = ""
    location: str = ""
    experience_range: dict = field(default_factory=dict)  # {"min_years": 5, "max_years": 9}
    must_have_skills: list = field(default_factory=list)
    nice_to_have_skills: list = field(default_factory=list)
    preferred_skills: list = field(default_factory=list)
    leadership_requirements: dict = field(default_factory=dict)
    startup_requirements: dict = field(default_factory=dict)
    domain_requirements: dict = field(default_factory=dict)
    disqualifiers: list = field(default_factory=list)
    role_summary: str = ""
    key_activities: list = field(default_factory=list)
    culture_signals: list = field(default_factory=list)
    raw_text: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


def extract_header_info(text: str) -> dict:
    """Extract job title, company, location from the JD header."""
    info = {}

    # Job title
    title_match = re.search(r"Job Description:\s*(.+?)(?:\r?\n|$)", text)
    if title_match:
        info["job_title"] = title_match.group(1).strip()

    # Company
    company_match = re.search(r"Company:\s*(.+?)(?:\r?\n|$)", text)
    if company_match:
        info["company"] = company_match.group(1).strip()

    # Location
    location_match = re.search(r"Location:\s*(.+?)(?:\r?\n|$)", text)
    if location_match:
        info["location"] = location_match.group(1).strip()

    return info


def extract_experience_range(text: str) -> dict:
    """Extract experience requirements from JD text."""
    result = {"min_years": None, "max_years": None, "flexible": False}

    # Match patterns like "5-9 years" or "5–9 years" or "5—9 years"
    exp_match = re.search(r"(\d+)[\s]*[-–—]+[\s]*(\d+)\s*years?", text, re.IGNORECASE)
    if exp_match:
        result["min_years"] = int(exp_match.group(1))
        result["max_years"] = int(exp_match.group(2))

    # Check for flexibility signals
    flexible_signals = [
        "range, not a requirement",
        "seriously consider candidates outside the band",
        "if other signals are strong",
    ]
    for signal in flexible_signals:
        if signal.lower() in text.lower():
            result["flexible"] = True
            break

    # Extract notice period requirements
    notice_match = re.search(r"sub[-–]?(\d+)[-–]?day notice", text, re.IGNORECASE)
    if notice_match:
        result["preferred_notice_days"] = int(notice_match.group(1))

    return result


def extract_skills_by_section(text: str) -> dict:
    """Extract skills categorized by must-have, nice-to-have, and explicitly-not-wanted.

    Handles both bullet-point and paragraph-style JDs.
    """
    result = {
        "must_have": [],
        "nice_to_have": [],
        "preferred": [],
        "not_wanted": [],
    }

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = text.split("\n")

    # First pass: identify section boundaries (line numbers)
    section_starts = []  # (line_idx, section_name)
    section_end_markers = [
        "things we'd like you to have",
        "things we explicitly",
        "on location",
        "final note",
        "the vibe check",
        "how to read between",
    ]

    for i, line in enumerate(lines):
        line_lower = line.lower().strip()
        if "things you absolutely need" in line_lower:
            section_starts.append((i, "must_have"))
        elif "things we'd like you to have" in line_lower:
            section_starts.append((i, "nice_to_have"))
        elif "things we explicitly" in line_lower:
            section_starts.append((i, "not_wanted"))

    # Second pass: extract content for each section
    for idx, (start_line, section_name) in enumerate(section_starts):
        # Determine end line
        if idx + 1 < len(section_starts):
            end_line = section_starts[idx + 1][0]
        else:
            # Find next end marker
            end_line = len(lines)
            for j in range(start_line + 1, len(lines)):
                for marker in section_end_markers:
                    if marker in lines[j].lower():
                        end_line = j
                        break
                if end_line < len(lines):
                    break

        # Extract content lines between section header and next section
        content_lines = []
        for j in range(start_line + 1, end_line):
            line = lines[j].strip()
            if line:
                content_lines.append(line)

        # Join into paragraphs and split on blank lines or sentence patterns
        skills = _extract_paragraph_skills(content_lines)
        result[section_name].extend(skills)

    # Deduplicate while preserving order
    for key in result:
        seen = set()
        deduped = []
        for item in result[key]:
            item_lower = item.lower().strip()
            if item_lower not in seen:
                seen.add(item_lower)
                deduped.append(item.strip())
        result[key] = deduped

    return result


def _extract_paragraph_skills(content_lines: list[str]) -> list[str]:
    """Extract individual skill descriptions from paragraph-style content.

    Handles both bullet points and paragraph-style JDs where skills
    are described as full sentences like:
    "Title-chasers. If your career trajectory shows..."
    "Production experience with embeddings-based retrieval systems..."
    """
    skills = []
    current_paragraph = []

    for line in content_lines:
        # Check if this line starts a new skill item
        is_new_item = False

        # Bullet points
        if re.match(r"^[•\-\*]\s+", line):
            if current_paragraph:
                skills.append(" ".join(current_paragraph))
                current_paragraph = []
            is_new_item = True
            line = re.sub(r"^[•\-\*]\s+", "", line)

        # Numbered items
        elif re.match(r"^\d+[\.\)]\s+", line):
            if current_paragraph:
                skills.append(" ".join(current_paragraph))
                current_paragraph = []
            is_new_item = True
            line = re.sub(r"^\d+[\.\)]\s+", "", line)

        # Capitalized sentence starters that look like new items
        # e.g., "Title-chasers." "Framework enthusiasts." "People who"
        elif re.match(r"^[A-Z][a-z]+[- ].*\.\s+", line) and len(line) > 20:
            if current_paragraph:
                skills.append(" ".join(current_paragraph))
                current_paragraph = []
            is_new_item = True

        # Lines starting with common skill-item patterns
        elif re.match(r"^(Production|Strong|Hands-on|Experience|Background|Prior|Open-source|LLM|Python)", line, re.IGNORECASE):
            if current_paragraph:
                skills.append(" ".join(current_paragraph))
                current_paragraph = []
            is_new_item = True

        if is_new_item or not current_paragraph:
            current_paragraph.append(line)
        else:
            # Continuation of previous paragraph
            current_paragraph.append(line)

    if current_paragraph:
        skills.append(" ".join(current_paragraph))

    # Clean up: limit length and extract core skill descriptions
    cleaned = []
    for skill in skills:
        # Take the first sentence as the skill name
        first_sentence = re.split(r"(?<=[.!?])\s+", skill, maxsplit=1)
        core = first_sentence[0].strip()
        if len(core) > 10:
            cleaned.append(core)

    return cleaned


def _extract_key_skills(text: str) -> list[str]:
    """Extract key skill names from a skill description paragraph."""
    skills = []

    # Known technical terms to extract
    tech_patterns = [
        # ML/AI frameworks and tools
        r"(?:sentence[-\s]?transformers|openai embeddings?|BGE|E5)",
        r"(?:embeddings?[-\s]based retrieval)",
        r"(?:vector databases?|hybrid search)",
        r"(?:Pinecone|Weaviate|Qdrant|Milvus|OpenSearch|Elasticsearch|FAISS)",
        r"(?:BM25|TF[-\s]?IDF)",
        r"(?:NDCG|MRR|MAP)",
        r"(?:LoRA|QLoRA|PEFT)",
        r"(?:XGBoost|learning[-\s]to[-\s]rank)",
        r"(?:Python|Java|JavaScript|TypeScript|Go|Golang|Rust|C\+\+|Scala)",
        r"(?:LangChain|OpenAI|Anthropic|Claude)",
        r"(?:A/B test|evaluation frameworks?)",
        r"(?:distributed systems?|large[-\s]scale inference)",
        r"(?:HR[-\s]tech|recruiting tech|marketplace)",
        r"(?:open[-\s]source)",
    ]

    found_any = False
    for pattern in tech_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for m in matches:
            skills.append(m.strip())
            found_any = True

    # If no specific tech found, extract the core concept
    if not found_any:
        # Look for quoted terms
        quoted = re.findall(r'"([^"]+)"', text)
        skills.extend(quoted)

        # Look for parenthetical terms
        paren = re.findall(r"\(([^)]+)\)", text)
        for p in paren:
            if len(p) < 50:  # Skip long descriptions
                skills.append(p.strip())

        # If still nothing, use the first meaningful phrase
        if not skills and len(text) > 10:
            # Extract the main subject
            subject = re.sub(r"^(experience with|background in|prior exposure to|production experience with)\s*", "", text, flags=re.IGNORECASE)
            if subject and len(subject) < 100:
                skills.append(subject.strip())

    return skills


def extract_experience_section(text: str) -> str:
    """Extract the experience/qualifications section."""
    # Find the section between specific markers
    patterns = [
        r"What you(?:'d| would) actually be doing(.*?)(?=What we mean by|The skills inventory)",
        r"The skills inventory.*?(?=Things we explicitly|On location|Final note)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()

    return ""


def extract_disqualifiers(text: str) -> list[str]:
    """Extract explicit disqualifiers from JD text.

    Handles both bullet-point and paragraph-style disqualifiers.
    """
    disqualifiers = []

    # Look for disqualifier section
    section_match = re.search(
        r"Things we explicitly do NOT want(.*?)(?=On location|Final note|How to read|$)",
        text,
        re.DOTALL | re.IGNORECASE,
    )

    if not section_match:
        return disqualifiers

    section = section_match.group(1)
    lines = section.split("\n")

    # Skip the intro paragraph ("This is the section most JDs skip...")
    content_lines = []
    skip_intro = True
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        # Skip intro line
        if skip_intro and ("section most jds" in stripped.lower() or "most important" in stripped.lower()):
            continue
        skip_intro = False
        content_lines.append(stripped)

    # Extract disqualifiers as paragraph items
    current_item = []
    for line in content_lines:
        # Check if this line starts a new disqualifier
        is_new = False

        # Bullet points
        if re.match(r"^[•\-\*]\s+", line):
            if current_item:
                disqualifiers.append(" ".join(current_item))
                current_item = []
            is_new = True
            line = re.sub(r"^[•\-\*]\s+", "", line)

        # Paragraph-style: capitalized term followed by period/description
        # e.g., "Title-chasers. If your career..."
        elif re.match(r"^[A-Z][a-z]+[- ].*\.\s+", line) or re.match(r"^[A-Z][a-z]+\..*", line):
            if current_item:
                disqualifiers.append(" ".join(current_item))
                current_item = []
            is_new = True

        # Lines starting with "People who" or "If you" patterns
        elif re.match(r"^(People who|If you|Someone who)", line, re.IGNORECASE):
            if current_item:
                disqualifiers.append(" ".join(current_item))
                current_item = []
            is_new = True

        if is_new or not current_item:
            current_item.append(line)
        else:
            current_item.append(line)

    if current_item:
        disqualifiers.append(" ".join(current_item))

    # Clean up: take first sentence as the disqualifier summary
    cleaned = []
    for d in disqualifiers:
        first_sentence = re.split(r"(?<=[.!?])\s+If\s", d, maxsplit=1)
        summary = first_sentence[0].strip()
        if len(summary) > 10:
            cleaned.append(summary)

    return cleaned


def extract_culture_signals(text: str) -> list[str]:
    """Extract culture/work style signals from JD."""
    signals = []

    culture_keywords = [
        "async-first",
        "write a lot",
        "disagree openly",
        "decide quickly",
        "move fast",
        "break things",
        "scrappy",
        "product-engineering",
        "founding team",
    ]

    for kw in culture_keywords:
        if kw.lower() in text.lower():
            signals.append(kw)

    return signals


def parse_jd(text: str) -> JDRequirements:
    """Parse a job description text into structured requirements."""
    reqs = JDRequirements(raw_text=text)

    # Extract header info
    header = extract_header_info(text)
    reqs.job_title = header.get("job_title", "")
    reqs.company = header.get("company", "")
    reqs.location = header.get("location", "")

    # Extract experience range
    reqs.experience_range = extract_experience_range(text)

    # Extract skills by section
    skills = extract_skills_by_section(text)
    reqs.must_have_skills = skills["must_have"]
    reqs.nice_to_have_skills = skills["nice_to_have"]
    reqs.preferred_skills = skills.get("preferred", [])

    # Extract disqualifiers
    reqs.disqualifiers = extract_disqualifiers(text)

    # Extract culture signals
    reqs.culture_signals = extract_culture_signals(text)

    # Extract role summary (first substantive paragraph after header)
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    for p in paragraphs:
        if len(p) > 100 and "job description" not in p.lower()[:30]:
            reqs.role_summary = p[:500]
            break

    # Extract key activities (weekly breakdown)
    activities = []
    week_pattern = re.findall(r"(Weeks?\s+\d+[-–]\d+:?\s*)(.*?)(?=Weeks?\s+\d+|$)", text, re.DOTALL)
    for _, activity in week_pattern:
        clean = activity.strip().split("\n")[0].strip()
        if clean:
            activities.append(clean)
    reqs.key_activities = activities

    # Infer leadership requirements from text
    reqs.leadership_requirements = _infer_leadership_requirements(text)

    # Infer startup requirements
    reqs.startup_requirements = _infer_startup_requirements(text)

    # Infer domain requirements
    reqs.domain_requirements = _infer_domain_requirements(text)

    return reqs


def _infer_leadership_requirements(text: str) -> dict:
    """Infer leadership requirements from JD text."""
    result = {
        "required": False,
        "level": "individual_contributor",
        "team_size": None,
        "signals": [],
    }

    text_lower = text.lower()

    # Check for leadership keywords
    leadership_signals = [
        ("mentoring", "mentoring"),
        ("team lead", "team_leadership"),
        ("manager", "management"),
        ("director", "director"),
        ("founding team", "founding_team"),
        ("growing the team", "team_growth"),
    ]

    for keyword, signal in leadership_signals:
        if keyword in text_lower:
            result["signals"].append(signal)

    # Infer level
    if "founding team" in text_lower:
        result["level"] = "founding_ic"
    if "mentoring" in text_lower or "growing the team" in text_lower:
        result["required"] = True
        result["team_size"] = "4-12 (growing)"

    return result


def _infer_startup_requirements(text: str) -> dict:
    """Infer startup experience requirements."""
    result = {
        "required": False,
        "preferred": False,
        "signals": [],
    }

    text_lower = text.lower()

    startup_signals = [
        "series a",
        "early-stage startups",
        "scrappy",
        "founding team",
        "move fast",
        "break things",
        "ship a working ranker in a week",
        "suboptimal",
    ]

    for signal in startup_signals:
        if signal in text_lower:
            result["signals"].append(signal)

    if any(s in text_lower for s in ["series a", "founding team", "early-stage"]):
        result["required"] = True

    if any(s in text_lower for s in ["scrappy", "ship fast", "move fast"]):
        result["preferred"] = True

    return result


def _infer_domain_requirements(text: str) -> dict:
    """Infer domain-specific requirements."""
    result = {
        "domains": [],
        "product_types": [],
        "specific_exposure": [],
    }

    text_lower = text.lower()

    # Domain areas
    domain_map = {
        "search": "search_systems",
        "ranking": "ranking_systems",
        "retrieval": "retrieval_systems",
        "recommendation": "recommendation_systems",
        "matching": "matching_systems",
        "hr-tech": "hr_tech",
        "recruiting tech": "hr_tech",
        "marketplace": "marketplace",
        "talent intelligence": "talent_intelligence",
    }

    for keyword, domain in domain_map.items():
        if keyword in text_lower:
            result["domains"].append(domain)

    # Product types
    if "ranker" in text_lower or "ranking" in text_lower:
        result["product_types"].append("ranking")
    if "retrieval" in text_lower or "search" in text_lower:
        result["product_types"].append("search")
    if "matching" in text_lower:
        result["product_types"].append("matching")

    return result


def parse_jd_from_file(filepath: str) -> JDRequirements:
    """Parse a JD from a text file."""
    with open(filepath, "r", encoding="utf-8") as f:
        text = f.read()
    return parse_jd(text)


if __name__ == "__main__":
    # Test with the Senior AI Engineer JD
    import sys
    sys.stdout.reconfigure(encoding="utf-8")

    reqs = parse_jd_from_file("jd_full.txt")
    print(json.dumps(reqs.to_dict(), indent=2, default=str))
