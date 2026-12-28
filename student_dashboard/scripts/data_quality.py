"""
Runs sql/05_data_quality_checks.sql after ingestion. Each check counts
offending rows; zero means PASS. Exits non-zero if any check fails so it
can gate a CI job or scheduled pipeline.
"""
import sys

import pandas as pd
from sqlalchemy import text

from sql_utils import get_engine, load_named_queries


def main():
    engine = get_engine()
    checks = load_named_queries("05_data_quality_checks.sql")

    failed = 0
    print("Data quality checks:")
    for name, sql in checks.items():
        bad_rows = int(pd.read_sql(text(sql), engine).iloc[0, 0])
        status = "PASS" if bad_rows == 0 else "FAIL"
        if bad_rows:
            failed += 1
        print(f"  [{status}] {name:<36} offending rows: {bad_rows}")

    print(f"\n{len(checks) - failed}/{len(checks)} checks passed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
