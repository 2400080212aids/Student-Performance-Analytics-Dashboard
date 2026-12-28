# Student Performance Analytics Dashboard

End-to-end data pipeline: academic records are loaded into **MySQL**, analysed
with **SQL** (views, window functions, CTEs, stored procedures), and
visualised with **Python** (pandas + Matplotlib) into a faculty dashboard.

![Department performance](outputs/chart_dept_avg_score.png)

## Architecture

```
generate_data.py -> data/*.csv
        |
ingest_data.py   -> runs sql/01..03 (schema, views, procedures), bulk-loads CSVs
        |
data_quality.py  -> runs sql/05_data_quality_checks.sql (PASS/FAIL)
        |
analysis.py      -> runs sql/04_analysis_queries.sql + CALL sp_at_risk_students
        |
visualize.py     -> Matplotlib charts (outputs/*.png)
        |
build_dashboard.py -> outputs/dashboard.html
```

## Project layout

```
sql/
  01_schema.sql              tables, keys, CHECK constraints, indexes
  02_views.sql               v_performance, v_student_semester
  03_procedures.sql          sp_at_risk_students, sp_department_report
  04_analysis_queries.sql    named analytics queries (GROUP BY, RANK(), CTEs)
  05_data_quality_checks.sql orphan / range / duplicate / mismatch checks
scripts/
  db_config.py  sql_utils.py  generate_data.py  ingest_data.py
  data_quality.py  analysis.py  visualize.py  build_dashboard.py  run_pipeline.py
```

## Setup

```bash
pip install -r requirements.txt
```

Create the database and user (MySQL shell):

```sql
CREATE DATABASE student_performance;
CREATE USER 'dashboard_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON student_performance.* TO 'dashboard_user'@'localhost';
FLUSH PRIVILEGES;
```

Set credentials (see `.env.example`; never commit real passwords):

```bash
export DASH_DB_HOST=localhost
export DASH_DB_USER=dashboard_user
export DASH_DB_PASSWORD=your_password
export DASH_DB_NAME=student_performance
```

## Run

```bash
python scripts/run_pipeline.py            # everything, synthetic demo data
python scripts/run_pipeline.py --skip-generate   # your own CSVs in data/
```

Then open `outputs/dashboard.html`.

## Using the SQL directly

```bash
mysql -u dashboard_user -p student_performance < sql/01_schema.sql
mysql -u dashboard_user -p student_performance < sql/02_views.sql
```

```sql
CALL sp_at_risk_students(65, 20);     -- students averaging below 65%
CALL sp_department_report('CS');      -- semester-by-semester department report

SELECT dept_name, ROUND(AVG(pct_score), 2) AS avg_score
FROM v_performance
GROUP BY dept_name
ORDER BY avg_score DESC;
```

## SQL concepts used

- Normalised schema with foreign keys, `CHECK` constraints and indexes
- Reporting views that hide multi-table joins
- Window functions (`RANK() OVER`, `ROW_NUMBER() OVER`) and CTEs
- Stored procedures with parameters
- Data-quality assertions that gate the pipeline

## Sample results (synthetic data: 540 students, 9,498 records)

| Department | Avg score |
|---|---|
| Computer Science | 80.3% |
| Business Administration | 77.9% |
| Electronics & Communication | 75.2% |
| Civil Engineering | 73.2% |
| Mechanical Engineering | 71.3% |
| Mathematics | 67.5% |

Overall pass rate: 95.0%. Mathematics has the highest course fail rates.

## Using real data

Replace the CSVs in `data/` with your registrar/LMS export (same column
headers) and run `python scripts/run_pipeline.py --skip-generate`.
