"""
Generates realistic synthetic academic records (departments, students,
courses, semesters, and marks/attendance) and writes them out as CSVs
under data/. This stands in for a real Student Information System (SIS)
export -- in production you'd point ingest_data.py at your actual
registrar / LMS export instead of these files.
"""
import csv
import os
import random

from faker import Faker

random.seed(42)
fake = Faker()
Faker.seed(42)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

DEPARTMENTS = [
    ("Computer Science", "CS"),
    ("Electronics & Communication", "ECE"),
    ("Mechanical Engineering", "MECH"),
    ("Civil Engineering", "CIVIL"),
    ("Business Administration", "MBA"),
    ("Mathematics", "MATH"),
]

SEMESTERS = [
    ("Fall 2023", 1), ("Spring 2024", 2),
    ("Fall 2024", 3), ("Spring 2025", 4),
    ("Fall 2025", 5), ("Spring 2026", 6),
]

COURSES_PER_DEPT = 6
STUDENTS_PER_DEPT = 90  # ~540 students total

# Each department gets a slightly different "difficulty" and each has a
# realistic spread, so the resulting analytics show genuine variation
# instead of flat, uninteresting numbers.
DEPT_PERFORMANCE_PROFILE = {
    "CS": (78, 12),
    "ECE": (72, 14),
    "MECH": (68, 13),
    "CIVIL": (70, 15),
    "MBA": (75, 10),
    "MATH": (65, 16),
}


def write_csv(path, header, rows):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    print(f"  wrote {len(rows):>6} rows -> {os.path.basename(path)}")


def grade_for(pct):
    if pct >= 90: return "A+"
    if pct >= 80: return "A"
    if pct >= 70: return "B"
    if pct >= 60: return "C"
    if pct >= 50: return "D"
    return "F"


def main():
    print("Generating synthetic dataset...")

    # ---- departments.csv ----
    dept_rows = [(i + 1, name, code) for i, (name, code) in enumerate(DEPARTMENTS)]
    write_csv(os.path.join(DATA_DIR, "departments.csv"),
              ["dept_id", "dept_name", "dept_code"], dept_rows)

    # ---- semesters.csv ----
    sem_rows = [(i + 1, name, order) for i, (name, order) in enumerate(SEMESTERS)]
    write_csv(os.path.join(DATA_DIR, "semesters.csv"),
              ["semester_id", "semester_name", "term_order"], sem_rows)

    # ---- courses.csv ----
    course_rows = []
    course_id = 1
    dept_courses = {}
    for dept_id, (dept_name, dept_code) in enumerate(DEPARTMENTS, start=1):
        dept_courses[dept_id] = []
        for n in range(1, COURSES_PER_DEPT + 1):
            code = f"{dept_code}{100 + n}"
            name = f"{dept_name} Core Course {n}"
            credits = random.choice([3, 3, 4])
            course_rows.append((course_id, code, name, dept_id, credits))
            dept_courses[dept_id].append(course_id)
            course_id += 1
    write_csv(os.path.join(DATA_DIR, "courses.csv"),
              ["course_id", "course_code", "course_name", "dept_id", "credits"],
              course_rows)

    # ---- students.csv ----
    student_rows = []
    student_id = 1
    dept_students = {}
    for dept_id, (dept_name, dept_code) in enumerate(DEPARTMENTS, start=1):
        dept_students[dept_id] = []
        for n in range(STUDENTS_PER_DEPT):
            roll = f"{dept_code}{2023 - (n % 4)}{str(n).zfill(3)}"
            first, last = fake.first_name(), fake.last_name()
            gender = random.choice(["M", "F", "Other"])
            enroll_year = 2023 - (n % 4)
            student_rows.append((student_id, roll, first, last, gender, dept_id, enroll_year))
            dept_students[dept_id].append((student_id, enroll_year))
            student_id += 1
    write_csv(os.path.join(DATA_DIR, "students.csv"),
              ["student_id", "roll_number", "first_name", "last_name",
               "gender", "dept_id", "enrollment_year"],
              student_rows)

    # ---- academic_records.csv ----
    # Each active student takes ~3 courses from their department per semester
    # they're enrolled in (based on enrollment year vs semester).
    record_rows = []
    record_id = 1
    for dept_id, (dept_name, dept_code) in enumerate(DEPARTMENTS, start=1):
        mean, std = DEPT_PERFORMANCE_PROFILE[dept_code]
        # slight improvement trend semester over semester (realistic: cohort effects)
        for sem_id, (sem_name, term_order) in enumerate(SEMESTERS, start=1):
            trend_bump = (term_order - 1) * 1.2
            for (sid, enroll_year) in dept_students[dept_id]:
                # a student only has records for semesters after enrollment
                # and drops out with small probability over time (attrition)
                sem_year = 2023 + (term_order - 1) // 2
                if sem_year < enroll_year:
                    continue
                if random.random() < 0.03:  # occasional missed semester
                    continue
                courses_taken = random.sample(dept_courses[dept_id], k=min(3, COURSES_PER_DEPT))
                for cid in courses_taken:
                    base = random.gauss(mean + trend_bump, std)
                    pct = max(20, min(99, base))
                    marks = round(pct, 2)
                    attendance = max(40, min(100, random.gauss(82, 10)))
                    grade = grade_for(marks)  # grade from the stored (rounded) marks
                    record_rows.append((record_id, sid, cid, sem_id, marks, 100.00,
                                         round(attendance, 2), grade))
                    record_id += 1

    write_csv(os.path.join(DATA_DIR, "academic_records.csv"),
              ["record_id", "student_id", "course_id", "semester_id",
               "marks_obtained", "max_marks", "attendance_pct", "grade"],
              record_rows)

    print(f"\nDone. {len(student_rows)} students, {len(record_rows)} academic records generated.")


if __name__ == "__main__":
    main()
