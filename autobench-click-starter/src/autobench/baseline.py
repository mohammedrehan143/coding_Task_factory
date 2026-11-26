from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

from autobench.models import BaselineReport, CommandResult, RepositoryConfig


def run_command(command: list[str], cwd: Optional[Path] = None, env: Optional[dict] = None) -> CommandResult:
    start = time.monotonic()
    current_env = os.environ.copy()
    if env:
        current_env.update(env)
    cmd = list(command)
    if cmd and cmd[0] in ("python", "python3"):
        cmd[0] = sys.executable
    proc = subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        text=True,
        capture_output=True,
        check=False,
        env=current_env,
    )
    duration = round(time.monotonic() - start, 3)
    return CommandResult(
        command=cmd,
        returncode=proc.returncode,
        stdout=proc.stdout,
        stderr=proc.stderr,
        duration_seconds=duration,
    )


def parse_pytest_counts(output: str) -> dict[str, int]:
    counts: dict[str, int] = {
        "passed": 0,
        "failed": 0,
        "skipped": 0,
        "xfailed": 0,
        "xpassed": 0,
        "deselected": 0,
        "total": 0,
    }
    # Pattern e.g. "2350 passed, 108 skipped, 31000 deselected, 1 xfailed in 12.23s"
    patterns = {
        "passed": r"(\d+)\s+passed",
        "failed": r"(\d+)\s+failed",
        "skipped": r"(\d+)\s+skipped",
        "xfailed": r"(\d+)\s+xfailed",
        "xpassed": r"(\d+)\s+xpassed",
        "deselected": r"(\d+)\s+deselected",
    }
    for key, pattern in patterns.items():
        match = re.search(pattern, output)
        if match:
            counts[key] = int(match.group(1))
    counts["total"] = counts["passed"] + counts["failed"] + counts["skipped"] + counts["xfailed"] + counts["xpassed"]
    return counts


def verify_baseline(
    workspace: Path,
    report_dir: Path,
    config: Optional[RepositoryConfig] = None,
) -> BaselineReport:
    workspace.mkdir(parents=True, exist_ok=True)
    report_dir.mkdir(parents=True, exist_ok=True)

    if config is None:
        config_path = Path("config/repository.json")
        if config_path.exists():
            config_data = json.loads(config_path.read_text(encoding="utf-8"))
            config = RepositoryConfig.from_dict(config_data)
        else:
            config = RepositoryConfig(
                repository_name="pallets/click",
                repository_url="https://github.com/pallets/click.git",
                baseline_tag="8.5.1",
                baseline_sha="cf19179e8e2fd54c601378cec9e0d21bb12b6fb1",
                source_directory="src/click",
                test_directory="tests",
                python_version=sys.version.split()[0],
                test_command=["python", "-m", "pytest", "-q"],
                install_commands=[["python", "-m", "pip", "install", "-e", ".", "pytest"]],
            )

    checkout = workspace / "click"
    failures: list[str] = []

    # 1. Clone repository if not present
    if not (checkout / ".git").exists():
        print(f"Cloning {config.repository_url} into {checkout}...")
        clone = run_command(["git", "clone", config.repository_url, str(checkout)])
        if clone.returncode != 0:
            failures.append(f"Git clone failed: {clone.stderr.strip()}")
            return _create_failure_report(config, "", failures, report_dir)

    # 2. Fetch tags and checkout baseline commit in detached HEAD mode
    fetch = run_command(["git", "fetch", "--tags", "origin"], cwd=checkout)
    if fetch.returncode != 0:
        failures.append(f"Git fetch tags failed: {fetch.stderr.strip()}")

    checkout_res = run_command(["git", "checkout", "--detach", config.baseline_sha], cwd=checkout)
    if checkout_res.returncode != 0:
        failures.append(f"Git checkout failed: {checkout_res.stderr.strip()}")

    # 3. Verify resulting HEAD SHA
    head_res = run_command(["git", "rev-parse", "HEAD"], cwd=checkout)
    actual_sha = head_res.stdout.strip()
    if head_res.returncode != 0 or actual_sha != config.baseline_sha:
        failures.append(
            f"Commit mismatch: expected {config.baseline_sha}, got {actual_sha}"
        )

    # 4. Install repository's development dependencies
    install_results: list[CommandResult] = []
    install_passed = True
    for cmd in config.install_commands:
        res = run_command(cmd, cwd=checkout)
        install_results.append(res)
        if res.returncode != 0:
            install_passed = False
            failures.append(f"Dependency install failed ({' '.join(cmd)}): {res.stderr.strip()}")
            break

    # 5. Run complete test suite
    test_result_details: Optional[CommandResult] = None
    test_counts: dict[str, int] = {}
    test_passed = False
    if install_passed and not failures:
        test_result_details = run_command(config.test_command, cwd=checkout)
        test_counts = parse_pytest_counts(test_result_details.stdout + "\n" + test_result_details.stderr)
        if test_result_details.returncode == 0:
            test_passed = True
        else:
            failures.append(f"Test suite failed with exit code {test_result_details.returncode}")

    overall_passed = bool(
        actual_sha == config.baseline_sha
        and install_passed
        and test_passed
        and not failures
    )

    report = BaselineReport(
        repository_name=config.repository_name,
        repository_url=config.repository_url,
        version_tag=config.baseline_tag,
        expected_commit_sha=config.baseline_sha,
        actual_commit_sha=actual_sha,
        python_version=sys.version.split()[0],
        dependency_installation_status="success" if install_passed else "failed",
        test_command=config.test_command,
        test_result="passed" if test_passed else "failed",
        test_count=test_counts,
        failure_details=failures,
        timestamp=datetime.now(timezone.utc).isoformat(),
        passed=overall_passed,
        install_results=install_results,
        test_result_details=test_result_details,
    )

    _save_report(report, report_dir)
    return report


