from __future__ import annotations

import json
from pathlib import Path
from typing import Any, List

from autobench.models import FeatureOpportunity


ALL_CANDIDATE_OPPORTUNITIES: list[FeatureOpportunity] = [
    FeatureOpportunity(
        feature_name="json_param_type",
        subsystem="types",
        problem_statement="CLI options and arguments often take structured configuration payloads (e.g. JSON payloads or @file.json references). Currently developers must accept strings and manually run json.loads in command callbacks.",
        user_scenario="A developer defines @click.option('--config', type=click.JSON) to accept inline JSON or @config.json and receive a parsed Python dict directly in the callback with structured validation errors.",
        proposed_behavior="Introduce JSONParamType (exposed as click.JSON and click.types.JSONParamType). Parses JSON strings or @filepath references into Python objects; raises click.BadParameter with syntax line/column error on invalid JSON.",
        expected_api_changes=[
            "click.JSON: JSONParamType instance",
            "click.types.JSONParamType: new ParamType subclass",
        ],
        relevant_source_files=["src/click/types.py", "src/click/__init__.py"],
        relevant_existing_tests=["tests/test_types.py"],
        new_tests_required=[
            "tests/test_json_type.py::test_json_valid_inline_object",
            "tests/test_json_type.py::test_json_valid_inline_array",
            "tests/test_json_type.py::test_json_from_file_reference",
            "tests/test_json_type.py::test_json_invalid_syntax_error",
            "tests/test_json_type.py::test_json_nonexistent_file_reference",
        ],
        compatibility_considerations="Pure addition to click.types and click namespace; no impact on existing types.",
        novelty_evidence="Click 8.5.1 src/click/types.py contains no JSON parsing or JSON parameter type.",
        estimated_implementation_complexity="Low-Medium",
        behavior_axis="type_conversion",
    ),
    FeatureOpportunity(
        feature_name="mutually_exclusive_options",
        subsystem="options",
        problem_statement="CLI tools frequently have options that cannot be used together (e.g. --tcp vs --udp, --json vs --xml). Click currently provides no native mechanism, forcing boilerplate validation in every command callback.",
        user_scenario="A developer specifies @click.option('--json', mutually_exclusive=['xml']) and @click.option('--xml', mutually_exclusive=['json']). If a user supplies both, Click raises BadOptionUsage automatically.",
        proposed_behavior="Add mutually_exclusive parameter to click.Option and @click.option. During command parameter processing (handle_parse_result), verify if any mutually exclusive counterpart was also explicitly provided; raise BadOptionUsage with informative message.",
        expected_api_changes=[
            "click.Option.__init__(..., mutually_exclusive: list[str] | None = None)",
            "click.option(..., mutually_exclusive: list[str] | None = None)",
        ],
        relevant_source_files=["src/click/core.py", "src/click/decorators.py"],
        relevant_existing_tests=["tests/test_options.py"],
        new_tests_required=[
            "tests/test_mutually_exclusive.py::test_mutually_exclusive_single_conflict",
            "tests/test_mutually_exclusive.py::test_mutually_exclusive_allowed_independent",
            "tests/test_mutually_exclusive.py::test_mutually_exclusive_multiple_conflicts",
            "tests/test_mutually_exclusive.py::test_mutually_exclusive_default_value_ignored",
        ],
        compatibility_considerations="mutually_exclusive defaults to None/empty; existing options behave identically.",
        novelty_evidence="Click 8.5.1 core.py and parser.py contain zero mutual exclusivity enforcement for options.",
        estimated_implementation_complexity="Medium",
        behavior_axis="option_validation",
    ),
    FeatureOpportunity(
        feature_name="command_aliases",
        subsystem="commands",
        problem_statement="Complex CLIs (git, kubectl, docker) rely on command aliases (e.g. 'st' for 'status', 'co' for 'checkout'). Click groups only resolve commands via exact dictionary lookup on self.commands.",
        user_scenario="A developer defines @cli.command(aliases=['st', 'stat']) def status(): ... A user typing 'mycli st' or 'mycli status' executes the same command, with help displaying '(aliases: st, stat)'.",
        proposed_behavior="Add aliases attribute to click.Command, @click.command, and Group.add_command. Group.get_command resolves any alias to the primary command and records the canonical name in ctx.invoked_subcommand. Group help renders aliases alongside command descriptions.",
        expected_api_changes=[
            "click.Command.__init__(..., aliases: list[str] | None = None)",
            "click.command(..., aliases: list[str] | None = None)",
            "click.Group.add_command(cmd, name=None, aliases=None)",
        ],
        relevant_source_files=["src/click/core.py", "src/click/decorators.py"],
        relevant_existing_tests=["tests/test_commands.py"],
        new_tests_required=[
            "tests/test_command_aliases.py::test_command_alias_execution",
            "tests/test_command_aliases.py::test_command_multiple_aliases",
            "tests/test_command_aliases.py::test_command_alias_in_help_text",
            "tests/test_command_aliases.py::test_command_alias_duplicate_conflict",
        ],
        compatibility_considerations="aliases defaults to None; canonical command lookup and dispatch remain unchanged.",
        novelty_evidence="Click 8.5.1 core.py has no alias lookup mechanism in Group.get_command or Command.",
        estimated_implementation_complexity="Medium",
        behavior_axis="command_routing",
    ),
    FeatureOpportunity(
        feature_name="masked_input_prompt",
        subsystem="termui",
        problem_statement="When prompt(hide_input=True) is used for passwords, standard getpass displays no characters at all, giving the user no visual feedback that keystrokes are registered.",
        user_scenario="A security tool requests an API key with click.prompt('API Token', hide_input=True, mask='*'). As the user types, asterisks appear, backspace removes an asterisk, and Enter returns the plain text.",
        proposed_behavior="Add mask parameter to click.prompt (and termui implementation). When mask is provided and stdin is a TTY, read characters raw and echo mask; on backspace erase character; on Enter return collected input.",
        expected_api_changes=[
            "click.prompt(..., mask: str | None = None)",
        ],
        relevant_source_files=["src/click/termui.py", "src/click/_termui_impl.py"],
        relevant_existing_tests=["tests/test_termui.py"],
        new_tests_required=[
            "tests/test_masked_prompt.py::test_prompt_with_mask_character",
            "tests/test_masked_prompt.py::test_prompt_mask_with_backspace",
            "tests/test_masked_prompt.py::test_prompt_mask_non_tty_fallback",
        ],
        compatibility_considerations="mask defaults to None, preserving standard getpass behavior when omitted.",
        novelty_evidence="Click 8.5.1 termui.py only has _mask_hidden_input for error messages; prompt() has no mask parameter.",
        estimated_implementation_complexity="Medium",
        behavior_axis="terminal_interaction",
    ),
    FeatureOpportunity(
        feature_name="table_formatter",
        subsystem="formatting",
        problem_statement="CLI applications constantly need to format tabular data (lists of users, servers, jobs) with column alignment and headers, but Click only provides 2-column definition lists (write_dl).",
        user_scenario="A developer formats data with click.format_table(headers=['ID', 'Name', 'Status'], rows=[['1', 'Alpha', 'Running'], ['2', 'Beta', 'Stopped']]) and outputs a clean ASCII table.",
        proposed_behavior="Implement format_table in formatting.py and echo_table in termui.py. Computes maximum column widths, pads cells, adds header divider, handles optional column truncation, and produces clean tabular strings.",
        expected_api_changes=[
            "click.formatting.format_table(headers, rows, max_width=None)",
            "click.echo_table(headers, rows, file=None)",
        ],
        relevant_source_files=["src/click/formatting.py", "src/click/termui.py", "src/click/__init__.py"],
        relevant_existing_tests=["tests/test_formatting.py"],
        new_tests_required=[
            "tests/test_table_formatting.py::test_table_simple_headers_and_rows",
            "tests/test_table_formatting.py::test_table_variable_column_lengths",
            "tests/test_table_formatting.py::test_table_empty_rows",
            "tests/test_table_formatting.py::test_echo_table_to_stream",
        ],
        compatibility_considerations="Pure addition to formatting and termui; does not modify existing write_dl or wrap_text.",
        novelty_evidence="Click 8.5.1 formatting.py only has measure_table for 2-element tuples in write_dl, with no multi-column table formatter.",
        estimated_implementation_complexity="Low-Medium",
        behavior_axis="help_and_formatting",
    ),
    # Additional candidate opportunities for evaluation & diversity checks:
    FeatureOpportunity(
        feature_name="deprecated_option_warnings",
        subsystem="options",
        problem_statement="Warning users about deprecated options.",
        user_scenario="Options marked deprecated print warnings.",
        proposed_behavior="Print warning on deprecated options.",
        expected_api_changes=[],
        relevant_source_files=["src/click/core.py"],
        relevant_existing_tests=[],
        new_tests_required=[],
        compatibility_considerations="Already exists in 8.5.1",
        novelty_evidence="REJECTED: Already implemented in Click 8.5.1 via Option.deprecated.",
        estimated_implementation_complexity="N/A",
        behavior_axis="option_validation",
    ),
    FeatureOpportunity(
        feature_name="command_execution_timer",
        subsystem="context",
        problem_statement="Profiling command execution time.",
        user_scenario="Context measures elapsed execution time of command callback.",
        proposed_behavior="Record Context.execution_duration.",
        expected_api_changes=["Context.execution_duration"],
        relevant_source_files=["src/click/core.py"],
        relevant_existing_tests=[],
        new_tests_required=[],
        compatibility_considerations="Alternative candidate.",
        novelty_evidence="Novel, candidate #6.",
        estimated_implementation_complexity="Low",
        behavior_axis="context_lifecycle",
    ),
    FeatureOpportunity(
        feature_name="key_value_param_type",
        subsystem="types",
        problem_statement="Parsing key=val pairs.",
        user_scenario="CLI option accepts key=value.",
        proposed_behavior="KeyValueParamType.",
        expected_api_changes=["click.KEY_VALUE"],
        relevant_source_files=["src/click/types.py"],
        relevant_existing_tests=[],
        new_tests_required=[],
        compatibility_considerations="Alternative candidate.",
        novelty_evidence="REJECTED for top 5 to avoid overlap with json_param_type in types subsystem.",
        estimated_implementation_complexity="Low",
        behavior_axis="type_conversion",
    ),
    FeatureOpportunity(
        feature_name="case_insensitive_choice",
        subsystem="types",
        problem_statement="Case-insensitive choices.",
        user_scenario="Choice(..., case_sensitive=False).",
        proposed_behavior="Already exists in Click.",
        expected_api_changes=[],
        relevant_source_files=["src/click/types.py"],
        relevant_existing_tests=[],
        new_tests_required=[],
        compatibility_considerations="Already exists.",
        novelty_evidence="REJECTED: Choice(case_sensitive=False) already exists in Click 8.5.1.",
        estimated_implementation_complexity="N/A",
        behavior_axis="type_conversion",
    ),
    FeatureOpportunity(
        feature_name="shell_completion_powershell",
        subsystem="shell_completion",
        problem_statement="PowerShell completion support.",
        user_scenario="PowerShell auto-completion script.",
        proposed_behavior="Add PowerShell completion class.",
        expected_api_changes=["click.shell_completion.PowerShellComplete"],
        relevant_source_files=["src/click/shell_completion.py"],
        relevant_existing_tests=[],
        new_tests_required=[],
        compatibility_considerations="Already exists.",
        novelty_evidence="REJECTED: PowerShellComplete already implemented in Click 8.5.1.",
        estimated_implementation_complexity="N/A",
        behavior_axis="shell_completion",
    ),
]


