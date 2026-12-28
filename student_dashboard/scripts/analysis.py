"""
Runs the analytics layer. All SQL lives in sql/04_analysis_queries.sql
(plus the sp_at_risk_students stored procedure); this script only
executes it and saves the results to outputs/*.csv for the charts.
"""
import os
import warnings

import pandas as pd
from sqlalchemy import text

from sql_utils import BASE_DIR, get_connection, get_engine, load_named_queries

OUT_DIR = os.path.join(BASE_DIR, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

AT_RISK_THRESHOLD = 68
AT_RISK_LIMIT = 15


def call_at_risk_procedure(threshold, limit):
    """CALL sp_at_risk_students(threshold, limit) and return a DataFrame."""
    conn = get_connection()
    cursor = conn.cursor()
    try:
        cursor.callproc("sp_at_risk_students", (threshold, limit))
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            results = list(cursor.stored_results())
        for result in results:
            columns = [c[0] for c in result.description]
            return pd.DataFrame(result.fetchall(), columns=columns)
    finally:
        cursor.close()
        conn.close()
    return pd.DataFrame()


def main():
    engine = get_engine()
    queries = load_named_queries("04_analysis_queries.sql")

    results = {}
    for name, sql in queries.items():
        results[name] = pd.read_sql(text(sql), engine)

    results["at_risk_students"] = call_at_risk_procedure(AT_RISK_THRESHOLD, AT_RISK_LIMIT)

    for name, df in results.items():
        path = os.path.join(OUT_DIR, f"{name}.csv")
        df.to_csv(path, index=False)
        print(f"\n=== {name} ({len(df)} rows) -> outputs/{name}.csv ===")
        print(df.head(5).to_string(index=False))

    return results


if __name__ == "__main__":
    main()
