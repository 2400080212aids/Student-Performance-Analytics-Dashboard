-- ============================================================
-- 04_analysis_queries.sql
-- Named analytics queries. scripts/analysis.py loads this file and
-- runs each query by its  -- name:  tag, so the SQL stays in SQL.
-- You can also paste any of these straight into a MySQL client.
-- ============================================================

-- name: dept_summary
SELECT dept_name,
       COUNT(DISTINCT student_id)     AS num_students,
       ROUND(AVG(pct_score), 2)       AS avg_score,
       ROUND(AVG(attendance_pct), 2)  AS avg_attendance,
       ROUND(STDDEV(pct_score), 2)    AS score_stddev
FROM v_performance
GROUP BY dept_name
ORDER BY avg_score DESC;

-- name: semester_trend
SELECT dept_name,
       semester_name,
       term_order,
       ROUND(AVG(pct_score), 2) AS avg_score
FROM v_performance
GROUP BY dept_name, semester_name, term_order
ORDER BY term_order, dept_name;

-- name: grade_distribution
SELECT grade,
       COUNT(*) AS num_records
FROM v_performance
GROUP BY grade
ORDER BY FIELD(grade, 'A+', 'A', 'B', 'C', 'D', 'F');

-- name: attendance_vs_score
SELECT student_id,
       ROUND(AVG(attendance_pct), 2) AS avg_attendance,
       ROUND(AVG(pct_score), 2)      AS avg_score
FROM v_performance
GROUP BY student_id;

-- name: top_students
SELECT student_name,
       dept_name,
       ROUND(AVG(pct_score), 2) AS avg_score
FROM v_performance
GROUP BY student_id, student_name, dept_name
ORDER BY avg_score DESC
LIMIT 10;

-- name: dept_semester_rank
-- Window function: rank departments within each semester
SELECT semester_name,
       term_order,
       dept_name,
       avg_score,
       RANK() OVER (PARTITION BY term_order ORDER BY avg_score DESC) AS rank_in_semester
FROM (
    SELECT dept_name, semester_name, term_order,
           ROUND(AVG(pct_score), 2) AS avg_score
    FROM v_performance
    GROUP BY dept_name, semester_name, term_order
) AS dept_sem
ORDER BY term_order, rank_in_semester;

-- name: course_difficulty
-- Hardest courses: highest fail rate, then lowest average score
SELECT course_name,
       dept_name,
       COUNT(*)                                AS enrollments,
       ROUND(AVG(pct_score), 2)                AS avg_score,
       ROUND(100 * SUM(grade = 'F') / COUNT(*), 2) AS fail_rate_pct
FROM v_performance
GROUP BY course_id, course_name, dept_name
ORDER BY fail_rate_pct DESC, avg_score ASC
LIMIT 10;

-- name: most_improved_students
-- CTE + window functions: change between a student's first and last semester
WITH ranked AS (
    SELECT student_id, student_name, dept_name, term_order, avg_score,
           ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY term_order ASC)  AS rn_first,
           ROW_NUMBER() OVER (PARTITION BY student_id ORDER BY term_order DESC) AS rn_last
    FROM v_student_semester
)
SELECT f.student_name,
       f.dept_name,
       f.avg_score                          AS first_semester_score,
       l.avg_score                          AS last_semester_score,
       ROUND(l.avg_score - f.avg_score, 2)  AS improvement
FROM ranked f
JOIN ranked l
  ON f.student_id = l.student_id
 AND f.rn_first = 1
 AND l.rn_last  = 1
WHERE f.term_order <> l.term_order
ORDER BY improvement DESC
LIMIT 10;

-- name: gender_performance
SELECT gender,
       COUNT(DISTINCT student_id)  AS num_students,
       ROUND(AVG(pct_score), 2)    AS avg_score,
       ROUND(AVG(attendance_pct), 2) AS avg_attendance
FROM v_performance
GROUP BY gender
ORDER BY avg_score DESC;