def _create_failure_report(
    config: RepositoryConfig,
    actual_sha: str,
    failures: list[str],
    report_dir: Path,
) -> BaselineReport:
    report = BaselineReport(
        repository_name=config.repository_name,
        repository_url=config.repository_url,
        version_tag=config.baseline_tag,
        expected_commit_sha=config.baseline_sha,
        actual_commit_sha=actual_sha,
        python_version=sys.version.split()[0],
        dependency_installation_status="failed",
        test_command=config.test_command,
        test_result="not_run",
        test_count={},
        failure_details=failures,
        timestamp=datetime.now(timezone.utc).isoformat(),
        passed=False,
    )
    _save_report(report, report_dir)
    return report


def _save_report(report: BaselineReport, report_dir: Path) -> None:
    payload = {
        "repository_name": report.repository_name,
        "repository_url": report.repository_url,
        "version_tag": report.version_tag,
        "expected_commit_sha": report.expected_commit_sha,
        "actual_commit_sha": report.actual_commit_sha,
        "python_version": report.python_version,
        "dependency_installation_status": report.dependency_installation_status,
        "test_command": report.test_command,
        "test_result": report.test_result,
        "test_count": report.test_count,
        "failure_details": report.failure_details,
        "timestamp": report.timestamp,
        "passed": report.passed,
        "install_results": [
            {
                "command": r.command,
                "returncode": r.returncode,
                "duration_seconds": r.duration_seconds,
            }
            for r in report.install_results
        ],
        "test_result_details": (
            {
                "command": report.test_result_details.command,
                "returncode": report.test_result_details.returncode,
                "duration_seconds": report.test_result_details.duration_seconds,
                "stdout_summary": report.test_result_details.stdout[-500:],
            }
            if report.test_result_details
            else None
        ),
    }

    out_file = report_dir / "click-baseline.json"
    out_file.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Saved baseline report to {out_file}")
    print(f"Baseline passed: {report.passed} (Commit: {report.actual_commit_sha})")
    if report.test_count:
        print(f"Test counts: {report.test_count}")
