from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from autobench.analyzer import analyze_python_repository, generate_inventory_report
from autobench.baseline import verify_baseline
from autobench.feature_discovery import export_opportunities_report
from autobench.harbor_packager import package_all_tasks
from autobench.implementation import (
    TASK_IMPLEMENTATIONS,
    apply_task_solution,
    export_task_patch,
    setup_isolated_task_workspace,
)
from autobench.models import RepositoryConfig
from autobench.reporting import generate_final_report
from autobench.task_generator import TASKS, export_task_specifications
from autobench.task_quality import evaluate_all_tasks
from autobench.test_generator import generate_task_test_files
from autobench.validation import run_harbor_cli_validation, validate_all_tasks


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="autobench",
        description="AutoBench — Automated Coding Task Factory for Harbor 0.25.x Benchmarks",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # 1. baseline
    p_baseline = subparsers.add_parser("baseline", help="Clone, pin, install and verify upstream repository baseline")
    p_baseline.add_argument("--workspace", type=Path, default=Path("workspace"), help="Workspace root directory")
    p_baseline.add_argument("--reports", type=Path, default=Path("output/baseline"), help="Baseline reports directory")

    # 2. inspect
    p_inspect = subparsers.add_parser("inspect", help="Analyze repository with Python AST and catalog inventory")
    p_inspect.add_argument("--workspace", type=Path, default=Path("workspace"), help="Workspace root directory")
    p_inspect.add_argument("--output", type=Path, default=Path("output/analysis/repository-inventory.json"), help="Output path")

    # 3. discover
    p_discover = subparsers.add_parser("discover", help="Discover potential feature-development opportunities")
    p_discover.add_argument("--output", type=Path, default=Path("output/analysis/feature-opportunities.json"), help="Output path")

    # 4. generate
    p_generate = subparsers.add_parser("generate", help="Generate five distinct task specifications")
    p_generate.add_argument("--output-dir", type=Path, default=Path("output/task_specs"), help="Output directory")

    # 5. implement
    p_implement = subparsers.add_parser("implement", help="Implement the five tasks in isolated workspaces")
    p_implement.add_argument("--workspace", type=Path, default=Path("workspace"), help="Workspace root directory")
    p_implement.add_argument("--patches-dir", type=Path, default=Path("output/patches"), help="Patches output directory")

    # 6. test
    p_test = subparsers.add_parser("test", help="Run feature and regression tests for each task")
    p_test.add_argument("--workspace", type=Path, default=Path("workspace"), help="Workspace root directory")

    # 7. validate
    p_validate = subparsers.add_parser("validate", help="Run NOP and Oracle validation")
    p_validate.add_argument("--workspace", type=Path, default=Path("workspace"), help="Workspace root directory")
    p_validate.add_argument("--output", type=Path, default=Path("output/validation/validation-report.json"), help="Validation report output")

    # 8. package
    p_package = subparsers.add_parser("package", help="Generate Harbor task packages for all five tasks")
    p_package.add_argument("--output-dir", type=Path, default=Path("output/task_packages"), help="Packages output directory")
    p_package.add_argument("--workspace", type=Path, default=Path("workspace"), help="Workspace root directory")

    # 9. report
    p_report = subparsers.add_parser("report", help="Generate comprehensive final benchmark reports (JSON and Markdown)")
    p_report.add_argument("--output-dir", type=Path, default=Path("output/reports"), help="Reports output directory")

    # 10. run-all
    p_runall = subparsers.add_parser("run-all", help="Execute complete end-to-end task factory pipeline")
    p_runall.add_argument("--workspace", type=Path, default=Path("workspace"), help="Workspace root directory")
    p_runall.add_argument("--output-dir", type=Path, default=Path("output"), help="Output directory")

    args = parser.parse_args()

    try:
        if args.command == "baseline":
            report = verify_baseline(args.workspace, args.reports)
            if not report.passed:
                print("Baseline verification failed!", file=sys.stderr)
                sys.exit(1)
            print("Baseline verification successfully passed.")

        elif args.command == "inspect":
            checkout = args.workspace / "click"
            if not (checkout / ".git").exists():
                print(f"Repository not found at {checkout}. Run 'autobench baseline' first.", file=sys.stderr)
                sys.exit(1)
            inv = analyze_python_repository(checkout)
            generate_inventory_report(inv, args.output)

        elif args.command == "discover":
            export_opportunities_report(args.output)

        elif args.command == "generate":
            export_task_specifications(args.output_dir)

        elif args.command == "implement":
            baseline_checkout = args.workspace / "click"
            args.patches_dir.mkdir(parents=True, exist_ok=True)
            for t in TASKS:
                task_ws = args.workspace / "tasks" / t.task_id
                print(f"Creating isolated workspace for {t.task_id}...")
                setup_isolated_task_workspace(baseline_checkout, task_ws, t.task_id)
                apply_task_solution(t.task_id, task_ws)
                patch_file = args.patches_dir / f"{t.task_id}.patch"
                export_task_patch(task_ws, patch_file)
                print(f"Exported patch to {patch_file}")

        elif args.command == "test":
            baseline_checkout = args.workspace / "click"
            tasks_ws = args.workspace / "tasks"
            val_report = args.workspace.parent / "output" / "validation" / "validation-report.json"
            validate_all_tasks(baseline_checkout, tasks_ws, val_report)

        elif args.command == "validate":
            baseline_checkout = args.workspace / "click"
            tasks_ws = args.workspace / "tasks"
            val_report = args.output
            validate_all_tasks(baseline_checkout, tasks_ws, val_report)

        elif args.command == "package":
            baseline_checkout = args.workspace / "click"
            tasks_ws = args.workspace / "tasks"
            patches: dict[str, str] = {}
            for t in TASKS:
                task_ws = tasks_ws / t.task_id
                if not task_ws.exists():
                    setup_isolated_task_workspace(baseline_checkout, task_ws, t.task_id)
                    apply_task_solution(t.task_id, task_ws)
                patch = export_task_patch(task_ws, args.workspace / f"{t.task_id}.patch")
                patches[t.task_id] = patch

            packages = package_all_tasks(args.output_dir, patches)
            print(f"Successfully packaged {len(packages)} Harbor tasks.")

        elif args.command == "report":
            _run_reporting(args.output_dir)

        elif args.command == "run-all":
            run_full_pipeline(args.workspace, args.output_dir)

    except Exception as exc:
        print(f"Error during execution: {exc}", file=sys.stderr)
        sys.exit(1)


