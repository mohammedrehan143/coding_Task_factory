# AutoBench architecture

## Goals

Build one reusable strategy that turns a pinned, passing software repository into five realistic, independently evaluable feature-development tasks.

The generator must not create bug-fix tasks, modify the source baseline, or produce tasks that duplicate existing upstream behavior.

## Component boundaries

### 1. Repository adapter
Owns repository-specific configuration:
- clone URL and default branch
- immutable baseline SHA
- language and runtime
- dependency installation command
- test command
- source and test roots

The initial adapter targets Click. Future adapters may support Zod and JsonCpp without changing the task-generation core.

### 2. Baseline verifier
- clones or reuses a checkout
- checks out the exact 40-character SHA
- verifies `git rev-parse HEAD`
- installs the package and test dependencies
- executes the repository's complete baseline test command
- records stdout, stderr, exit code, elapsed time, and commit SHA
- blocks downstream generation unless the baseline passes

### 3. Repository analyzer
Static, deterministic analysis before any LLM call:
- source file inventory
- Python AST inventory (modules, classes, functions, decorators)
- public API and exports
- test file inventory and test names
- dependency/runtime metadata
- likely feature extension points

### 4. Feature discovery and novelty filter
The model proposes candidate feature behaviors, not bug fixes. Deterministic checks and human review reject:
- behavior already implemented at the pinned baseline
- behavior already present in upstream history after the baseline
- tasks that are merely renamed or reworded versions of another task
- vague or untestable requirements
- tasks requiring external network services or real credentials

Novelty is a claim to be evidenced, not something an LLM can guarantee. Search source, docs, tests, changelog, and upstream commits.

### 5. Task specification generator
Each candidate must include:
- user-facing problem and motivation
- precise requirements and non-goals
- acceptance criteria
- edge cases
- expected API/CLI behavior
- implementation constraints
- testable observable outcomes
- estimated complexity and affected subsystems

Generate more candidates than needed, then select five with distinct behavior and interaction surfaces.

### 6. Reference solution generator
For each task:
- create a disposable Git worktree from the baseline SHA
- apply implementation changes only in that worktree
- run targeted feature tests and full regression tests
- export a unified patch
- discard the worktree after evidence is saved

### 7. Test generator and test auditor
- feature tests go into `fail_to_pass`
- selected pre-existing tests go into `pass_to_pass`
- test runner uses the repository's native pytest setup
- tests must fail on baseline for the intended feature
- tests must pass with the oracle patch
- mutation tests deliberately remove/alter behavior and must be detected

Do not use only generated tests as proof. Add test-quality review and mutation checks.

### 8. Harbor packager
Creates one isolated task directory per feature with:
- `instruction.md`
- `task.toml`
- `environment/Dockerfile`
- `solution/` reference patch and solve script as required by the pinned Harbor schema
- `tests/` test runner and JSON test lists

The exact TOML keys and solution/test execution contract must be validated against Harbor 0.25.x itself, not inferred from a newer version.

### 9. Validation orchestrator
Runs the hackathon's two required checks for every task:
- NOP: reward 0.0; feature tests fail; regression tests pass
- Oracle: reward 1.0; all feature and regression tests pass

A null reward is an environment failure. A regression failure invalidates the task. Store complete logs and machine-readable results.

## Five-task selection strategy

Select tasks with distinct behavior, rules, and interactions. Do not simply vary names or wording. A useful portfolio can span different subsystems (command parsing, parameter conversion, context behavior, help rendering, interactive prompting), but candidate availability must be verified against the chosen baseline and upstream history before acceptance.

## Suggested implementation phases

1. Pin and pass baseline.
2. Build deterministic repository analyzer.
3. Define a strict task-spec JSON schema.
4. Add LLM provider abstraction and structured generation.
5. Add novelty and diversity checks.
6. Generate reference patches in isolated worktrees.
7. Generate and audit tests.
8. Package for Harbor 0.25.x.
9. Run NOP, Oracle, and mutation checks.
10. Produce reproducible reports and walkthrough.

## Security and reproducibility

- Run generated code and tests only in disposable containers.
- Do not expose model API keys inside task containers.
- Disable network access in task execution unless the task explicitly requires it (the hackathon prohibits external-network-dependent tests).
- Pin Python, Harbor, dependencies, and source commit.
- Keep task instructions separate from hidden tests and reference solutions.
- Record all model names, prompts/templates, tool versions, and manual edits.
