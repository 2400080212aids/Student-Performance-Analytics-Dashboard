"""
Ingestion pipeline:
  1. Executes sql/01_schema.sql, 02_views.sql, 03_procedures.sql
  2. Bulk-loads the CSVs in data/ into MySQL with batched, parameterized
     executemany() calls (safe against SQL injection).
"""
import csv
import os
import sys

import mysql.connector

from sql_utils import BASE_DIR, get_connection, run_sql_file

DATA_DIR = os.path.join(BASE_DIR, "data")
BATCH_SIZE = 1000

# (csv file, table, columns) in foreign-key-safe load order
LOAD_PLAN = [
    ("departments.csv", "departments", ["dept_id", "dept_name", "dept_code"]),
    ("semesters.csv", "semesters", ["semester_id", "semester_name", "term_order"]),
    ("courses.csv", "courses",
     ["course_id", "course_code", "course_name", "dept_id", "credits"]),
    ("students.csv", "students",
     ["student_id", "roll_number", "first_name", "last_name",
      "gender", "dept_id", "enrollment_year"]),
    ("academic_records.csv", "academic_records",
     ["record_id", "student_id", "course_id", "semester_id",
      "marks_obtained", "max_marks", "attendance_pct", "grade"]),
]


def apply_sql_objects():
    print("Applying SQL objects...")
    run_sql_file("01_schema.sql")
    run_sql_file("02_views.sql")
    run_sql_file("03_procedures.sql", delimiter="//")


def load_csv(cursor, filename, table, columns):
    with open(os.path.join(DATA_DIR, filename), newline="") as f:
        reader = csv.reader(f)
        next(reader)  # header
        rows = list(reader)

    placeholders = ", ".join(["%s"] * len(columns))
    insert_sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"

    for i in range(0, len(rows), BATCH_SIZE):
        cursor.executemany(insert_sql, rows[i:i + BATCH_SIZE])
    print(f"  loaded {len(rows):>6} rows -> {table}")


def main():
    apply_sql_objects()

    print("Loading data...")
    conn = get_connection()
    cursor = conn.cursor()
    try:
        for filename, table, columns in LOAD_PLAN:
            load_csv(cursor, filename, table, columns)
        conn.commit()
    except mysql.connector.Error as err:
        conn.rollback()
        print(f"Ingestion failed, rolled back: {err}", file=sys.stderr)
        raise
    finally:
        cursor.close()
        conn.close()

    print("Ingestion complete.")


if __name__ == "__main__":
    main()
