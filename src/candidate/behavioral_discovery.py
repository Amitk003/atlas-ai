"""Behavioral Signal Discovery - analyze all behavioral signals and rank them."""

import pandas as pd
import numpy as np
from typing import Any


def identify_behavioral_columns(df: pd.DataFrame) -> dict[str, list[str]]:
    """Categorize all columns into behavioral signal groups."""
    # Schema columns to exclude
    schema_cols = {c for c in df.columns if c.startswith("properties.") or c in (
        "$schema", "title", "description", "type", "required"
    )}

    # Redrob signal scalar columns (the actual data)
    redrob_scalars = [
        c for c in df.columns
        if c.startswith("redrob_signals.") and c not in schema_cols
        and "skill_assessment_scores" not in c
    ]

    # Skill assessment score columns
    skill_scores = [
        c for c in df.columns
        if c.startswith("redrob_signals.skill_assessment_scores.")
    ]

    # Profile columns
    profile_cols = [
        c for c in df.columns
        if c.startswith("profile.") and c not in schema_cols
    ]

    # List-type columns (career_history, education, skills, etc.)
    list_cols = []
    for c in df.columns:
        if c in schema_cols:
            continue
        sample = df[c].dropna()
        if len(sample) > 0 and isinstance(sample.iloc[0], (list, np.ndarray)):
            list_cols.append(c)

    # All numeric columns from data
    data_cols = [c for c in df.columns if c not in schema_cols]
    numeric_cols = [
        c for c in data_cols
        if df[c].dtype in ("float64", "int64", "float32", "int32")
    ]

    return {
        "schema": sorted(schema_cols),
        "redrob_scalars": sorted(redrob_scalars),
        "skill_scores": sorted(skill_scores),
        "profile": sorted(profile_cols),
        "list_type": sorted(list_cols),
        "numeric": sorted(numeric_cols),
        "all_data": sorted(data_cols),
    }


def analyze_signal(series: pd.Series) -> dict[str, Any]:
    """Compute comprehensive statistics for a single signal."""
    total = len(series)
    non_null = series.notna().sum()
    completeness = non_null / total * 100 if total > 0 else 0

    result = {
        "column": series.name,
        "dtype": str(series.dtype),
        "total_count": total,
        "non_null_count": int(non_null),
        "completeness_pct": round(completeness, 2),
        "missing_count": int(total - non_null),
        "missing_pct": round(100 - completeness, 2),
    }

    # For numeric columns, compute distribution stats
    numeric = pd.to_numeric(series, errors="coerce").dropna()
    if len(numeric) > 0:
        result["mean"] = round(float(numeric.mean()), 4)
        result["std"] = round(float(numeric.std()), 4)
        result["min"] = round(float(numeric.min()), 4)
        result["max"] = round(float(numeric.max()), 4)
        result["median"] = round(float(numeric.median()), 4)
        result["variance"] = round(float(numeric.var()), 4)
        result["skewness"] = round(float(numeric.skew()), 4)
        result["kurtosis"] = round(float(numeric.kurtosis()), 4)

        # Percentiles
        for p in [5, 10, 25, 50, 75, 90, 95]:
            result[f"p{p}"] = round(float(numeric.quantile(p / 100)), 4)

        # Outlier detection (IQR method)
        q1 = numeric.quantile(0.25)
        q3 = numeric.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = numeric[(numeric < lower) | (numeric > upper)]
        result["outlier_count"] = int(len(outliers))
        result["outlier_pct"] = round(len(outliers) / len(numeric) * 100, 2)

        # Zero count
        result["zero_count"] = int((numeric == 0).sum())
        result["zero_pct"] = round((numeric == 0).sum() / len(numeric) * 100, 2)

        # Unique values
        result["unique_count"] = int(numeric.nunique())
        result["unique_pct"] = round(numeric.nunique() / len(numeric) * 100, 2)
    else:
        result["mean"] = None
        result["std"] = None
        result["variance"] = None
        result["outlier_count"] = 0
        result["outlier_pct"] = 0
        result["unique_count"] = 0
        result["unique_pct"] = 0

    # For categorical columns — skip if contains unhashable types
    if series.dtype == "object":
        try:
            value_counts = series.value_counts()
        except TypeError:
            # Column contains lists/dicts — convert to string repr
            try:
                value_counts = series.astype(str).value_counts()
            except Exception:
                result["unique_count"] = 0
                result["unique_pct"] = 0
                result["entropy"] = None
                result["top1_pct"] = None
                return result

        result["unique_count"] = int(len(value_counts))
        result["unique_pct"] = round(len(value_counts) / len(series) * 100, 2)

        # Entropy
        probs = value_counts / value_counts.sum()
        result["entropy"] = round(float(-np.sum(probs * np.log2(probs + 1e-10))), 4)

        # Top value concentration
        if len(value_counts) > 0:
            result["top1_pct"] = round(float(value_counts.iloc[0] / len(series) * 100), 2)
        else:
            result["top1_pct"] = 0
    else:
        result["entropy"] = None
        result["top1_pct"] = None

    return result


