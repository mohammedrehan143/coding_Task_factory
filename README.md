# Automated Coding Task Factory — Innodata AI Hackathon

An autonomous benchmark generation factory that produces, implements, validates, and packages five feature-development tasks from a pinned open-source repository into the **Harbor 0.25.x** benchmark format.

## Pinned Baseline Details

- **Target Repository:** [pallets/click](https://github.com/pallets/click.git)
- **Target Version:** `8.5.1`
- **Baseline Commit SHA:** `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`
- **Baseline Verification Result:** PASSED (2,350 passed, 0 failed, 108 skipped, 1 xfailed)

## Benchmark Tasks Summary

| Task ID | Subsystem | Axis | Feature | NOP Reward | Oracle Reward | Regressions |
|---|---|---|---|:---:|:---:|:---:|
| `task-1-json-param-type` | `types` | `type_conversion` | JSON Parameter Type (`click.JSON`) | 0.0 (PASS) | 1.0 (PASS) | 0 |
| `task-2-mutually-exclusive-options` | `options` | `option_validation` | Mutually Exclusive Options (`mutually_exclusive`) | 0.0 (PASS) | 1.0 (PASS) | 0 |
| `task-3-command-aliases` | `commands` | `command_routing` | Multi-command Aliases (`aliases=[...]`) | 0.0 (PASS) | 1.0 (PASS) | 0 |
| `task-4-masked-prompt` | `termui` | `terminal_interaction` | Masked Password Prompt (`mask="*"`) | 0.0 (PASS) | 1.0 (PASS) | 0 |
| `task-5-table-formatter` | `formatting` | `help_and_formatting` | Tabular Output Formatter (`format_table`) | 0.0 (PASS) | 1.0 (PASS) | 0 |

## Quick Start

The complete task factory project is located in `autobench-click-starter`:

```bash
cd autobench-click-starter
.\.venv\Scripts\Activate.ps1

# Run complete end-to-end pipeline in one command
python -m autobench.cli run-all --workspace workspace --output-dir output

# Run Harbor lint on all 5 generated task packages
harbor lint output/task_packages/*

# Run unit tests
python -m pytest tests/ -v
```

See [autobench-click-starter/README.md](autobench-click-starter/README.md) for full architecture details, CLI documentation, and report references.
