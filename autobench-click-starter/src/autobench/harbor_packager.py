from __future__ import annotations

import json
from pathlib import Path
from typing import Any, List

from autobench.implementation import TASK_IMPLEMENTATIONS
from autobench.task_generator import TASKS, generate_task_instruction_markdown


def package_harbor_task(
    task_id: str,
    output_dir: Path,
    patch_content: str,
) -> Path:
    task_spec = next((t for t in TASKS if t.task_id == task_id), None)
    if not task_spec:
        raise ValueError(f"Unknown task_id: {task_id}")

    task_dir = output_dir / task_id
    task_dir.mkdir(parents=True, exist_ok=True)

    # 1. instruction.md
    instruction_path = task_dir / "instruction.md"
    instruction_path.write_text(generate_task_instruction_markdown(task_spec), encoding="utf-8")

    # 2. task.toml
    task_toml_path = task_dir / "task.toml"
    task_toml_content = f'''schema_version = "1.4"
artifacts = []

[task]
name = "innodata/{task_id}"
version = "1.0.0"
description = "{task_spec.title}"
authors = [{{name = "Innodata AI Benchmark Team", email = "benchmark@innodata.com"}}]
keywords = ["click", "cli", "python", "pytest", "{task_spec.subsystem}"]

[metadata]

[verifier]
timeout_sec = 600.0
environment_mode = "separate"
collect = []

[verifier.env]

[agent]
timeout_sec = 600.0

[environment]
network_mode = "no-network"
build_timeout_sec = 600.0
os = "linux"
mcp_servers = []

[environment.env]

[solution.env]
'''
    task_toml_path.write_text(task_toml_content, encoding="utf-8")

    # 3. environment/Dockerfile
    env_dir = task_dir / "environment"
    env_dir.mkdir(parents=True, exist_ok=True)
    dockerfile_content = '''FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Clone and checkout verified baseline commit
RUN git clone https://github.com/pallets/click.git /app \\
    && cd /app && git checkout --detach cf19179e8e2fd54c601378cec9e0d21bb12b6fb1

RUN pip install --no-cache-dir flit_core==3.11.0 pytest==8.4.1
RUN pip install --no-cache-dir --no-build-isolation -e .
'''
    (env_dir / "Dockerfile").write_text(dockerfile_content, encoding="utf-8")

    # 4. solution/
    sol_dir = task_dir / "solution"
    sol_dir.mkdir(parents=True, exist_ok=True)
    (sol_dir / "solution.patch").write_text(patch_content, encoding="utf-8")

    solve_sh_content = '''#!/bin/bash
set -e

# Apply reference solution patch
if [ -f /tests/solution.patch ]; then
    patch -p1 < /tests/solution.patch || git apply /tests/solution.patch
elif [ -f solution/solution.patch ]; then
    git apply solution/solution.patch
elif [ -f /app/solution.patch ]; then
    git apply /app/solution.patch
fi
'''
    (sol_dir / "solve.sh").write_text(solve_sh_content, encoding="utf-8")

    # 5. tests/
    tests_dir = task_dir / "tests"
    tests_dir.mkdir(parents=True, exist_ok=True)

    test_info = TASK_IMPLEMENTATIONS[task_id]
    test_file_rel = test_info["test_filename"].replace("tests/", "")
    (tests_dir / test_file_rel).write_text(test_info["test_code"], encoding="utf-8")
    (tests_dir / "solution.patch").write_text(patch_content, encoding="utf-8")

    # Test JSON lists
    (tests_dir / "fail_to_pass.json").write_text(
        json.dumps(task_spec.fail_to_pass_tests, indent=2), encoding="utf-8"
    )
    (tests_dir / "pass_to_pass.json").write_text(
        json.dumps(task_spec.pass_to_pass_tests, indent=2), encoding="utf-8"
    )

    # tests/Dockerfile
    test_dockerfile = '''FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends git patch && rm -rf /var/lib/apt/lists/*

WORKDIR /app

RUN pip install --no-cache-dir flit_core==3.11.0 pytest==8.4.1

COPY . /tests/
'''
    (tests_dir / "Dockerfile").write_text(test_dockerfile, encoding="utf-8")

    # tests/test.sh
    test_sh_content = f'''#!/bin/bash
mkdir -p /logs/verifier

echo "=== Running Feature Test Suite ({test_info['test_filename']}) ==="
if pytest -q /tests/{test_file_rel}; then
    echo "Feature tests PASSED"
    FEATURE_PASS=1
else
    echo "Feature tests FAILED"
    FEATURE_PASS=0
fi

echo "=== Running Selected Regression Tests ==="
if pytest -q tests/test_basic.py; then
    echo "Regression tests PASSED"
    REGRESSION_PASS=1
else
    echo "Regression tests FAILED"
    REGRESSION_PASS=0
fi

if [ $FEATURE_PASS -eq 1 ] && [ $REGRESSION_PASS -eq 1 ]; then
    echo "Task Passed: Full Reward"
    echo "1.0" > /logs/verifier/reward.txt
    exit 0
else
    echo "Task Incomplete or Failed: Zero Reward"
    echo "0.0" > /logs/verifier/reward.txt
    exit 0
fi
'''
    (tests_dir / "test.sh").write_text(test_sh_content, encoding="utf-8")

    print(f"Packaged Harbor task '{task_id}' in {task_dir}")
    return task_dir


def package_all_tasks(
    output_dir: Path,
    patches: dict[str, str],
) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    packaged_paths: list[Path] = []
    for task in TASKS:
        patch = patches.get(task.task_id, "")
        p = package_harbor_task(task.task_id, output_dir, patch)
        packaged_paths.append(p)
    return packaged_paths
