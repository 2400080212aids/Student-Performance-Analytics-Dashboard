"""
Builds outputs/dashboard.html: a single self-contained page (charts are
embedded as base64) with KPI tiles and summary tables. Reads the CSVs
produced by analysis.py and the PNGs produced by visualize.py.
"""
import base64
import html
import os

import pandas as pd

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE_DIR, "outputs")


def img_b64(name):
    with open(os.path.join(OUT, name), "rb") as f:
        return base64.b64encode(f.read()).decode()


def rows_html(df, fmt):
    return "\n".join(fmt(r) for r in df.itertuples(index=False))


def main():
    dept = pd.read_csv(os.path.join(OUT, "dept_summary.csv"))
    grade = pd.read_csv(os.path.join(OUT, "grade_distribution.csv"))
    top = pd.read_csv(os.path.join(OUT, "top_students.csv"))
    risk = pd.read_csv(os.path.join(OUT, "at_risk_students.csv"))
    improved = pd.read_csv(os.path.join(OUT, "most_improved_students.csv"))
    hard = pd.read_csv(os.path.join(OUT, "course_difficulty.csv"))

    total_students = int(dept["num_students"].sum())
    overall_avg = round((dept["avg_score"] * dept["num_students"]).sum() / total_students, 1)
    overall_att = round((dept["avg_attendance"] * dept["num_students"]).sum() / total_students, 1)
    passed = grade.loc[grade["grade"] != "F", "num_records"].sum()
    pass_rate = round(100 * passed / grade["num_records"].sum(), 1)
    best_dept = html.escape(dept.iloc[0]["dept_name"])

    e = html.escape
    dept_rows = rows_html(dept, lambda r: (
        f"<tr><td>{e(r.dept_name)}</td><td>{r.num_students}</td><td>{r.avg_score:.1f}%</td>"
        f"<td>{r.avg_attendance:.1f}%</td><td>{r.score_stddev:.1f}</td></tr>"))
    risk_rows = rows_html(risk, lambda r: (
        f"<tr><td>{e(r.student_name)}</td><td>{e(r.dept_name)}</td>"
        f"<td>{r.avg_score:.1f}%</td><td>{r.avg_attendance:.1f}%</td></tr>"))
    improved_rows = rows_html(improved, lambda r: (
        f"<tr><td>{e(r.student_name)}</td><td>{e(r.dept_name)}</td>"
        f"<td>{r.first_semester_score:.1f}%</td><td>{r.last_semester_score:.1f}%</td>"
        f"<td>+{r.improvement:.1f}</td></tr>"))
    hard_rows = rows_html(hard.head(6), lambda r: (
        f"<tr><td>{e(r.course_name)}</td><td>{r.enrollments}</td>"
        f"<td>{r.avg_score:.1f}%</td><td>{r.fail_rate_pct:.1f}%</td></tr>"))

    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Student Performance Analytics Dashboard</title>
<style>
:root {{ --bg:#f5f7fa; --card:#fff; --ink:#1e293b; --muted:#64748b; --border:#e2e8f0; --good:#16a34a; --bad:#dc2626; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif; background:var(--bg); color:var(--ink); }}
header {{ background:linear-gradient(135deg,#1e3a8a,#2563eb); color:#fff; padding:28px 40px; }}
header h1 {{ margin:0 0 6px; font-size:26px; }} header p {{ margin:0; opacity:.9; font-size:14px; }}
.container {{ max-width:1200px; margin:0 auto; padding:28px 24px 60px; }}
.kpis {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:16px; margin-bottom:24px; }}
.kpi,.card {{ background:var(--card); border:1px solid var(--border); border-radius:12px; padding:18px; }}
.kpi .l {{ font-size:12px; color:var(--muted); text-transform:uppercase; letter-spacing:.04em; }}
.kpi .v {{ font-size:28px; font-weight:700; margin-top:4px; }}
.grid {{ display:grid; grid-template-columns:1fr 1fr; gap:20px; margin-bottom:20px; }}
.card h2 {{ font-size:16px; margin:0 0 12px; }} .card img {{ width:100%; height:auto; }}
table {{ width:100%; border-collapse:collapse; font-size:13px; }}
th,td {{ text-align:left; padding:7px 8px; border-bottom:1px solid var(--border); }}
th {{ color:var(--muted); font-size:11px; text-transform:uppercase; }}
@media (max-width:900px) {{ .grid {{ grid-template-columns:1fr; }} }}
</style></head><body>
<header><h1>Student Performance Analytics Dashboard</h1>
<p>MySQL &rarr; Python (pandas) &rarr; Matplotlib &middot; built from live database query results</p></header>
<div class="container">
<div class="kpis">
<div class="kpi"><div class="l">Students</div><div class="v">{total_students}</div></div>
<div class="kpi"><div class="l">Avg Score</div><div class="v">{overall_avg}%</div></div>
<div class="kpi"><div class="l">Avg Attendance</div><div class="v">{overall_att}%</div></div>
<div class="kpi"><div class="l">Pass Rate</div><div class="v" style="color:var(--good)">{pass_rate}%</div></div>
<div class="kpi"><div class="l">Top Department</div><div class="v" style="font-size:18px">{best_dept}</div></div>
<div class="kpi"><div class="l">At-Risk Students</div><div class="v" style="color:var(--bad)">{len(risk)}</div></div>
</div>
<div class="grid">
<div class="card"><h2>Average Score by Department</h2><img src="data:image/png;base64,{img_b64('chart_dept_avg_score.png')}" alt="Average score by department"></div>
<div class="card"><h2>Grade Distribution</h2><img src="data:image/png;base64,{img_b64('chart_grade_distribution.png')}" alt="Grade distribution"></div>
</div>
<div class="card" style="margin-bottom:20px"><h2>Performance Trend Across Semesters</h2><img src="data:image/png;base64,{img_b64('chart_semester_trend.png')}" alt="Semester trend"></div>
<div class="grid">
<div class="card"><h2>Attendance vs. Performance</h2><img src="data:image/png;base64,{img_b64('chart_attendance_vs_score.png')}" alt="Attendance vs score"></div>
<div class="card"><h2>Top 10 Students</h2><img src="data:image/png;base64,{img_b64('chart_top_students.png')}" alt="Top students"></div>
</div>
<div class="grid">
<div class="card"><h2>Department Summary</h2><table><tr><th>Department</th><th>Students</th><th>Avg Score</th><th>Attendance</th><th>Std Dev</th></tr>{dept_rows}</table></div>
<div class="card"><h2>At-Risk Students (avg &lt; 68%)</h2><table><tr><th>Name</th><th>Dept</th><th>Avg Score</th><th>Attendance</th></tr>{risk_rows}</table></div>
</div>
<div class="grid">
<div class="card"><h2>Most Improved Students</h2><table><tr><th>Name</th><th>Dept</th><th>First</th><th>Latest</th><th>Change</th></tr>{improved_rows}</table></div>
<div class="card"><h2>Hardest Courses (by fail rate)</h2><table><tr><th>Course</th><th>Enrolled</th><th>Avg</th><th>Fail rate</th></tr>{hard_rows}</table></div>
</div>
</div></body></html>"""

    path = os.path.join(OUT, "dashboard.html")
    with open(path, "w") as f:
        f.write(page)
    print(f"Dashboard written -> outputs/dashboard.html ({len(page) // 1024} KB)")


if __name__ == "__main__":
    main()
