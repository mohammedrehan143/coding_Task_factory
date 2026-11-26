from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class RepositoryConfig:
    repository_name: str
    repository_url: str
    baseline_tag: str
    baseline_sha: str
    source_directory: str
    test_directory: str
    python_version: str
    test_command: list[str]
    install_commands: list[list[str]] = field(default_factory=list)
    harbor_version_requirement: str = "0.25.*"
    task_count: int = 5
    workspace_directory: str = "workspace"
    output_directory: str = "output"
    license: str = "BSD-3-Clause"
    baseline_status: str = "NOT_YET_EXECUTED"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> RepositoryConfig:
        return cls(
            repository_name=data.get("repository_name", data.get("name", "pallets/click")),
            repository_url=data.get("repository_url", data.get("clone_url", "")),
            baseline_tag=data.get("baseline_tag", data.get("release_tag", "")),
            baseline_sha=data.get("baseline_sha", data.get("base_commit", "")),
            source_directory=data.get("source_directory", data.get("source_root", "src/click")),
            test_directory=data.get("test_directory", data.get("test_root", "tests")),
            python_version=data.get("python_version", data.get("python_requires", ">=3.10")),
            test_command=data.get("test_command", ["python", "-m", "pytest", "-q"]),
            install_commands=data.get("install_commands", [["python", "-m", "pip", "install", "-e", ".", "pytest"]]),
            harbor_version_requirement=data.get("harbor_version_requirement", "0.25.*"),
            task_count=data.get("task_count", 5),
            workspace_directory=data.get("workspace_directory", "workspace"),
            output_directory=data.get("output_directory", "output"),
            license=data.get("license", "BSD-3-Clause"),
            baseline_status=data.get("baseline_status", "NOT_YET_EXECUTED"),
        )


@dataclass
class CommandResult:
    command: list[str]
    returncode: int
    stdout: str
    stderr: str
    duration_seconds: float


@dataclass
class BaselineReport:
    repository_name: str
    repository_url: str
    version_tag: str
    expected_commit_sha: str
    actual_commit_sha: str
    python_version: str
    dependency_installation_status: str
    test_command: list[str]
    test_result: str
    test_count: dict[str, int]
    failure_details: list[str]
    timestamp: str
    passed: bool
    install_results: list[CommandResult] = field(default_factory=list)
    test_result_details: Optional[CommandResult] = None


@dataclass
class RepositoryInventory:
    root: Path
    source_files: list[str]
    test_files: list[str]
    python_modules: list[str]
    classes: list[dict[str, Any]]
    functions: list[dict[str, Any]]
    test_symbols: list[str]
    public_apis: list[dict[str, Any]] = field(default_factory=list)
    decorators: list[dict[str, Any]] = field(default_factory=list)
    cli_commands: list[dict[str, Any]] = field(default_factory=list)
    cli_options: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class FeatureOpportunity:
    feature_name: str
    subsystem: str
    problem_statement: str
    user_scenario: str
    proposed_behavior: str
    expected_api_changes: list[str]
    relevant_source_files: list[str]
    relevant_existing_tests: list[str]
    new_tests_required: list[str]
    compatibility_considerations: str
    novelty_evidence: str
    estimated_implementation_complexity: str
    behavior_axis: str


@dataclass
class TaskSpec:
    task_id: str
    title: str
    subsystem: str
    behavior_axis: str
    problem_statement: str
    user_scenario: str
    requirements: list[str]
    non_goals: list[str]
    acceptance_criteria: list[str]
    edge_cases: list[str]
    relevant_source_files: list[str]
    relevant_existing_tests: list[str]
    fail_to_pass_tests: list[str]
    pass_to_pass_tests: list[str]
    novelty_evidence: str
    difficulty: str


@dataclass
class QualityReport:
    task_id: str
    criterion_scores: dict[str, float]
    total_score: float
    rejection_reasons: list[str]
    missing_requirements: list[str]
    improvement_suggestions: list[str]
    final_acceptance_status: bool


@dataclass
class ValidationResult:
    task_id: str
    mode: str  # "nop" or "oracle"
    command: list[str]
    returncode: int
    reward: float
    expected_reward: float
    passed: bool
    test_summary: str
    stdout: str
    stderr: str
    duration_seconds: float
    timestamp: str
