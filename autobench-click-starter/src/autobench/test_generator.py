from __future__ import annotations

import json
from pathlib import Path
from typing import Any, List

from autobench.task_generator import TASKS


def generate_task_test_files(tasks_output_dir: Path) -> dict[str, dict[str, list[str]]]:
    """Generates fail_to_pass.json and pass_to_pass.json for each task directory."""
    result: dict[str, dict[str, list[str]]] = {}

    for task in TASKS:
        task_dir = tasks_output_dir / task.task_id
        tests_dir = task_dir / "tests"
        tests_dir.mkdir(parents=True, exist_ok=True)

        f2p_path = tests_dir / "fail_to_pass.json"
        p2p_path = tests_dir / "pass_to_pass.json"

        f2p_path.write_text(json.dumps(task.fail_to_pass_tests, indent=2), encoding="utf-8")
        p2p_path.write_text(json.dumps(task.pass_to_pass_tests, indent=2), encoding="utf-8")

        result[task.task_id] = {
            "fail_to_pass": task.fail_to_pass_tests,
            "pass_to_pass": task.pass_to_pass_tests,
        }

    return result
