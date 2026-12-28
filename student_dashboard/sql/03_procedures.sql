-- ============================================================
-- 03_procedures.sql
-- Stored procedures. Statements are terminated with  //  (not ;)
-- because procedure bodies contain semicolons. The Python runner
-- (scripts/sql_utils.py) splits this file on that delimiter.
-- Usage from a MySQL shell:  CALL sp_at_risk_students(65, 20);
-- ============================================================

DROP PROCEDURE IF EXISTS sp_at_risk_students //

CREATE PROCEDURE sp_at_risk_students(IN p_threshold DECIMAL(5,2), IN p_limit INT)
BEGIN
    SELECT student_name,
           dept_name,
           ROUND(AVG(pct_score), 2)       AS avg_score,
           ROUND(AVG(attendance_pct), 2)  AS avg_attendance
    FROM v_performance
    GROUP BY student_id, student_name, dept_name
    HAVING AVG(pct_score) < p_threshold
    ORDER BY avg_score ASC
    LIMIT p_limit;
END //

DROP PROCEDURE IF EXISTS sp_department_report //

CREATE PROCEDURE sp_department_report(IN p_dept_code VARCHAR(10))
BEGIN
    SELECT semester_name,
           term_order,
           COUNT(DISTINCT student_id)                    AS active_students,
           ROUND(AVG(pct_score), 2)                      AS avg_score,
           ROUND(AVG(attendance_pct), 2)                 AS avg_attendance,
           ROUND(100 * SUM(grade <> 'F') / COUNT(*), 2)  AS pass_rate_pct
    FROM v_performance
    WHERE dept_code = p_dept_code
    GROUP BY semester_name, term_order
    ORDER BY term_order;
END //
