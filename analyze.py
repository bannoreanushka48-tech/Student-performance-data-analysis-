"""Student Academic Performance Analyzer.

Usage:
    python analyze.py                     # uses students.csv
    python analyze.py path/to/data.csv    # use your own dataset

Expected columns: student_id, name, subject score columns (see SUBJECTS),
plus optional class_section, study_hours, attendance_pct.
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # works in Colab, VS Code, and headless environments
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

SUBJECTS = ["math", "science", "english", "history", "computer"]
OUT_DIR = Path("output")


# ---------- 1. Load ----------
def load_data(path):
    df = pd.read_csv(path)
    missing_cols = [c for c in SUBJECTS if c not in df.columns]
    if missing_cols:
        raise ValueError(f"CSV is missing subject columns: {missing_cols}")
    return df


# ---------- 2. Missing values ----------
def missing_report(df):
    counts = df.isna().sum()
    report = pd.DataFrame({
        "missing": counts,
        "percent": (counts / len(df) * 100).round(2),
    })
    return report[report["missing"] > 0].sort_values("missing", ascending=False)


def clean(df):
    """Fill missing subject scores with that subject's median; keep a flag column."""
    df = df.copy()
    df["had_missing_scores"] = df[SUBJECTS].isna().any(axis=1)
    for col in SUBJECTS + ["study_hours", "attendance_pct"]:
        if col in df.columns:
            df[col] = df[col].fillna(df[col].median())
    return df


# ---------- 3. Averages and grades ----------
def assign_grade(score):
    bins = [-np.inf, 40, 50, 60, 70, 80, 90, np.inf]
    labels = ["F", "D", "C", "B", "B+", "A", "A+"]
    return pd.cut(score, bins=bins, labels=labels, right=False)


def add_metrics(df):
    df = df.copy()
    df["average"] = df[SUBJECTS].mean(axis=1).round(2)
    df["total"] = df[SUBJECTS].sum(axis=1).round(1)
    df["grade"] = assign_grade(df["average"])
    df["rank"] = df["average"].rank(ascending=False, method="min").astype(int)
    return df


# ---------- 4. Insights ----------
def insights(df):
    lines = []
    subj_means = df[SUBJECTS].mean().round(2)
    lines.append(f"Class average (overall): {df['average'].mean():.2f}")
    lines.append(f"Median average: {df['average'].median():.2f}  |  Std dev: {df['average'].std():.2f}")
    lines.append(f"Strongest subject: {subj_means.idxmax()} ({subj_means.max()})")
    lines.append(f"Weakest subject:   {subj_means.idxmin()} ({subj_means.min()})")

    pass_rate = (df["average"] >= 40).mean() * 100
    lines.append(f"Pass rate (avg >= 40): {pass_rate:.1f}%")

    top = df.nsmallest(5, "rank")[["name", "average", "grade"]]
    lines.append("\nTop 5 students:\n" + top.to_string(index=False))

    at_risk = df[df["average"] < 50]
    lines.append(f"\nAt-risk students (avg < 50): {len(at_risk)}")

    if "class_section" in df.columns:
        sec = df.groupby("class_section")["average"].mean().round(2)
        lines.append("\nAverage by section:\n" + sec.to_string())
    if "gender" in df.columns:
        g = df.groupby("gender")["average"].mean().round(2)
        lines.append("\nAverage by gender:\n" + g.to_string())

    for col in ["study_hours", "attendance_pct"]:
        if col in df.columns:
            r = np.corrcoef(df[col], df["average"])[0, 1]
            lines.append(f"Correlation of {col} with average: {r:.2f}")
    return "\n".join(lines)


# ---------- 5. Charts ----------
def make_charts(df, miss):
    OUT_DIR.mkdir(exist_ok=True)

    # Average score per subject
    fig, ax = plt.subplots(figsize=(7, 4))
    means = df[SUBJECTS].mean()
    bars = ax.bar(means.index, means.values, color="#4C72B0")
    ax.bar_label(bars, fmt="%.1f")
    ax.set(title="Average Score by Subject", ylabel="Score", ylim=(0, 100))
    fig.tight_layout(); fig.savefig(OUT_DIR / "avg_by_subject.png", dpi=150); plt.close(fig)

    # Grade distribution
    fig, ax = plt.subplots(figsize=(7, 4))
    order = ["F", "D", "C", "B", "B+", "A", "A+"]
    counts = df["grade"].value_counts().reindex(order, fill_value=0)
    bars = ax.bar(counts.index.astype(str), counts.values, color="#55A868")
    ax.bar_label(bars)
    ax.set(title="Grade Distribution", xlabel="Grade", ylabel="Students")
    fig.tight_layout(); fig.savefig(OUT_DIR / "grade_distribution.png", dpi=150); plt.close(fig)

    # Histogram of averages
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(df["average"], bins=15, color="#C44E52", edgecolor="white")
    ax.axvline(df["average"].mean(), color="black", linestyle="--", label="Mean")
    ax.set(title="Distribution of Student Averages", xlabel="Average score", ylabel="Students")
    ax.legend()
    fig.tight_layout(); fig.savefig(OUT_DIR / "average_histogram.png", dpi=150); plt.close(fig)

    # Study hours vs average
    if "study_hours" in df.columns:
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.scatter(df["study_hours"], df["average"], alpha=0.7, color="#8172B2")
        m, b = np.polyfit(df["study_hours"], df["average"], 1)
        xs = np.linspace(df["study_hours"].min(), df["study_hours"].max(), 50)
        ax.plot(xs, m * xs + b, color="black")
        ax.set(title="Study Hours vs Average Score", xlabel="Daily study hours", ylabel="Average")
        fig.tight_layout(); fig.savefig(OUT_DIR / "study_vs_average.png", dpi=150); plt.close(fig)

    # Missing values
    if not miss.empty:
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.barh(miss.index, miss["missing"], color="#DD8452")
        ax.set(title="Missing Values by Column", xlabel="Count")
        fig.tight_layout(); fig.savefig(OUT_DIR / "missing_values.png", dpi=150); plt.close(fig)


# ---------- Main ----------
def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "students.csv"
    df = load_data(path)
    print(f"Loaded {len(df)} rows, {df.shape[1]} columns from {path}\n")

    miss = missing_report(df)
    print("=== Missing values ===")
    print(miss.to_string() if not miss.empty else "None", "\n")

    df = add_metrics(clean(df))
    summary = insights(df)
    print("=== Insights ===")
    print(summary)

    OUT_DIR.mkdir(exist_ok=True)
    df.to_csv(OUT_DIR / "students_with_grades.csv", index=False)
    with open(OUT_DIR / "summary.txt", "w") as f:
        f.write("MISSING VALUES\n")
        f.write(miss.to_string() if not miss.empty else "None")
        f.write("\n\nINSIGHTS\n" + summary + "\n")

    make_charts(df, miss)
    print(f"\nSaved results and charts to ./{OUT_DIR}/")


if __name__ == "__main__":
    main()
