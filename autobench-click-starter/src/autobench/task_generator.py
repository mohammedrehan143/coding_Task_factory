from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from autobench.models import TaskSpec

TASKS: list[TaskSpec] = [
    TaskSpec(
        task_id="task-1-json-param-type",
        title="Add JSON parameter type for structured CLI arguments and options",
        subsystem="types",
        behavior_axis="type_conversion",
        problem_statement=(
            "Modern CLI applications frequently receive structured configuration payloads "
            "as JSON objects, arrays, or references to JSON files. Click currently lacks a "
            "native JSON parameter type, forcing developers to accept raw strings and "
            "manually execute json.loads() with boilerplate error handling."
        ),
        user_scenario=(
            "A developer defines a command option: @click.option('--config', type=click.JSON) "
            "Users can provide inline JSON '--config {\"key\": 123}' or a file pointer "
            "'--config @settings.json'. The command callback receives the parsed Python object "
            "directly. If the JSON is invalid or the file is missing, Click prints a standard "
            "BadParameter error."
        ),
        requirements=[
            "Implement JSONParamType subclassing click.ParamType in src/click/types.py.",
            "Export JSONParamType and singleton instance JSON in src/click/types.py and src/click/__init__.py.",
            "Support parsing inline JSON strings into Python dicts, lists, or primitive types.",
            "Support file references prefixed with '@' (e.g. '@path/to/file.json') by reading and parsing the file.",
            "Raise click.BadParameter when invalid JSON syntax is encountered, reporting the syntax error.",
            "Raise click.BadParameter when a referenced '@file' does not exist.",
            "Pass through already-parsed Python dicts or lists without re-parsing.",
            "Set the parameter type name to 'json'.",
        ],
        non_goals=[
            "Do not implement JSON Schema validation in this task.",
            "Do not support remote HTTP URLs for file references.",
            "Do not modify existing parameter types (IntParamType, File, Path, etc.).",
        ],
        acceptance_criteria=[
            "click.JSON and click.types.JSONParamType are importable from click.",
            "Options with type=click.JSON convert valid JSON strings to Python objects.",
            "Options with type=click.JSON convert '@filepath' to Python objects.",
            "Options with type=click.JSON exit with code 2 and BadParameter message on invalid JSON.",
            "Existing Click parameter types and tests remain unaffected.",
        ],
        edge_cases=[
            "Passing an empty string raises BadParameter.",
            "Passing '@' alone with no filename raises BadParameter indicating file not found.",
            "Passing already converted Python dict/list returns value unchanged.",
            "Handling JSON booleans ('true'/'false') and null ('null' -> None).",
        ],
        relevant_source_files=["src/click/types.py", "src/click/__init__.py"],
        relevant_existing_tests=["tests/test_types.py"],
        fail_to_pass_tests=[
            "tests/test_json_type.py::test_json_inline_object",
            "tests/test_json_type.py::test_json_inline_array",
            "tests/test_json_type.py::test_json_inline_primitives",
            "tests/test_json_type.py::test_json_file_reference",
            "tests/test_json_type.py::test_json_invalid_inline_syntax",
            "tests/test_json_type.py::test_json_missing_file_reference",
            "tests/test_json_type.py::test_json_passthrough_object",
        ],
        pass_to_pass_tests=[
            "tests/test_types.py::test_int_range",
            "tests/test_types.py::test_float_range",
            "tests/test_types.py::test_path",
            "tests/test_types.py::test_choice",
        ],
        novelty_evidence="Click 8.5.1 src/click/types.py contains zero JSON parsing or JSON parameter type support.",
        difficulty="medium",
    ),
    TaskSpec(
        task_id="task-2-mutually-exclusive-options",
        title="Add mutually exclusive options validation constraint",
        subsystem="options",
        behavior_axis="option_validation",
        problem_statement=(
            "In command-line tools, certain options cannot logically be used together "
            "(e.g., --verbose vs --quiet, --json vs --plain, --tcp vs --udp). Click currently "
            "offers no native declarative option mutual exclusivity, forcing developers to "
            "write repetitive manual conditional checks inside every command body."
        ),
        user_scenario=(
            "A developer writes: @click.option('--tcp', is_flag=True, mutually_exclusive=['udp']) "
            "and @click.option('--udp', is_flag=True, mutually_exclusive=['tcp']). "
            "When a user runs the CLI with both '--tcp --udp', Click automatically aborts "
            "with a clean BadOptionUsage error informing the user of the conflict."
        ),
        requirements=[
            "Add 'mutually_exclusive' parameter (list[str] | tuple[str, ...] | None) to click.Option.__init__.",
            "Expose 'mutually_exclusive' parameter on the @click.option decorator.",
            "In Option.handle_parse_result, if an option is provided by the user, verify whether any option listed in mutually_exclusive was also provided in opts.",
            "Raise click.BadOptionUsage when two mutually exclusive options are supplied together.",
            "The error message must clearly identify the conflicting options.",
            "Default values for options must not trigger a mutual exclusivity conflict if the option was not explicitly passed on the CLI.",
        ],
        non_goals=[
            "Do not implement complex boolean expression trees (e.g. (A and B) or C).",
            "Do not modify how Arguments are parsed.",
        ],
        acceptance_criteria=[
            "@click.option(..., mutually_exclusive=[...]) is supported without errors.",
            "Specifying two mutually exclusive options on the CLI raises BadOptionUsage (exit code 2).",
            "Specifying only one of the mutually exclusive options passes and executes the command.",
            "Specifying neither option passes and executes the command.",
            "Default option values do not trigger false conflicts.",
            "All existing option tests pass without regressions.",
        ],
        edge_cases=[
            "Option matching works whether referenced by parameter name ('tcp') or flag name ('--tcp').",
            "Multiple options mutually exclusive in a group (e.g. A exclusive with B and C).",
            "Multiple values with multiple=True.",
        ],
        relevant_source_files=["src/click/core.py", "src/click/decorators.py"],
        relevant_existing_tests=["tests/test_options.py"],
        fail_to_pass_tests=[
            "tests/test_mutually_exclusive.py::test_mutually_exclusive_conflict_raises",
            "tests/test_mutually_exclusive.py::test_mutually_exclusive_single_option_success",
            "tests/test_mutually_exclusive.py::test_mutually_exclusive_neither_provided_success",
            "tests/test_mutually_exclusive.py::test_mutually_exclusive_with_defaults_no_false_positive",
            "tests/test_mutually_exclusive.py::test_mutually_exclusive_triplet_conflict",
        ],
        pass_to_pass_tests=[
            "tests/test_options.py::test_basic_options",
            "tests/test_options.py::test_counting",
            "tests/test_options.py::test_multiple_options",
        ],
        novelty_evidence="Click 8.5.1 core.py and parser.py contain zero mutual exclusivity enforcement for options.",
        difficulty="medium",
    ),
    TaskSpec(
        task_id="task-3-command-aliases",
        title="Add command aliases support for multi-command CLI groups",
        subsystem="commands",
        behavior_axis="command_routing",
        problem_statement=(
            "Command-line tools (such as git, docker, and kubectl) commonly support short aliases "
            "for commands (e.g., 'st' for 'status', 'co' for 'checkout'). In Click 8.5.1, "
            "Group.get_command only checks self.commands by exact dictionary key, requiring "
            "custom Group subclasses to achieve aliasing."
        ),
        user_scenario=(
            "A developer creates a subcommand: @cli.command('status', aliases=['st', 'stat']) "
            "A user invoking 'mycli st' or 'mycli stat' executes the status command callback. "
            "In ctx.invoked_subcommand, the canonical name 'status' is stored. "
            "The group help listing displays the aliases next to the command."
        ),
        requirements=[
            "Add 'aliases' parameter (list[str] | tuple[str, ...] | None) to click.Command.__init__.",
            "Expose 'aliases' parameter on @click.command and @click.group decorators.",
            "Support 'aliases' parameter in Group.add_command(cmd, name=None, aliases=None).",
            "In Group.get_command, resolve aliases to their canonical command.",
            "Ensure ctx.invoked_subcommand holds the canonical command name when invoked via alias.",
            "Display aliases in command help formatting: e.g. 'status (st, stat)'.",
            "Raise ValueError if an alias collides with an existing canonical command name in the group.",
        ],
        non_goals=[
            "Do not implement prefix fuzzy matching (e.g. 'sta' matching 'status') as part of this feature.",
            "Do not modify single-command standalone execution.",
        ],
        acceptance_criteria=[
            "Commands can be invoked by any of their registered aliases.",
            "Invoking via alias sets ctx.invoked_subcommand to the canonical name.",
            "Group --help displays aliases alongside command names.",
            "Registering an alias that conflicts with an existing command raises ValueError.",
            "All existing command routing and multi-command tests pass without regressions.",
        ],
        edge_cases=[
            "Command with empty or None aliases list behaves normally.",
            "Multiple aliases on a command (e.g. ['st', 'stat', 's']).",
            "Nested command groups with aliased subcommands.",
        ],
        relevant_source_files=["src/click/core.py", "src/click/decorators.py"],
        relevant_existing_tests=["tests/test_commands.py"],
        fail_to_pass_tests=[
            "tests/test_command_aliases.py::test_invoke_command_via_alias",
            "tests/test_command_aliases.py::test_invoke_command_via_multiple_aliases",
            "tests/test_command_aliases.py::test_canonical_name_in_context",
            "tests/test_command_aliases.py::test_aliases_rendered_in_group_help",
            "tests/test_command_aliases.py::test_alias_collision_with_command_raises",
        ],
        pass_to_pass_tests=[
            "tests/test_commands.py::test_simple_command",
            "tests/test_commands.py::test_group",
            "tests/test_commands.py::test_subcommand_dispatch",
        ],
        novelty_evidence="Click 8.5.1 core.py Group and Command classes have no alias mapping or resolution.",
        difficulty="medium",
    ),
    TaskSpec(
        task_id="task-4-masked-prompt",
        title="Add visual mask character feedback for interactive password prompts",
        subsystem="termui",
        behavior_axis="terminal_interaction",
        problem_statement=(
            "When using click.prompt(hide_input=True) for password entry, standard getpass "
            "completely suppresses terminal output. Users receive zero feedback that their keystrokes "
            "are registering, causing confusion and repeated typos in interactive CLIs."
        ),
        user_scenario=(
            "A security CLI asks for a token: token = click.prompt('Enter token', hide_input=True, mask='*') "
            "As the user types, each keypress prints '*', pressing backspace erases an asterisk, "
            "and pressing Enter submits the value."
        ),
        requirements=[
            "Add 'mask' parameter (str | None = None) to click.prompt in src/click/termui.py.",
            "When hide_input=True and mask is provided (non-empty string):",
            "If interactive and stdin is a TTY, read character-by-character and echo the mask string for each character typed.",
            "Support backspace character deletion, removing the last entered character from buffer and terminal.",
            "Support Enter (\\r or \\n) to finalize and return the plain text input string.",
            "When run in non-interactive/CliRunner testing environments, collect input cleanly and return the string.",
            "If mask is None, preserve existing standard hide_input behavior (getpass).",
        ],
        non_goals=[
            "Do not change non-hidden prompts (hide_input=False).",
            "Do not alter prompt confirmation (confirm=True) logic other than passing mask.",
        ],
        acceptance_criteria=[
            "click.prompt(..., hide_input=True, mask='*') accepts the mask parameter.",
            "Typing characters returns the full entered string.",
            "Backspace removes the previously entered character from the result.",
            "Default values work with masked prompts.",
            "Existing prompt and termui tests pass without regressions.",
        ],
        edge_cases=[
            "mask='*' vs mask='•'.",
            "Pressing Enter immediately on an empty prompt returns default or raises prompt error.",
            "Backspace on an empty buffer does not crash or underflow.",
        ],
        relevant_source_files=["src/click/termui.py", "src/click/_termui_impl.py"],
        relevant_existing_tests=["tests/test_termui.py"],
        fail_to_pass_tests=[
            "tests/test_masked_prompt.py::test_prompt_with_mask_basic",
            "tests/test_masked_prompt.py::test_prompt_with_mask_backspace_handling",
            "tests/test_masked_prompt.py::test_prompt_with_mask_and_default_value",
            "tests/test_masked_prompt.py::test_prompt_with_custom_mask_symbol",
            "tests/test_masked_prompt.py::test_prompt_unmasked_behavior_preserved",
        ],
        pass_to_pass_tests=[
            "tests/test_termui.py::test_prompt",
            "tests/test_termui.py::test_confirm",
        ],
        novelty_evidence="Click 8.5.1 termui.py prompt() has no mask parameter and only delegates hide_input to getpass.",
        difficulty="medium",
    ),
    TaskSpec(
        task_id="task-5-table-formatter",
        title="Add tabular data formatting utility for CLI output",
        subsystem="formatting",
        behavior_axis="help_and_formatting",
        problem_statement=(
            "CLI applications frequently display tabular data such as lists of users, servers, "
            "or status items. Click currently only has a 2-column definition list formatter "
            "(write_dl in HelpFormatter), forcing developers to manually calculate column widths "
            "or add heavy third-party dependencies."
        ),
        user_scenario=(
            "A developer formats a query result: table = click.format_table(headers=['ID', 'Name', 'Status'], "
            "rows=[['1', 'Main API', 'UP'], ['2', 'Worker', 'DOWN']]) "
            "Click aligns column cells cleanly, inserts a header divider, and produces formatted text. "
            "click.echo_table(headers, rows) directly outputs the table."
        ),
        requirements=[
            "Implement format_table(headers: list[str], rows: list[list[Any]], max_column_width: int | None = None, padding: int = 2) in src/click/formatting.py.",
            "Implement echo_table(headers: list[str], rows: list[list[Any]], max_column_width: int | None = None, padding: int = 2, file: Any | None = None) in src/click/termui.py.",
            "Export format_table and echo_table in src/click/__init__.py and respective modules.",
            "Automatically calculate optimal width for each column based on header and cell content.",
            "Render a header row, followed by a dashed divider row ('-'), followed by aligned data rows.",
            "Convert non-string cell values (numbers, booleans, None) to string cleanly.",
            "If max_column_width is specified and a cell exceeds that width, truncate the cell and append '...'.",
            "Handle empty rows list gracefully (rendering headers and divider only).",
        ],
        non_goals=[
            "Do not implement full database querying or sorting.",
            "Do not require third-party libraries (tabulate, rich, etc.).",
        ],
        acceptance_criteria=[
            "format_table formats headers and rows into clean aligned columns.",
            "Divider row separates headers from data rows.",
            "Cells exceeding max_column_width are truncated with '...'.",
            "echo_table outputs the formatted table to stdout or specified file stream.",
            "Existing formatting and help output tests pass without regressions.",
        ],
        edge_cases=[
            "Empty rows list: renders headers and divider only.",
            "Different row lengths: pads shorter rows with empty cells.",
            "Rows containing integer, float, and None values.",
            "max_column_width smaller than column minimum padding.",
        ],
        relevant_source_files=["src/click/formatting.py", "src/click/termui.py", "src/click/__init__.py"],
        relevant_existing_tests=["tests/test_formatting.py"],
        fail_to_pass_tests=[
            "tests/test_table_formatting.py::test_format_table_basic",
            "tests/test_table_formatting.py::test_format_table_variable_lengths",
            "tests/test_table_formatting.py::test_format_table_max_width_truncation",
            "tests/test_table_formatting.py::test_format_table_empty_rows",
            "tests/test_table_formatting.py::test_format_table_type_coercion",
            "tests/test_table_formatting.py::test_echo_table_output_stream",
        ],
        pass_to_pass_tests=[
            "tests/test_formatting.py::test_help_formatting",
            "tests/test_formatting.py::test_wrap_text",
        ],
        novelty_evidence="Click 8.5.1 formatting.py and termui.py contain no multi-column table formatter.",
        difficulty="low-medium",
    ),
]


