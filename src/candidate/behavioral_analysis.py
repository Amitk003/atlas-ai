"""Behavioral signal analysis - distributions, correlations, percentiles, outliers."""

import pandas as pd
import numpy as np
from typing import Any

from src.config import REPORTS_DIR, REPORTS_ANALYSIS_DIR


def detect_behavioral_signals(df: pd.DataFrame) -> list[str]:
    """Detect columns that represent behavioral signals."""
    behavioral_keywords = [
        "endorse", "recommendation", "recommend", "endorsement",
        "connection", "follower", "following", "network",
        "activity", "post", "share", "like", "comment", "reaction",
        "engagement", "interaction", "review", "rating", "feedback",
        "openness", "conscientiousness", "extraversion", "agreeableness",
        "neuroticism", "personality", "behavioral", "signal",
        "assessment", "test_score", "score", "evaluation",
        "publication", "paper", "patent", "award", "achievement",
        "volunteer", "contribution", "project", "portfolio",
        "availability", "willingness", "remote", "relocation",
        "salary", "compensation", "expected",
    ]

    detected = []
    for col in df.columns:
        col_lower = col.lower()
        if any(kw in col_lower for kw in behavioral_keywords):
            detected.append(col)

    # Also check for numeric columns that could be signals
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    # Add numeric columns that aren't IDs or obvious non-behavioral
    for col in numeric_cols:
        if col not in detected:
            col_lower = col.lower()
            # Check if it's a count/rate/score type
            if any(kw in col_lower for kw in ["count", "rate", "score", "total", "num", "n_"]):
                detected.append(col)

    return list(dict.fromkeys(detected))  # Deduplicate preserving order


def compute_distribution_stats(series: pd.Series) -> dict[str, Any]:
    """Compute comprehensive distribution statistics for a numeric series."""
    series = pd.to_numeric(series, errors="coerce").dropna()

    if len(series) == 0:
        return {"count": 0}

    return {
        "count": len(series),
        "mean": round(float(series.mean()), 3),
        "std": round(float(series.std()), 3),
        "min": round(float(series.min()), 3),
        "max": round(float(series.max()), 3),
        "median": round(float(series.median()), 3),
        "percentiles": {
            "p5": round(float(series.quantile(0.05)), 3),
            "p10": round(float(series.quantile(0.10)), 3),
            "p25": round(float(series.quantile(0.25)), 3),
            "p50": round(float(series.quantile(0.50)), 3),
            "p75": round(float(series.quantile(0.75)), 3),
            "p90": round(float(series.quantile(0.90)), 3),
            "p95": round(float(series.quantile(0.95)), 3),
            "p99": round(float(series.quantile(0.99)), 3),
        },
        "skewness": round(float(series.skew()), 3),
        "kurtosis": round(float(series.kurtosis()), 3),
        "zero_count": int((series == 0).sum()),
        "zero_pct": round(float((series == 0).sum() / len(series) * 100), 2),
    }


def detect_outliers_iqr(series: pd.Series) -> dict[str, Any]:
    """Detect outliers using IQR method."""
    series = pd.to_numeric(series, errors="coerce").dropna()

    if len(series) < 10:
        return {"outlier_count": 0, "outlier_pct": 0}

    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    outliers = series[(series < lower_bound) | (series > upper_bound)]

    return {
        "iqr": round(float(iqr), 3),
        "lower_bound": round(float(lower_bound), 3),
        "upper_bound": round(float(upper_bound), 3),
        "outlier_count": len(outliers),
        "outlier_pct": round(float(len(outliers) / len(series) * 100), 2),
        "outlier_min": round(float(outliers.min()), 3) if len(outliers) > 0 else None,
        "outlier_max": round(float(outliers.max()), 3) if len(outliers) > 0 else None,
    }


def compute_correlations(df: pd.DataFrame, numeric_cols: list[str], top_n: int = 20) -> pd.DataFrame:
    """Compute pairwise correlations for numeric columns."""
    if len(numeric_cols) < 2:
        return pd.DataFrame()

    corr_matrix = df[numeric_cols].corr()

    # Extract top correlations (excluding self-correlations)
    correlations = []
    for i in range(len(numeric_cols)):
        for j in range(i + 1, len(numeric_cols)):
            correlations.append({
                "var1": numeric_cols[i],
                "var2": numeric_cols[j],
                "correlation": round(float(corr_matrix.iloc[i, j]), 4),
            })

    corr_df = pd.DataFrame(correlations)
    corr_df = corr_df.sort_values("correlation", key=abs, ascending=False).head(top_n)
    return corr_df


