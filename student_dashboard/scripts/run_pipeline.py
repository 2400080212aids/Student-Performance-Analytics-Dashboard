"""
Runs the whole pipeline in order with one command:

    python run_pipeline.py              # synthetic demo data
    python run_pipeline.py --skip-generate   # use your own CSVs already in data/

Requires a running MySQL server and the DASH_DB_* environment variables
(see README).
"""
import argparse
import os
import subprocess
import sys

SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))

STEPS = [
    ("generate_data.py", "Generate sample data"),
    ("ingest_data.py", "Create schema + load into MySQL"),
    ("data_quality.py", "Run data-quality checks"),
    ("analysis.py", "Run SQL analytics"),
    ("visualize.py", "Render Matplotlib charts"),
    ("build_dashboard.py", "Build HTML dashboard"),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-generate", action="store_true",
                        help="skip synthetic data generation (use your own CSVs)")
    args = parser.parse_args()

    for script, label in STEPS:
        if args.skip_generate and script == "generate_data.py":
            continue
        print(f"\n{'=' * 60}\n>> {label}  ({script})\n{'=' * 60}")
        result = subprocess.run([sys.executable, os.path.join(SCRIPTS_DIR, script)],
                                cwd=SCRIPTS_DIR)
        if result.returncode != 0:
            print(f"\nStopped: {script} failed (exit {result.returncode})")
            sys.exit(result.returncode)

    print("\nPipeline finished. Open outputs/dashboard.html in your browser.")


if __name__ == "__main__":
    main()
