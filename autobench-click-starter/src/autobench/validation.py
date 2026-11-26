from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

from autobench.baseline import parse_pytest_counts, run_command
from autobench.implementation import (
    TASK_IMPLEMENTATIONS,
    apply_task_solution,
    export_task_patch,
    setup_isolated_task_workspace,
)
from autobench.models import ValidationResult
from autobench.task_generator import TASKS


def run_native_validation(
    task_id: str,
    baseline_root: Path,
    tasks_workspace_dir: Path,
) -> dict[str, Any]:
    task_info = TASK_IMPLEMENTATIONS[task_id]
    test_rel = task_info["test_filename"]
    # PYTHONPATH will be set dynamically per workspace

    # ----------------------------------------------------
    # 1. NOP Validation
    # ----------------------------------------------------
    nop_workspace = tasks_workspace_dir / f"{task_id}-nop"
    setup_isolated_task_workspace(baseline_root, nop_workspace, task_id)

    # Place the feature test in the pristine baseline workspace
    test_path = nop_workspace / test_rel
    test_path.parent.mkdir(parents=True, exist_ok=True)
    test_path.write_text(task_info["test_code"], encoding="utf-8")

    nop_start = time.monotonic()
    nop_res = run_command(["python", "-m", "pytest", "-q", test_rel], cwd=nop_workspace, env={"PYTHONPATH": str((nop_workspace / "src").resolve())})
    nop_duration = round(time.monotonic() - nop_start, 3)

    # Feature tests must FAIL on unmodified baseline
    nop_failed_as_expected = nop_res.returncode != 0
    nop_reward = 0.0 if nop_failed_as_expected else 1.0
    nop_passed = bool(nop_failed_as_expected and nop_reward == 0.0)

    # ----------------------------------------------------
    # 2. Oracle Validation
    # ----------------------------------------------------
    oracle_workspace = tasks_workspace_dir / f"{task_id}-oracle"
    setup_isolated_task_workspace(baseline_root, oracle_workspace, task_id)

    # Apply reference solution
    apply_task_solution(task_id, oracle_workspace)

    # Place feature test
    test_path_oracle = oracle_workspace / test_rel
    test_path_oracle.parent.mkdir(parents=True, exist_ok=True)
    test_path_oracle.write_text(task_info["test_code"], encoding="utf-8")

    oracle_start = time.monotonic()
    oracle_res = run_command(["python", "-m", "pytest", "-q", test_rel], cwd=oracle_workspace, env={"PYTHONPATH": str((oracle_workspace / "src").resolve())})
    oracle_duration = round(time.monotonic() - oracle_start, 3)

    # Run core regression tests
    reg_start = time.monotonic()
    reg_res = run_command(
        ["python", "-m", "pytest", "-q", "tests/test_basic.py", "tests/test_options.py", "tests/test_commands.py"],
        cwd=oracle_workspace,
        env={"PYTHONPATH": str((oracle_workspace / "src").resolve())},
    )
    reg_duration = round(time.monotonic() - reg_start, 3)

    oracle_feature_pass = oracle_res.returncode == 0
    oracle_reg_pass = reg_res.returncode == 0
    oracle_passed = bool(oracle_feature_pass and oracle_reg_pass)
    oracle_reward = 1.0 if oracle_passed else 0.0

    # Export clean patch
    patch_text = export_task_patch(oracle_workspace, tasks_workspace_dir / f"{task_id}.patch")

    return {
        "task_id": task_id,
        "nop": {
            "mode": "nop",
            "passed": nop_passed,
            "reward": nop_reward,
            "expected_reward": 0.0,
            "feature_tests_failed_as_expected": nop_failed_as_expected,
            "returncode": nop_res.returncode,
            "stdout_summary": (nop_res.stdout + nop_res.stderr)[-300:],
            "duration_seconds": nop_duration,
        },
        "oracle": {
            "mode": "oracle",
            "passed": oracle_passed,
            "reward": oracle_reward,
            "expected_reward": 1.0,
            "feature_tests_passed": oracle_feature_pass,
            "regression_tests_passed": oracle_reg_pass,
            "returncode": oracle_res.returncode,
            "stdout_summary": oracle_res.stdout[-300:] if oracle_res.stdout else oracle_res.stderr[-300:],
            "duration_seconds": oracle_duration,
        },
        "patch_length_lines": len(patch_text.splitlines()),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def run_harbor_cli_validation(
    task_dir: Path,
    output_dir: Path,
    mode: str,
    harbor_bin: Optional[Path] = None,
) -> ValidationResult:
    if harbor_bin is None:
        harbor_bin = Path(".venv/Scripts/harbor.exe")
        if not harbor_bin.exists():
            harbor_bin = Path("harbor")

    out_mode_dir = output_dir / mode
    out_mode_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        str(harbor_bin),
        "run",
        "-p",
        str(task_dir),
        "-a",
        mode,
        "-k",
        "1",
        "-o",
        str(out_mode_dir),
        "--no-delete",
        "-y",
    ]

    start = time.monotonic()
    res = run_command(cmd)
    duration = round(time.monotonic() - start, 3)

    expected_reward = 0.0 if mode == "nop" else 1.0
    reward = 0.0
    passed = False

    reward_file = out_mode_dir / "reward.txt"
    if reward_file.exists():
        try:
            reward = float(reward_file.read_text().strip())
            passed = (reward == expected_reward)
        except Exception:
            pass
    elif res.returncode == 0:
        for p in out_mode_dir.rglob("reward.txt"):
            try:
                reward = float(p.read_text().strip())
                passed = (reward == expected_reward)
                break
            except Exception:
                pass

    return ValidationResult(
        task_id=task_dir.name,
        mode=mode,
        command=cmd,
        returncode=res.returncode,
        reward=reward,
        expected_reward=expected_reward,
        passed=passed,
        test_summary=res.stdout[-300:] if res.stdout else res.stderr[-300:],
        stdout=res.stdout,
        stderr=res.stderr,
        duration_seconds=duration,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


def validate_all_tasks(
    baseline_root: Path,
    tasks_workspace_dir: Path,
    output_report_path: Path,
) -> list[dict[str, Any]]:
    output_report_path.parent.mkdir(parents=True, exist_ok=True)
    results = []

    for task in TASKS:
        print(f"Validating {task.task_id} (NOP and Oracle)...")
        res = run_native_validation(task.task_id, baseline_root, tasks_workspace_dir)
        results.append(res)
        print(f"  NOP passed: {res['nop']['passed']} (reward {res['nop']['reward']})")
        print(f"  Oracle passed: {res['oracle']['passed']} (reward {res['oracle']['reward']})")

    output_report_path.write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"Validation reports saved to {output_report_path}")
    return results