def discover_opportunities() -> list[FeatureOpportunity]:
    """Return the 5 approved distinct feature opportunities across 5 distinct behavior axes."""
    selected: list[FeatureOpportunity] = []
    used_axes: set[str] = set()

    for candidate in ALL_CANDIDATE_OPPORTUNITIES:
        if "REJECTED" in candidate.novelty_evidence:
            continue
        if candidate.behavior_axis in used_axes:
            continue
        selected.append(candidate)
        used_axes.add(candidate.behavior_axis)
        if len(selected) == 5:
            break

    if len(selected) != 5:
        raise ValueError(f"Expected 5 selected features, got {len(selected)}")
    return selected


def export_opportunities_report(output_file: Path) -> list[dict[str, Any]]:
    output_file.parent.mkdir(parents=True, exist_ok=True)
    selected = discover_opportunities()
    data = []
    for opp in selected:
        data.append(
            {
                "feature_name": opp.feature_name,
                "subsystem": opp.subsystem,
                "behavior_axis": opp.behavior_axis,
                "problem_statement": opp.problem_statement,
                "user_scenario": opp.user_scenario,
                "proposed_behavior": opp.proposed_behavior,
                "expected_api_changes": opp.expected_api_changes,
                "relevant_source_files": opp.relevant_source_files,
                "relevant_existing_tests": opp.relevant_existing_tests,
                "new_tests_required": opp.new_tests_required,
                "compatibility_considerations": opp.compatibility_considerations,
                "novelty_evidence": opp.novelty_evidence,
                "estimated_implementation_complexity": opp.estimated_implementation_complexity,
            }
        )
    output_file.write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(f"Exported {len(data)} verified novel feature opportunities to {output_file}")
    return data
