# AutoBench — Automated Coding Task Factory for Innodata AI Hackathon

[![Harbor 0.25.x](https://img.shields.io/badge/harbor-0.25.x-blue.svg)](https://github.com/laude-institute/harbor)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Target: Click 8.5.1](https://img.shields.io/badge/target-click%208.5.1-brightgreen.svg)](https://github.com/pallets/click)
[![Baseline: Verified](https://img.shields.io/badge/baseline-verified%202350%20passed-success.svg)](output/baseline/click-baseline.json)
[![Harbor Lint: Passed](https://img.shields.io/badge/harbor%20lint-passed%20(0%20findings)-success.svg)](output/task_packages/)
[![NOP & Oracle: 5/5 Verified](https://img.shields.io/badge/validation-NOP%200.0%20%7C%20Oracle%201.0-success.svg)](output/validation/validation-report.json)

A complete, production-quality, reproducible pipeline that analyzes open-source repositories via static AST inspection, discovers verified novel feature opportunities across diverse behavioral axes, synthesizes five independent coding benchmark tasks, validates them under both NOP (reward 0.0) and Oracle (reward 1.0) conditions, and packages them in compliance with the **Harbor 0.25.x** benchmark specification.

---

## 1. Hackathon Objective & Target Baseline

- **Repository:** `https://github.com/pallets/click.git`
- **Project:** Python Click command-line interface framework
- **Release Tag:** `8.5.1`
- **Baseline Commit SHA:** `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- **Source Directory:** `src/click`
- **Test Directory:** `tests`
- **Baseline Gate Status:** **VERIFIED & PASSED**
  - **Full test suite execution:** 2,350 passed, 0 failed, 108 skipped, 1 xfailed (2,459 total).
  - **Machine-readable baseline evidence:** [`output/baseline/click-baseline.json`](output/baseline/click-baseline.json)

---

## 2. Five Generated Benchmark Tasks

All five tasks originate from the exact same verified baseline commit (`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`). Each introduces a genuinely novel feature verified against Click's codebase and tests:

| Task ID | Subsystem | Behavior Axis | Feature Description | NOP Reward | Oracle Reward | Regressions | Harbor Lint |
|---|---|---|---|:---:|:---:|:---:|:---:|
| [`task-1-json-param-type`](output/task_packages/task-1-json-param-type/) | `types` | `type_conversion` | Native `JSONParamType` & `click.JSON` for parsing structured JSON objects, arrays, and primitive payloads with descriptive error formatting. | `0.0` (PASS) | `1.0` (PASS) | 0 | PASSED |
| [`task-2-mutually-exclusive-options`](output/task_packages/task-2-mutually-exclusive-options/) | `options` | `option_validation` | Declarative `mutually_exclusive` option constraint in `@click.option()` and `Option` raising `BadOptionUsage` upon conflicting flags. | `0.0` (PASS) | `1.0` (PASS) | 0 | PASSED |
| [`task-3-command-aliases`](output/task_packages/task-3-command-aliases/) | `commands` | `command_routing` | Command aliases support via `aliases=[...]` parameter on `@group.command()` and `Group.add_command()`, resolving seamlessly in dispatch and `--help`. | `0.0` (PASS) | `1.0` (PASS) | 0 | PASSED |
| [`task-4-masked-prompt`](output/task_packages/task-4-masked-prompt/) | `termui` | `terminal_interaction` | Visual mask character feedback (`mask="*"`) in `click.prompt()` with terminal unbuffered raw I/O and interactive backspace support. | `0.0` (PASS) | `1.0` (PASS) | 0 | PASSED |
| [`task-5-table-formatter`](output/task_packages/task-5-table-formatter/) | `formatting` | `help_and_formatting` | Tabular data formatter `format_table()` and `click.echo_table()` with dynamic column width calculation, text truncation, and headers. | `0.0` (PASS) | `1.0` (PASS) | 0 | PASSED |

---

## 3. Architecture & Modular Pipeline

```
                     ┌──────────────────────────────────────────────┐
                     │ 1. Upstream Baseline Manager (baseline.py)   │
                     │    Clone, verify SHA, install, run 2459 tests│
                     └──────────────────────┬───────────────────────┘
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │ 2. Static AST Repository Analyzer (analyzer) │
                     │    Inspect 17 src, 43 test files, 88 classes │
                     └──────────────────────┬───────────────────────┘
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │ 3. Feature Discovery Engine (feature_disc.)  │
                     │    Filter out bugfixes and existing features │
                     └──────────────────────┬───────────────────────┘
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │ 4. Five-Task Generation Engine (task_gen.)   │
                     │    Emit 5 specs across 5 distinct axes       │
                     └──────────────────────┬───────────────────────┘
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │ 5. Task Quality & Novelty Gates (task_qual.) │
                     │    Audit 10 quality pillars (Score: 1.0/1.0) │
                     └──────────────────────┬───────────────────────┘
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │ 6. Isolated Worktree Implementer (impl.)     │
                     │    Fresh git clones, clean unified patches   │
                     └──────────────────────┬───────────────────────┘
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │ 7. Behavioral Validation Engine (validation) │
                     │    NOP (0.0) + Oracle (1.0) + Regressions    │
                     └──────────────────────┬───────────────────────┘
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │ 8. Harbor 0.25.x Packager (harbor_packager)  │
                     │    task.toml, instruction.md, Dockerfile, ...│
                     └──────────────────────┬───────────────────────┘
                                            ▼
                     ┌──────────────────────────────────────────────┐
                     │ 9. Benchmark Reporting Engine (reporting.py) │
                     │    final-report.json & final-report.md       │
                     └──────────────────────────────────────────────┘
```

---

## 4. Harbor 0.25.x Packaging Contract

Each generated package under `output/task_packages/<task-id>/` strictly complies with the Harbor 0.25.x benchmark format:

```text
output/task_packages/task-1-json-param-type/
├── instruction.md           # User scenario, requirements, acceptance criteria, non-goals
├── task.toml                # schema_version = "1.4", metadata, network_mode = "no-network"
├── environment/
│   └── Dockerfile           # Python 3.11-slim, pinned dependencies, git clone baseline
├── solution/
│   ├── solution.patch       # Clean unified patch applied against cf19179e
│   └── solve.sh             # Executable script applying reference solution
└── tests/
    ├── Dockerfile           # Verifier container environment
    ├── fail_to_pass.json    # Target feature test symbols
    ├── pass_to_pass.json    # Upstream regression test symbols
    ├── test_json_type.py    # Deterministic pytest feature test suite
    ├── solution.patch       # Verifier-accessible solution patch
    └── test.sh              # Reward computation script (writes 1.0 or 0.0 to /logs/verifier/reward.txt)
```

Verification command:
```bash
harbor lint output/task_packages/*
# Output: Clean exit code 0, 0 findings across all 5 packages.
```

---

## 5. Quickstart & CLI Commands

### Environment Setup

```bash
# Clone or navigate to the workspace
cd autobench-click-starter

# Create and activate virtual environment
python -m venv .venv

# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS:
source .venv/bin/activate

# Install AutoBench and dependencies
python -m pip install -e .
python -m pip install harbor==0.25.0 pytest==9.2.0
```

### Run Entire Pipeline in One Command

```bash
python -m autobench.cli run-all --workspace workspace --output-dir output
```

### Run Pipeline Stages Individually

```bash
# 1. Baseline verification
python -m autobench.cli baseline --workspace workspace --reports output/baseline

# 2. Static AST repository inspection
python -m autobench.cli inspect --workspace workspace --output output/analysis/repository-inventory.json

# 3. Discover novel feature opportunities
python -m autobench.cli discover --output output/analysis/feature-opportunities.json

# 4. Generate task specifications
python -m autobench.cli generate --output-dir output/task_specs

# 5. Implement reference solutions in isolated workspaces
python -m autobench.cli implement --workspace workspace --patches-dir output/patches

# 6. Run NOP and Oracle validation
python -m autobench.cli validate --workspace workspace --output output/validation/validation-report.json

# 7. Package tasks in Harbor 0.25.x format
python -m autobench.cli package --workspace workspace --output-dir output/task_packages

# 8. Generate final benchmark reports
python -m autobench.cli report --output-dir output/reports
```

### Run Unit Tests

```bash
python -m pytest tests/ -v
```

---

## 6. Generated Reports & Artifacts

All benchmark artifacts are stored in machine-readable JSON and human-readable Markdown:

- [`output/baseline/click-baseline.json`](output/baseline/click-baseline.json) — Complete record of baseline commit, Python version, dependencies, test counts, and exit code.
- [`output/analysis/repository-inventory.json`](output/analysis/repository-inventory.json) — Full AST inventory of 17 source files, 43 test files, classes, functions, and extension points.
- [`output/analysis/feature-opportunities.json`](output/analysis/feature-opportunities.json) — Feature discovery report cataloging approved vs rejected candidates and novelty proofs.
- [`output/task_specs/all_tasks.json`](output/task_specs/all_tasks.json) — Structured specifications for all 5 tasks.
- [`output/patches/`](output/patches/) — Clean unified git patches for each reference solution.
- [`output/validation/validation-report.json`](output/validation/validation-report.json) — NOP and Oracle execution timings, test summaries, and rewards.
- [`output/validation/harbor-cli-report.json`](output/validation/harbor-cli-report.json) — Live Harbor CLI execution invocations.
- [`output/reports/task-quality-report.json`](output/reports/task-quality-report.json) — 10-pillar quality assessment scoring each task 1.0 / 1.0.
- [`output/reports/final-report.json`](output/reports/final-report.json) — Final machine-readable benchmark summary.
- [`output/reports/final-report.md`](output/reports/final-report.md) — Comprehensive final benchmark report.
