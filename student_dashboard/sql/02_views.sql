-- ============================================================
-- 02_views.sql
-- Reporting views used by the analytics layer
-- ============================================================

-- Denormalized fact view: one row per (student, course, semester) result
CREATE OR REPLACE VIEW v_performance AS
SELECT
    ar.record_id,
    s.student_id,
    s.roll_number,
    CONCAT(s.first_name, ' ', s.last_name)            AS student_name,
    s.gender,
    d.dept_id,
    d.dept_name,
    d.dept_code,
    c.course_id,
    c.course_name,
    c.credits,
    sem.semester_name,
    sem.term_order,
    ar.marks_obtained,
    ar.max_marks,
    ROUND(ar.marks_obtained / ar.max_marks * 100, 2)  AS pct_score,
    ar.attendance_pct,
    ar.grade
FROM academic_records ar
JOIN students    s   ON ar.student_id  = s.student_id
JOIN departments d   ON s.dept_id      = d.dept_id
JOIN courses     c   ON ar.course_id   = c.course_id
JOIN semesters   sem ON ar.semester_id = sem.semester_id;

-- One row per student per semester (average across that semester's courses)
CREATE OR REPLACE VIEW v_student_semester AS
SELECT
    student_id,
    student_name,
    dept_name,
    term_order,
    semester_name,
    ROUND(AVG(pct_score), 2)       AS avg_score,
    ROUND(AVG(attendance_pct), 2)  AS avg_attendance,
    COUNT(*)                       AS courses_taken
FROM v_performance
GROUP BY student_id, student_name, dept_name, term_order, semester_name;
