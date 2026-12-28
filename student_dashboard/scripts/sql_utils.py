"""
Helpers that let the Python layer *execute* the project's .sql files
instead of embedding SQL strings in Python:

  run_sql_file()      - run a script of statements (schema, views, procedures)
  load_named_queries()- parse a file of "-- name: x" tagged queries
  get_engine()        - SQLAlchemy engine for pandas
  get_connection()    - raw mysql.connector connection
"""
import os
import re

import mysql.connector
from sqlalchemy import create_engine

from db_config import DB_CONFIG

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQL_DIR = os.path.join(BASE_DIR, "sql")


def sql_path(filename):
    return os.path.join(SQL_DIR, filename)


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def get_engine():
    url = (f"mysql+mysqlconnector://{DB_CONFIG['user']}:{DB_CONFIG['password']}"
           f"@{DB_CONFIG['host']}/{DB_CONFIG['database']}")
    return create_engine(url)


def _strip_comment_lines(text):
    """Drop full-line '-- ...' comments so they don't end up in statements."""
    return "\n".join(
        line for line in text.splitlines() if not line.strip().startswith("--")
    )


def run_sql_file(filename, delimiter=";"):
    """Execute every statement in sql/<filename>, split on `delimiter`."""
    with open(sql_path(filename), "r") as f:
        text = _strip_comment_lines(f.read())

    conn = get_connection()
    cursor = conn.cursor()
    try:
        count = 0
        for statement in text.split(delimiter):
            statement = statement.strip()
            if statement:
                cursor.execute(statement)
                count += 1
        conn.commit()
    finally:
        cursor.close()
        conn.close()
    print(f"  ran {filename} ({count} statements)")


def load_named_queries(filename):
    """
    Parse a SQL file where each query is introduced by a line
    '-- name: some_name'. Returns {name: sql_text} (no trailing ';').
    """
    with open(sql_path(filename), "r") as f:
        text = f.read()

    queries = {}
    parts = re.split(r"^-- name:\s*(\w+)\s*$", text, flags=re.MULTILINE)
    # parts = [preamble, name1, body1, name2, body2, ...]
    for name, body in zip(parts[1::2], parts[2::2]):
        sql = _strip_comment_lines(body).strip().rstrip(";").strip()
        queries[name] = sql
    return queries
