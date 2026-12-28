-- ============================================================
-- 05_data_quality_checks.sql
-- Each check returns a single number: the count of offending rows.
-- 0 = PASS. scripts/data_quality.py runs all of them after ingestion.
-- ============================================================

-- name: orphan_records_no_student
SELECT COUNT(*) AS bad_rows
FROM academic_records ar
LEFT JOIN students s ON ar.student_id = s.student_id
WHERE s.student_id IS NULL;

-- name: orphan_records_no_course
SELECT COUNT(*) AS bad_rows
FROM academic_records ar
LEFT JOIN courses c ON ar.course_id = c.course_id
WHERE c.course_id IS NULL;

-- name: marks_out_of_range
SELECT COUNT(*) AS bad_rows
FROM academic_records
WHERE marks_obtained < 0 OR marks_obtained > max_marks;

-- name: attendance_out_of_range
SELECT COUNT(*) AS bad_rows
FROM academic_records
WHERE attendance_pct < 0 OR attendance_pct > 100;

-- name: duplicate_student_course_semester
SELECT COUNT(*) AS bad_rows
FROM (
    SELECT student_id, course_id, semester_id
    FROM academic_records
    GROUP BY student_id, course_id, semester_id
    HAVING COUNT(*) > 1
) AS dupes;

-- name: grade_score_mismatch
-- A grade of F must correspond to a score below 50
SELECT COUNT(*) AS bad_rows
FROM v_performance
WHERE (grade = 'F' AND pct_score >= 50)
   OR (grade = 'A+' AND pct_score < 90);

-- name: students_without_records
SELECT COUNT(*) AS bad_rows
FROM students s
LEFT JOIN academic_records ar ON s.student_id = ar.student_id
WHERE ar.record_id IS NULL;
