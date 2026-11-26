from pathlib import Path
from autobench.baseline import verify_baseline

if __name__ == "__main__":
    report = verify_baseline(Path("./workspace"), Path("./artifacts/baseline"))
    raise SystemExit(0 if report.passed else 1)
