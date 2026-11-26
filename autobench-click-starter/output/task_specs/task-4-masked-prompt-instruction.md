# Add visual mask character feedback for interactive password prompts

## Overview

When using click.prompt(hide_input=True) for password entry, standard getpass completely suppresses terminal output. Users receive zero feedback that their keystrokes are registering, causing confusion and repeated typos in interactive CLIs.

## User Scenario

A security CLI asks for a token: token = click.prompt('Enter token', hide_input=True, mask='*') As the user types, each keypress prints '*', pressing backspace erases an asterisk, and pressing Enter submits the value.

## Relevant Files

Modify the following Click source files:
`src/click/termui.py`, `src/click/_termui_impl.py`

## Requirements

- Add 'mask' parameter (str | None = None) to click.prompt in src/click/termui.py.
- When hide_input=True and mask is provided (non-empty string):
- If interactive and stdin is a TTY, read character-by-character and echo the mask string for each character typed.
- Support backspace character deletion, removing the last entered character from buffer and terminal.
- Support Enter (\r or \n) to finalize and return the plain text input string.
- When run in non-interactive/CliRunner testing environments, collect input cleanly and return the string.
- If mask is None, preserve existing standard hide_input behavior (getpass).

## Non-Goals

- Do not change non-hidden prompts (hide_input=False).
- Do not alter prompt confirmation (confirm=True) logic other than passing mask.

## Acceptance Criteria

- click.prompt(..., hide_input=True, mask='*') accepts the mask parameter.
- Typing characters returns the full entered string.
- Backspace removes the previously entered character from the result.
- Default values work with masked prompts.
- Existing prompt and termui tests pass without regressions.

## Edge Cases

- mask='*' vs mask='•'.
- Pressing Enter immediately on an empty prompt returns default or raises prompt error.
- Backspace on an empty buffer does not crash or underflow.

## Verification

Your implementation must pass all targeted pytest test cases in `tests/test_masked_prompt.py` and maintain full regression compatibility with the existing Click test suite.
