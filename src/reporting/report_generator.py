"""Report generation - creates final markdown and CSV artifacts."""

import pandas as pd
import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Any

from src.config import REPORTS_DIR, PROCESSED_DIR, REPORTS_ANALYSIS_DIR


def generate_dataset_summary(
    exploration: dict,
    candidate_analysis: dict,
    skills_analysis: dict,
    career_analysis: dict,
    behavioral_analysis: dict,
    quality_analysis: dict,
    df: pd.DataFrame,
) -> str:
    """Generate comprehensive dataset summary markdown report."""
    lines = []
    lines.append("# Atlas AI - Dataset Intelligence Report")
    lines.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("\n---\n")

    # Executive Summary
    lines.append("## 1. Executive Summary\n")
    lines.append(f"- **Total candidates:** {len(df):,}")
    lines.append(f"- **Total fields:** {len(df.columns)}")
    memory_mb = df.memory_usage(deep=True).sum() / 1024**2
    lines.append(f"- **Memory usage:** {memory_mb:.1f} MB")
    lines.append(f"- **Date of analysis:** {datetime.now().strftime('%Y-%m-%d')}")
    lines.append("")

    # Field Inventory
    lines.append("## 2. Field Inventory\n")
    fi = exploration.get("field_inventory")
    if fi is not None:
        lines.append(f"- **Total fields:** {len(fi)}")
        category_counts = fi["category"].value_counts()
        lines.append("- **Field categories:**")
        for cat, count in category_counts.items():
            lines.append(f"  - {cat}: {count}")
        lines.append("")

    # Missing Values Summary
    lines.append("## 3. Missing Values\n")
    mv = exploration.get("missing_values")
    if mv is not None:
        total_missing_pct = mv["missing_pct"].mean()
        lines.append(f"- **Average missing %:** {total_missing_pct:.1f}%")
        lines.append(f"- **Fields with no missing data:** {len(mv[mv['missing_pct'] == 0])}")
        lines.append(f"- **Fields with >50% missing:** {len(mv[mv['missing_pct'] > 50])}")
        lines.append(f"- **Fields with >90% missing:** {len(mv[mv['missing_pct'] > 90])}")
        lines.append("\n**Top 10 fields with most missing data:**\n")
        lines.append("| Field | Missing % |")
        lines.append("|-------|-----------|")
        for _, row in mv.head(10).iterrows():
            lines.append(f"| {row['field_name']} | {row['missing_pct']}% |")
        lines.append("")

    # Candidate Intelligence
    lines.append("## 4. Candidate Intelligence\n")

    # Experience
    exp = candidate_analysis.get("experience", {})
    if exp.get("available"):
        stats = exp.get("stats", {})
        lines.append("### 4.1 Years of Experience\n")
        lines.append(f"- **Count:** {stats.get('count', 'N/A'):,}")
        lines.append(f"- **Mean:** {stats.get('mean', 'N/A')} years")
        lines.append(f"- **Median:** {stats.get('median', 'N/A')} years")
        lines.append(f"- **Range:** {stats.get('min', 'N/A')} - {stats.get('max', 'N/A')} years")
        pcts = stats.get("percentiles", {})
        lines.append(f"- **Percentiles:** P25={pcts.get('p25', 'N/A')}, P50={pcts.get('p50', 'N/A')}, P75={pcts.get('p75', 'N/A')}, P90={pcts.get('p90', 'N/A')}")
        lines.append("")

    # Titles
    titles = candidate_analysis.get("titles", {})
    if titles.get("available"):
        lines.append("### 4.2 Job Titles\n")
        lines.append(f"- **Total unique titles:** {titles.get('total_unique', 'N/A'):,}")
        top = titles.get("top_titles", {})
        if top:
            lines.append("\n**Top 15 titles:**\n")
            lines.append("| Title | Count |")
            lines.append("|-------|-------|")
            for title, count in list(top.items())[:15]:
                lines.append(f"| {title} | {count} |")
        lines.append("")

    # Companies
    companies = candidate_analysis.get("companies", {})
    if companies.get("available"):
        lines.append("### 4.3 Companies\n")
        lines.append(f"- **Total unique companies:** {companies.get('total_unique', 'N/A'):,}")
        top = companies.get("top_companies", {})
        if top:
            lines.append("\n**Top 15 companies:**\n")
            lines.append("| Company | Count |")
            lines.append("|---------|-------|")
            for company, count in list(top.items())[:15]:
                lines.append(f"| {company} | {count} |")
        lines.append("")

    # Education
    edu = candidate_analysis.get("education", {})
    if edu.get("available"):
        lines.append("### 4.4 Education\n")
        levels = edu.get("education_levels", {})
        if levels:
            lines.append("**Education Levels:**\n")
            for level, count in levels.items():
                lines.append(f"- {level}: {count}")
        degrees = edu.get("degree_types", {})
        if degrees:
            lines.append("\n**Degree Types:**\n")
            for degree, count in list(degrees.items())[:15]:
                lines.append(f"- {degree}: {count}")
        lines.append("")

    # Skills Analysis
    lines.append("## 5. Skills Analysis\n")
    if skills_analysis.get("available"):
        lines.append(f"- **Total skill mentions:** {skills_analysis.get('total_mentions', 0):,}")
        lines.append(f"- **Unique skills:** {skills_analysis.get('unique_skills', 0):,}")

        cats = skills_analysis.get("categories", {})
        if cats:
            lines.append("\n**Skill Categories:**\n")
            for cat, count in cats.items():
                lines.append(f"- {cat}: {count}")

        ai_ml = skills_analysis.get("ai_ml_skills", {})
        if ai_ml:
            lines.append(f"\n**AI/ML Skills ({len(ai_ml)} unique):**\n")
            for skill, count in list(ai_ml.items())[:10]:
                lines.append(f"- {skill}: {count}")

        retrieval = skills_analysis.get("retrieval_skills", {})
        if retrieval:
            lines.append(f"\n**Retrieval/Search Skills ({len(retrieval)} unique):**\n")
            for skill, count in list(retrieval.items())[:10]:
                lines.append(f"- {skill}: {count}")

        llm = skills_analysis.get("llm_skills", {})
        if llm:
            lines.append(f"\n**LLM Skills ({len(llm)} unique):**\n")
            for skill, count in list(llm.items())[:10]:
                lines.append(f"- {skill}: {count}")

        top100 = skills_analysis.get("top_100_skills", {})
        if top100:
            lines.append("\n**Top 30 Skills:**\n")
            lines.append("| Skill | Count | % |")
            lines.append("|-------|-------|---|")
            total = skills_analysis.get("total_mentions", 1)
            for skill, count in list(top100.items())[:30]:
                pct = round(count / total * 100, 1)
                lines.append(f"| {skill} | {count} | {pct}% |")
        lines.append("")

    # Career Analysis
    lines.append("## 6. Career Analysis\n")
    career_titles = career_analysis.get("titles", {})
    if career_titles.get("available"):
        seniority = career_titles.get("seniority_distribution", {})
        if seniority:
            lines.append("**Seniority Distribution:**\n")
            for level, count in seniority.items():
                lines.append(f"- {level}: {count}")

        families = career_titles.get("role_family_distribution", {})
        if families:
            lines.append("\n**Role Family Distribution:**\n")
            for family, count in families.items():
                lines.append(f"- {family}: {count}")
        lines.append("")

    career_companies = career_analysis.get("companies", {})
    if career_companies.get("available"):
        conc = career_companies.get("concentration", {})
        if conc:
            lines.append("**Company Concentration:**\n")
            lines.append(f"- Top 10 companies: {conc.get('top_10_companies_pct', 'N/A')}% of candidates")
            lines.append(f"- Top 25 companies: {conc.get('top_25_companies_pct', 'N/A')}% of candidates")
            lines.append(f"- Top 50 companies: {conc.get('top_50_companies_pct', 'N/A')}% of candidates")
        lines.append("")

    # Behavioral Signals
    lines.append("## 7. Behavioral Signals\n")
    beh_signals = behavioral_analysis.get("behavioral_columns", [])
    lines.append(f"- **Detected behavioral signal columns:** {len(beh_signals)}")
    if beh_signals:
        for col in beh_signals[:15]:
            lines.append(f"  - {col}")

    corr = behavioral_analysis.get("correlations", [])
    if corr:
        lines.append("\n**Top Correlations:**\n")
        lines.append("| Variable 1 | Variable 2 | Correlation |")
        lines.append("|------------|------------|-------------|")
        for c in corr[:10]:
            lines.append(f"| {c['var1']} | {c['var2']} | {c['correlation']} |")
    lines.append("")

    # Data Quality
    lines.append("## 8. Data Quality\n")
    dupes = quality_analysis.get("duplicates", {})
    lines.append(f"- **Exact duplicates:** {dupes.get('exact_duplicates', {}).get('count', 0)} ({dupes.get('exact_duplicates', {}).get('pct', 0)}%)")
    if "near_duplicates" in dupes:
        lines.append(f"- **Near duplicates:** {dupes['near_duplicates'].get('count', 0)} ({dupes['near_duplicates'].get('pct', 0)}%)")

    anomalies = quality_analysis.get("anomalies", [])
    lines.append(f"- **Anomaly types detected:** {len(anomalies)}")

    missing_fields = quality_analysis.get("missing_fields", {})
    lines.append(f"- **Fields with missing data:** {missing_fields.get('fields_with_missing', 0)}/{missing_fields.get('total_fields', 0)}")
    lines.append(f"- **Complete fields:** {missing_fields.get('complete_fields', 0)}/{missing_fields.get('total_fields', 0)}")
    lines.append("")

    # Output Artifacts
    lines.append("## 9. Output Artifacts\n")
    lines.append("### Reports (reports/)\n")
    lines.append("- `dataset_summary.md` - This report")
    lines.append("- `field_inventory.csv` - Complete field inventory")
    lines.append("- `missing_values.csv` - Missing values analysis")
    lines.append("- `skill_distribution.csv` - Skill frequency distribution")
    lines.append("- `title_distribution.csv` - Job title distribution")
    lines.append("- `behavioral_signals.csv` - Behavioral signal analysis")
    lines.append("- `anomaly_report.csv` - Data quality anomalies")
    lines.append("\n### Processed Data (data_processed/)\n")
    lines.append("- `normalized_candidates.parquet` - Normalized candidate data")
    lines.append("")

    lines.append("---\n")
    lines.append("*Report generated by Atlas AI Data Intelligence Layer*")

    return "\n".join(lines)


