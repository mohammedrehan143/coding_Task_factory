# Add mutually exclusive options validation constraint

## Overview

In command-line tools, certain options cannot logically be used together (e.g., --verbose vs --quiet, --json vs --plain, --tcp vs --udp). Click currently offers no native declarative option mutual exclusivity, forcing developers to write repetitive manual conditional checks inside every command body.

## User Scenario

A developer writes: @click.option('--tcp', is_flag=True, mutually_exclusive=['udp']) and @click.option('--udp', is_flag=True, mutually_exclusive=['tcp']). When a user runs the CLI with both '--tcp --udp', Click automatically aborts with a clean BadOptionUsage error informing the user of the conflict.

## Relevant Files

Modify the following Click source files:
`src/click/core.py`, `src/click/decorators.py`

## Requirements

- Add 'mutually_exclusive' parameter (list[str] | tuple[str, ...] | None) to click.Option.__init__.
- Expose 'mutually_exclusive' parameter on the @click.option decorator.
- In Option.handle_parse_result, if an option is provided by the user, verify whether any option listed in mutually_exclusive was also provided in opts.
- Raise click.BadOptionUsage when two mutually exclusive options are supplied together.
- The error message must clearly identify the conflicting options.
- Default values for options must not trigger a mutual exclusivity conflict if the option was not explicitly passed on the CLI.

## Non-Goals

- Do not implement complex boolean expression trees (e.g. (A and B) or C).
- Do not modify how Arguments are parsed.

## Acceptance Criteria

- @click.option(..., mutually_exclusive=[...]) is supported without errors.
- Specifying two mutually exclusive options on the CLI raises BadOptionUsage (exit code 2).
- Specifying only one of the mutually exclusive options passes and executes the command.
- Specifying neither option passes and executes the command.
- Default option values do not trigger false conflicts.
- All existing option tests pass without regressions.

## Edge Cases

- Option matching works whether referenced by parameter name ('tcp') or flag name ('--tcp').
- Multiple options mutually exclusive in a group (e.g. A exclusive with B and C).
- Multiple values with multiple=True.

## Verification

Your implementation must pass all targeted pytest test cases in `tests/test_mutually_exclusive.py` and maintain full regression compatibility with the existing Click test suite.