def get_all_tasks() -> list[TaskSpec]:
    return TASKS


def generate_task_instruction_markdown(task: TaskSpec) -> str:
    req_bullets = "\n".join(f"- {r}" for r in task.requirements)
    non_goals = "\n".join(f"- {ng}" for ng in task.non_goals)
    criteria = "\n".join(f"- {c}" for c in task.acceptance_criteria)
    edges = "\n".join(f"- {e}" for e in task.edge_cases)
    src_files = ", ".join(f"`{f}`" for f in task.relevant_source_files)

    return f"""# {task.title}

## Overview

{task.problem_statement}

## User Scenario

{task.user_scenario}

## Relevant Files

Modify the following Click source files:
{src_files}

## Requirements

{req_bullets}

## Non-Goals

{non_goals}

## Acceptance Criteria

{criteria}

## Edge Cases

{edges}

## Verification

Your implementation must pass all targeted pytest test cases in `{task.fail_to_pass_tests[0].split('::')[0]}` and maintain full regression compatibility with the existing Click test suite.
"""


def export_task_specifications(output_dir: Path) -> list[dict[str, Any]]:
    output_dir.mkdir(parents=True, exist_ok=True)
    task_specs = []
    for t in TASKS:
        payload = {
            "task_id": t.task_id,
            "title": t.title,
            "subsystem": t.subsystem,
            "behavior_axis": t.behavior_axis,
            "problem_statement": t.problem_statement,
            "user_scenario": t.user_scenario,
            "requirements": t.requirements,
            "non_goals": t.non_goals,
            "acceptance_criteria": t.acceptance_criteria,
            "edge_cases": t.edge_cases,
            "relevant_source_files": t.relevant_source_files,
            "relevant_existing_tests": t.relevant_existing_tests,
            "fail_to_pass_tests": t.fail_to_pass_tests,
            "pass_to_pass_tests": t.pass_to_pass_tests,
            "novelty_evidence": t.novelty_evidence,
            "difficulty": t.difficulty,
        }
        task_specs.append(payload)
        out_json = output_dir / f"{t.task_id}.json"
        out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        instruction_md = output_dir / f"{t.task_id}-instruction.md"
        instruction_md.write_text(generate_task_instruction_markdown(t), encoding="utf-8")

    all_file = output_dir / "all_tasks.json"
    all_file.write_text(json.dumps(task_specs, indent=2), encoding="utf-8")
    print(f"Generated 5 task specifications in {output_dir}")
    return task_specs
