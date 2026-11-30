"""Load the data, then build and test the dbt models."""
import argparse
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--fixture", action="store_true")
    group.add_argument("--archive", type=Path)
    args = parser.parse_args()
    command = [sys.executable, "scripts/ingest.py"]
    if args.fixture:
        command.append("--fixture")
    if args.archive:
        command.extend(["--archive", str(args.archive.resolve())])
    # Remove the success marker before changing any tables.
    marker = ROOT / "data/build.ok"
    marker.unlink(missing_ok=True)
    subprocess.run(command, cwd=ROOT, check=True)
    subprocess.run(["dbt", "build", "--profiles-dir", "."], cwd=ROOT, check=True)
    subprocess.run([sys.executable, "scripts/check_results.py"], cwd=ROOT, check=True)
    marker.write_text("Build and checks passed.\n", encoding="utf-8")
    print("Data is ready. Start the dashboard with: python -m streamlit run dashboard.py")

if __name__ == "__main__":
    main()