def _run_reporting(reports_dir: Path) -> None:
    base_file = Path("output/baseline/click-baseline.json")
    base_data = json.loads(base_file.read_text(encoding="utf-8")) if base_file.exists() else {}

    inv_file = Path("output/analysis/repository-inventory.json")
    inv_data = json.loads(inv_file.read_text(encoding="utf-8")) if inv_file.exists() else {}

    opp_file = Path("output/analysis/feature-opportunities.json")
    opp_data = json.loads(opp_file.read_text(encoding="utf-8")) if opp_file.exists() else []

    task_file = Path("output/task_specs/all_tasks.json")
    task_data = json.loads(task_file.read_text(encoding="utf-8")) if task_file.exists() else []

    qual_file = Path("output/reports/task-quality-report.json")
    qual_data = json.loads(qual_file.read_text(encoding="utf-8")) if qual_file.exists() else []

    val_file = Path("output/validation/validation-report.json")
    val_data = json.loads(val_file.read_text(encoding="utf-8")) if val_file.exists() else []

    pkg_dir = Path("output/task_packages")
    pkgs = [p for p in pkg_dir.iterdir() if p.is_dir()] if pkg_dir.exists() else []

    generate_final_report(
        base_data, inv_data, opp_data, task_data, qual_data, val_data, pkgs, reports_dir
    )


def run_full_pipeline(workspace: Path, output_dir: Path) -> None:
    print("==================================================================")
    print("       STARTING AUTOBENCH CODING TASK FACTORY PIPELINE            ")
    print("==================================================================")

    # 1. Baseline
    print("\n[Stage 1/9] Verifying Upstream Baseline...")
    base_rep = verify_baseline(workspace, output_dir / "baseline")
    if not base_rep.passed:
        raise RuntimeError("Baseline verification failed. Pipeline stopped.")

    # 2. Inspect / AST Analysis
    print("\n[Stage 2/9] Running AST Repository Analysis...")
    inv = analyze_python_repository(workspace / "click")
    inv_data = generate_inventory_report(inv, output_dir / "analysis" / "repository-inventory.json")

    # 3. Discover
    print("\n[Stage 3/9] Discovering Novel Feature Opportunities...")
    opp_data = export_opportunities_report(output_dir / "analysis" / "feature-opportunities.json")

    # 4. Generate Task Specs
    print("\n[Stage 4/9] Generating 5 Distinct Task Specifications...")
    task_specs = export_task_specifications(output_dir / "task_specs")

    # 5. Quality & Novelty Gate
    print("\n[Stage 5/9] Evaluating Quality & Novelty Gates...")
    qual_reports = evaluate_all_tasks(output_dir / "reports" / "task-quality-report.json")
    qual_data = [
        {
            "task_id": r.task_id,
            "total_score": r.total_score,
            "final_acceptance_status": r.final_acceptance_status,
            "criterion_scores": r.criterion_scores,
            "rejection_reasons": r.rejection_reasons,
        }
        for r in qual_reports
    ]

    # 6. Implementation & Isolated Workspaces
    print("\n[Stage 6/9] Implementing Tasks in Isolated Workspaces...")
    baseline_checkout = workspace / "click"
    tasks_ws = workspace / "tasks"
    patches_dir = output_dir / "patches"
    patches_dir.mkdir(parents=True, exist_ok=True)
    patches: dict[str, str] = {}

    for t in TASKS:
        task_ws = tasks_ws / t.task_id
        setup_isolated_task_workspace(baseline_checkout, task_ws, t.task_id)
        apply_task_solution(t.task_id, task_ws)
        patch = export_task_patch(task_ws, patches_dir / f"{t.task_id}.patch")
        patches[t.task_id] = patch

    # 7. Testing & Behavioral Validation (NOP and Oracle)
    print("\n[Stage 7/9] Running NOP & Oracle Behavioral Validations...")
    val_report_path = output_dir / "validation" / "validation-report.json"
    val_data = validate_all_tasks(baseline_checkout, tasks_ws, val_report_path)

    # 8. Harbor Packaging
    print("\n[Stage 8/9] Packaging Tasks in Harbor 0.25.x Format...")
    pkg_dir = output_dir / "task_packages"
    pkgs = package_all_tasks(pkg_dir, patches)

    # 9. Final Reporting
    print("\n[Stage 9/9] Generating Final Benchmark Reports...")
    base_file = output_dir / "baseline" / "click-baseline.json"
    base_json = json.loads(base_file.read_text(encoding="utf-8")) if base_file.exists() else {}

    generate_final_report(
        base_json, inv_data, opp_data, task_specs, qual_data, val_data, pkgs, output_dir / "reports"
    )

    print("\n==================================================================")
    print("       AUTOBENCH PIPELINE COMPLETED SUCCESSFULLY!                ")
    print("==================================================================")


if __name__ == "__main__":
    main()