def save_report(content: str, filename: str = "dataset_summary.md") -> Path:
    """Save report to file."""
    filepath = REPORTS_ANALYSIS_DIR / filename
    filepath.write_text(content, encoding="utf-8")
    print(f"Report saved: {filepath}")
    return filepath


def save_processed_data(df: pd.DataFrame, filename: str = "normalized_candidates.parquet") -> Path:
    """Save processed DataFrame as Parquet."""
    filepath = PROCESSED_DIR / filename
    df.to_parquet(filepath, index=False)
    print(f"Processed data saved: {filepath} ({df.shape[0]:,} rows x {df.shape[1]} columns)")
    return filepath


def generate_all_reports(
    exploration: dict,
    candidate_analysis: dict,
    skills_analysis: dict,
    career_analysis: dict,
    behavioral_analysis: dict,
    quality_analysis: dict,
    df: pd.DataFrame,
) -> dict[str, Path]:
    """Generate all output artifacts."""
    print("\n" + "=" * 60)
    print("GENERATING OUTPUT ARTIFACTS")
    print("=" * 60)

    # Generate and save markdown summary
    print("\nGenerating dataset summary...")
    summary_md = generate_dataset_summary(
        exploration, candidate_analysis, skills_analysis,
        career_analysis, behavioral_analysis, quality_analysis, df
    )
    summary_path = save_report(summary_md, "dataset_summary.md")

    # Save processed data
    print("\nSaving processed data...")
    data_path = save_processed_data(df)

    print(f"\nAll reports saved to: {REPORTS_DIR}")
    print(f"Processed data saved to: {PROCESSED_DIR}")

    return {
        "summary_md": summary_path,
        "processed_data": data_path,
    }
