# Add command aliases support for multi-command CLI groups

## Overview

Command-line tools (such as git, docker, and kubectl) commonly support short aliases for commands (e.g., 'st' for 'status', 'co' for 'checkout'). In Click 8.5.1, Group.get_command only checks self.commands by exact dictionary key, requiring custom Group subclasses to achieve aliasing.

## User Scenario

A developer creates a subcommand: @cli.command('status', aliases=['st', 'stat']) A user invoking 'mycli st' or 'mycli stat' executes the status command callback. In ctx.invoked_subcommand, the canonical name 'status' is stored. The group help listing displays the aliases next to the command.

## Relevant Files

Modify the following Click source files:
`src/click/core.py`, `src/click/decorators.py`

## Requirements

- Add 'aliases' parameter (list[str] | tuple[str, ...] | None) to click.Command.__init__.
- Expose 'aliases' parameter on @click.command and @click.group decorators.
- Support 'aliases' parameter in Group.add_command(cmd, name=None, aliases=None).
- In Group.get_command, resolve aliases to their canonical command.
- Ensure ctx.invoked_subcommand holds the canonical command name when invoked via alias.
- Display aliases in command help formatting: e.g. 'status (st, stat)'.
- Raise ValueError if an alias collides with an existing canonical command name in the group.

## Non-Goals

- Do not implement prefix fuzzy matching (e.g. 'sta' matching 'status') as part of this feature.
- Do not modify single-command standalone execution.

## Acceptance Criteria

- Commands can be invoked by any of their registered aliases.
- Invoking via alias sets ctx.invoked_subcommand to the canonical name.
- Group --help displays aliases alongside command names.
- Registering an alias that conflicts with an existing command raises ValueError.
- All existing command routing and multi-command tests pass without regressions.

## Edge Cases

- Command with empty or None aliases list behaves normally.
- Multiple aliases on a command (e.g. ['st', 'stat', 's']).
- Nested command groups with aliased subcommands.

## Verification

Your implementation must pass all targeted pytest test cases in `tests/test_command_aliases.py` and maintain full regression compatibility with the existing Click test suite.
