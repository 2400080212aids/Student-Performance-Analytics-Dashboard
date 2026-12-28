-- ============================================================
-- 01_schema.sql
-- Student Performance Analytics Dashboard - table definitions
-- Target: MySQL 8.0+ / MariaDB 10.5+
-- ============================================================

DROP VIEW  IF EXISTS v_student_semester;
DROP VIEW  IF EXISTS v_performance;
DROP TABLE IF EXISTS academic_records;
DROP TABLE IF EXISTS courses;
DROP TABLE IF EXISTS semesters;
DROP TABLE IF EXISTS students;
DROP TABLE IF EXISTS departments;

CREATE TABLE departments (
    dept_id      INT AUTO_INCREMENT PRIMARY KEY,
    dept_name    VARCHAR(100) NOT NULL UNIQUE,
    dept_code    VARCHAR(10)  NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE students (
    student_id      INT AUTO_INCREMENT PRIMARY KEY,
    roll_number     VARCHAR(20) NOT NULL UNIQUE,
    first_name      VARCHAR(50) NOT NULL,
    last_name       VARCHAR(50) NOT NULL,
    gender          ENUM('M','F','Other') NOT NULL,
    dept_id         INT NOT NULL,
    enrollment_year YEAR NOT NULL,
    CONSTRAINT fk_students_dept FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
) ENGINE=InnoDB;

CREATE TABLE semesters (
    semester_id     INT AUTO_INCREMENT PRIMARY KEY,
    semester_name   VARCHAR(20) NOT NULL,   -- e.g. 'Fall 2023'
    term_order      INT NOT NULL UNIQUE     -- 1,2,3... chronological sort key
) ENGINE=InnoDB;

CREATE TABLE courses (
    course_id       INT AUTO_INCREMENT PRIMARY KEY,
    course_code     VARCHAR(20) NOT NULL UNIQUE,
    course_name     VARCHAR(150) NOT NULL,
    dept_id         INT NOT NULL,
    credits         TINYINT NOT NULL DEFAULT 3,
    CONSTRAINT fk_courses_dept FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
) ENGINE=InnoDB;

CREATE TABLE academic_records (
    record_id       INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT NOT NULL,
    course_id       INT NOT NULL,
    semester_id     INT NOT NULL,
    marks_obtained  DECIMAL(5,2) NOT NULL,
    max_marks       DECIMAL(5,2) NOT NULL DEFAULT 100.00,
    attendance_pct  DECIMAL(5,2) NOT NULL,
    grade           VARCHAR(2) NOT NULL,
    CONSTRAINT fk_rec_student  FOREIGN KEY (student_id)  REFERENCES students(student_id),
    CONSTRAINT fk_rec_course   FOREIGN KEY (course_id)   REFERENCES courses(course_id),
    CONSTRAINT fk_rec_semester FOREIGN KEY (semester_id) REFERENCES semesters(semester_id),
    CONSTRAINT chk_marks_range CHECK (marks_obtained >= 0 AND marks_obtained <= max_marks),
    CONSTRAINT chk_attendance  CHECK (attendance_pct >= 0 AND attendance_pct <= 100),
    INDEX idx_rec_student  (student_id),
    INDEX idx_rec_course   (course_id),
    INDEX idx_rec_semester (semester_id),
    INDEX idx_rec_grade    (grade)
) ENGINE=InnoDB;