def analyze_categorical_signals(df: pd.DataFrame, categorical_cols: list[str]) -> dict[str, Any]:
    """Analyze categorical behavioral signals."""
    results = {}

    for col in categorical_cols[:20]:
        try:
            series = df[col].dropna()
            if len(series) == 0:
                continue

            # Convert unhashable types (lists, dicts) to strings
            try:
                value_counts = series.value_counts()
            except TypeError:
                value_counts = series.astype(str).value_counts()

            unique_count = len(value_counts)

            # Entropy as a measure of diversity
            probs = value_counts / value_counts.sum()
            entropy = -float(np.sum(probs * np.log2(probs + 1e-10)))

            results[col] = {
                "unique_values": unique_count,
                "entropy": round(entropy, 3),
                "top_5": value_counts.head(5).to_dict(),
                "concentration_top1_pct": round(float(value_counts.iloc[0] / len(series) * 100), 2) if len(value_counts) > 0 else 0,
            }
        except TypeError:
            # Skip columns that can't be processed as categorical
            pass

    return results


def run_behavioral_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Run complete behavioral signal analysis."""
    print("=" * 60)
    print("BEHAVIORAL SIGNAL ANALYSIS")
    print("=" * 60)

    # Detect behavioral signals
    behavioral_cols = detect_behavioral_signals(df)
    print(f"\nDetected {len(behavioral_cols)} behavioral signal columns:")
    for col in behavioral_cols[:20]:
        print(f"  - {col}")

    # Analyze numeric signals
    numeric_signals = [c for c in behavioral_cols if df[c].dtype in ["int64", "float64", "int32", "float32"]]
    print(f"\nNumeric behavioral signals: {len(numeric_signals)}")

    signal_stats = {}
    outlier_report = []

    for col in numeric_signals:
        stats = compute_distribution_stats(df[col])
        outliers = detect_outliers_iqr(df[col])
        signal_stats[col] = {
            "distribution": stats,
            "outliers": outliers,
        }

        outlier_report.append({
            "field": col,
            **outliers,
        })

        if stats["count"] > 0:
            print(f"\n  {col}:")
            print(f"    Mean: {stats['mean']}, Median: {stats['median']}, Std: {stats['std']}")
            print(f"    Range: [{stats['min']}, {stats['max']}]")
            print(f"    Outliers: {outliers['outlier_count']} ({outliers['outlier_pct']}%)")

    # Correlations
    print("\nComputing correlations...")
    corr_df = compute_correlations(df, numeric_signals)
    if not corr_df.empty:
        print("Top correlations:")
        for _, row in corr_df.head(10).iterrows():
            print(f"  {row['var1']} <-> {row['var2']}: {row['correlation']}")

    # Categorical signals
    categorical_signals = [c for c in behavioral_cols if df[c].dtype == "object"]
    cat_analysis = analyze_categorical_signals(df, categorical_signals)

    # Save behavioral signals report
    def _safe_nunique(s):
        try:
            return s.nunique()
        except TypeError:
            return len(s.dropna().astype(str).unique())
    behavioral_df = pd.DataFrame([{
        "field": col,
        "dtype": str(df[col].dtype),
        "unique_count": _safe_nunique(df[col]),
        "missing_pct": round(float(df[col].isna().sum() / len(df) * 100), 2),
        **(signal_stats[col]["distribution"] if col in signal_stats else {}),
    } for col in behavioral_cols])
    behavioral_df.to_csv(REPORTS_ANALYSIS_DIR / "behavioral_signals.csv", index=False)

    # Save outlier report
    if outlier_report:
        outlier_df = pd.DataFrame(outlier_report)
        outlier_df.to_csv(REPORTS_ANALYSIS_DIR / "anomaly_report.csv", index=False)

    return {
        "behavioral_columns": behavioral_cols,
        "numeric_signals": numeric_signals,
        "signal_statistics": signal_stats,
        "correlations": corr_df.to_dict(orient="records") if not corr_df.empty else [],
        "categorical_signals": cat_analysis,
        "outlier_report": outlier_report,
    }