def compute_signal_ranking(signals_df: pd.DataFrame) -> pd.DataFrame:
    """Rank signals by data quality, information richness, and uniqueness."""
    ranked = signals_df.copy()

    # 1. Data Quality Score (0-100): completeness + low missing
    ranked["data_quality_score"] = ranked["completeness_pct"]

    # 2. Information Richness Score (0-100): variance + entropy + unique values
    # Normalize each component to 0-1
    if "variance" in ranked.columns:
        var_max = ranked["variance"].max()
        if var_max > 0:
            ranked["variance_norm"] = ranked["variance"].fillna(0) / var_max
        else:
            ranked["variance_norm"] = 0
    else:
        ranked["variance_norm"] = 0

    if "entropy" in ranked.columns:
        ent_max = ranked["entropy"].max()
        if ent_max > 0:
            ranked["entropy_norm"] = ranked["entropy"].fillna(0) / ent_max
        else:
            ranked["entropy_norm"] = 0
    else:
        ranked["entropy_norm"] = 0

    if "unique_pct" in ranked.columns:
        ranked["unique_norm"] = ranked["unique_pct"].fillna(0) / 100
    else:
        ranked["unique_norm"] = 0

    ranked["information_richness_score"] = (
        ranked["variance_norm"] * 0.4 +
        ranked["entropy_norm"].fillna(0) * 0.3 +
        ranked["unique_norm"] * 0.3
    ) * 100

    # 3. Uniqueness Score (0-100): high unique ratio = more unique
    ranked["uniqueness_score"] = ranked.get("unique_pct", 0).fillna(0)

    # 4. Composite ranking score
    ranked["composite_score"] = (
        ranked["data_quality_score"] * 0.35 +
        ranked["information_richness_score"] * 0.40 +
        ranked["uniqueness_score"] * 0.25
    )

    # Sort by composite score descending
    ranked = ranked.sort_values("composite_score", ascending=False).reset_index(drop=True)

    # Add rank column
    ranked.insert(0, "rank", range(1, len(ranked) + 1))

    return ranked


def discover_all_signals(df: pd.DataFrame) -> dict[str, Any]:
    """Main entry point: analyze all behavioral signals and rank them."""
    print("=" * 60)
    print("BEHAVIORAL SIGNAL DISCOVERY")
    print("=" * 60)

    # Identify column groups
    col_groups = identify_behavioral_columns(df)

    print(f"\nColumn groups identified:")
    print(f"  Schema columns: {len(col_groups['schema'])}")
    print(f"  Redrob scalar signals: {len(col_groups['redrob_scalars'])}")
    print(f"  Skill assessment scores: {len(col_groups['skill_scores'])}")
    print(f"  Profile columns: {len(col_groups['profile'])}")
    print(f"  List-type columns: {len(col_groups['list_type'])}")
    print(f"  Numeric data columns: {len(col_groups['numeric'])}")
    print(f"  Total data columns: {len(col_groups['all_data'])}")

    # Analyze all data columns (skip list/dict-type columns to avoid hangs)
    skip_cols = set(col_groups["list_type"])
    all_signals = []
    analyzed = 0
    skipped = 0
    for col in col_groups["all_data"]:
        if col in skip_cols:
            skipped += 1
            continue
        try:
            # Quick check: skip columns with unhashable first values
            sample = df[col].dropna()
            if len(sample) > 0 and isinstance(sample.iloc[0], (list, dict, np.ndarray)):
                skipped += 1
                continue
            signal_stats = analyze_signal(df[col])
            all_signals.append(signal_stats)
            analyzed += 1
            if analyzed % 20 == 0:
                print(f"  Analyzed {analyzed}/{len(col_groups['all_data'])} columns...", flush=True)
        except Exception as e:
            print(f"  Warning: failed to analyze {col}: {e}")
    print(f"  Analyzed {analyzed} signals, skipped {skipped} complex-type columns")

    signals_df = pd.DataFrame(all_signals)
    print(f"\nAnalyzed {len(signals_df)} signals")

    # Rank signals
    ranked_df = compute_signal_ranking(signals_df)

    # Top 50 most useful signals
    top_50 = ranked_df.head(50)

    print(f"\nTop 10 most useful signals:")
    for _, row in top_50.head(10).iterrows():
        print(f"  #{int(row['rank'])} {row['column'][:55]:55s} "
              f"quality={row['data_quality_score']:.1f} "
              f"richness={row['information_richness_score']:.1f} "
              f"uniqueness={row['uniqueness_score']:.1f} "
              f"composite={row['composite_score']:.1f}")

    return {
        "all_signals": signals_df,
        "ranked_signals": ranked_df,
        "top_50": top_50,
        "column_groups": col_groups,
    }
