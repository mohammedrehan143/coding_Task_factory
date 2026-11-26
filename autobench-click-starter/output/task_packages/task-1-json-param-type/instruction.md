# Add JSON parameter type for structured CLI arguments and options

## Overview

Modern CLI applications frequently receive structured configuration payloads as JSON objects, arrays, or references to JSON files. Click currently lacks a native JSON parameter type, forcing developers to accept raw strings and manually execute json.loads() with boilerplate error handling.

## User Scenario

A developer defines a command option: @click.option('--config', type=click.JSON) Users can provide inline JSON '--config {"key": 123}' or a file pointer '--config @settings.json'. The command callback receives the parsed Python object directly. If the JSON is invalid or the file is missing, Click prints a standard BadParameter error.

## Relevant Files

Modify the following Click source files:
`src/click/types.py`, `src/click/__init__.py`

## Requirements

- Implement JSONParamType subclassing click.ParamType in src/click/types.py.
- Export JSONParamType and singleton instance JSON in src/click/types.py and src/click/__init__.py.
- Support parsing inline JSON strings into Python dicts, lists, or primitive types.
- Support file references prefixed with '@' (e.g. '@path/to/file.json') by reading and parsing the file.
- Raise click.BadParameter when invalid JSON syntax is encountered, reporting the syntax error.
- Raise click.BadParameter when a referenced '@file' does not exist.
- Pass through already-parsed Python dicts or lists without re-parsing.
- Set the parameter type name to 'json'.

## Non-Goals

- Do not implement JSON Schema validation in this task.
- Do not support remote HTTP URLs for file references.
- Do not modify existing parameter types (IntParamType, File, Path, etc.).

## Acceptance Criteria

- click.JSON and click.types.JSONParamType are importable from click.
- Options with type=click.JSON convert valid JSON strings to Python objects.
- Options with type=click.JSON convert '@filepath' to Python objects.
- Options with type=click.JSON exit with code 2 and BadParameter message on invalid JSON.
- Existing Click parameter types and tests remain unaffected.

## Edge Cases

- Passing an empty string raises BadParameter.
- Passing '@' alone with no filename raises BadParameter indicating file not found.
- Passing already converted Python dict/list returns value unchanged.
- Handling JSON booleans ('true'/'false') and null ('null' -> None).

## Verification

Your implementation must pass all targeted pytest test cases in `tests/test_json_type.py` and maintain full regression compatibility with the existing Click test suite.
