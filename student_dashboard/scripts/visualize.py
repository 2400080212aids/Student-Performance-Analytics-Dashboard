"""
Builds all the matplotlib visuals for the dashboard from the CSVs that
analysis.py produced. Kept separate from analysis.py so charts can be
regenerated (e.g. re-styled) without re-querying the database.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE_DIR, "outputs")

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#444444",
    "axes.grid": True,
    "grid.color": "#e0e0e0",
    "grid.linewidth": 0.6,
    "font.size": 11,
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
})

PALETTE = ["#2563eb", "#f97316", "#16a34a", "#dc2626", "#9333ea", "#0891b2"]


def dept_avg_score_chart():
    df = pd.read_csv(os.path.join(OUT_DIR, "dept_summary.csv")).sort_values("avg_score")
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.barh(df["dept_name"], df["avg_score"], color=PALETTE[0])
    ax.bar_label(bars, fmt="%.1f", padding=4)
    ax.set_xlabel("Average Score (%)")
    ax.set_title("Average Academic Performance by Department")
    ax.set_xlim(0, 100)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "chart_dept_avg_score.png"), dpi=150)
    plt.close(fig)


def semester_trend_chart():
    df = pd.read_csv(os.path.join(OUT_DIR, "semester_trend.csv"))
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for i, (dept, sub) in enumerate(df.groupby("dept_name")):
        sub = sub.sort_values("term_order")
        ax.plot(sub["semester_name"], sub["avg_score"], marker="o",
                label=dept, color=PALETTE[i % len(PALETTE)], linewidth=2)
    ax.set_ylabel("Average Score (%)")
    ax.set_title("Department Performance Trend Across Semesters")
    ax.legend(loc="upper left", bbox_to_anchor=(1.02, 1), fontsize=9)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "chart_semester_trend.png"), dpi=150)
    plt.close(fig)


def grade_distribution_chart():
    df = pd.read_csv(os.path.join(OUT_DIR, "grade_distribution.csv"))
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    colors = ["#16a34a", "#4ade80", "#2563eb", "#f97316", "#dc2626", "#7f1d1d"]
    ax.pie(df["num_records"], labels=df["grade"], autopct="%1.1f%%",
           colors=colors[:len(df)], startangle=90,
           wedgeprops={"edgecolor": "white", "linewidth": 1.5})
    ax.set_title("Overall Grade Distribution")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "chart_grade_distribution.png"), dpi=150)
    plt.close(fig)


def attendance_vs_score_chart():
    df = pd.read_csv(os.path.join(OUT_DIR, "attendance_vs_score.csv"))
    fig, ax = plt.subplots(figsize=(7.5, 5.5))
    ax.scatter(df["avg_attendance"], df["avg_score"], alpha=0.35,
               s=18, color=PALETTE[3])
    corr = df["avg_attendance"].corr(df["avg_score"])
    z = df[["avg_attendance", "avg_score"]].dropna()
    if len(z) > 1:
        coeffs = pd.Series(z["avg_score"]).values
        import numpy as np
        m, b = np.polyfit(z["avg_attendance"], z["avg_score"], 1)
        xs = np.linspace(z["avg_attendance"].min(), z["avg_attendance"].max(), 50)
        ax.plot(xs, m * xs + b, color="#111827", linewidth=2, linestyle="--",
                label=f"trend (r={corr:.2f})")
        ax.legend()
    ax.set_xlabel("Average Attendance (%)")
    ax.set_ylabel("Average Score (%)")
    ax.set_title("Attendance vs. Academic Performance")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "chart_attendance_vs_score.png"), dpi=150)
    plt.close(fig)


def top_students_chart():
    df = pd.read_csv(os.path.join(OUT_DIR, "top_students.csv")).sort_values("avg_score")
    fig, ax = plt.subplots(figsize=(8, 5.5))
    bars = ax.barh(df["student_name"] + "  (" + df["dept_name"] + ")",
                    df["avg_score"], color=PALETTE[2])
    ax.bar_label(bars, fmt="%.1f", padding=4)
    ax.set_xlabel("Average Score (%)")
    ax.set_title("Top 10 Performing Students")
    ax.set_xlim(0, 100)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT_DIR, "chart_top_students.png"), dpi=150)
    plt.close(fig)


def main():
    dept_avg_score_chart()
    semester_trend_chart()
    grade_distribution_chart()
    attendance_vs_score_chart()
    top_students_chart()
    print("All charts saved to outputs/")


if __name__ == "__main__":
    main()
