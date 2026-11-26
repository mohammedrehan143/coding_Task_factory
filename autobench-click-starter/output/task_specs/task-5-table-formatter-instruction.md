# Add tabular data formatting utility for CLI output

## Overview

CLI applications frequently display tabular data such as lists of users, servers, or status items. Click currently only has a 2-column definition list formatter (write_dl in HelpFormatter), forcing developers to manually calculate column widths or add heavy third-party dependencies.

## User Scenario

A developer formats a query result: table = click.format_table(headers=['ID', 'Name', 'Status'], rows=[['1', 'Main API', 'UP'], ['2', 'Worker', 'DOWN']]) Click aligns column cells cleanly, inserts a header divider, and produces formatted text. click.echo_table(headers, rows) directly outputs the table.

## Relevant Files

Modify the following Click source files:
`src/click/formatting.py`, `src/click/termui.py`, `src/click/__init__.py`

## Requirements

- Implement format_table(headers: list[str], rows: list[list[Any]], max_column_width: int | None = None, padding: int = 2) in src/click/formatting.py.
- Implement echo_table(headers: list[str], rows: list[list[Any]], max_column_width: int | None = None, padding: int = 2, file: Any | None = None) in src/click/termui.py.
- Export format_table and echo_table in src/click/__init__.py and respective modules.
- Automatically calculate optimal width for each column based on header and cell content.
- Render a header row, followed by a dashed divider row ('-'), followed by aligned data rows.
- Convert non-string cell values (numbers, booleans, None) to string cleanly.
- If max_column_width is specified and a cell exceeds that width, truncate the cell and append '...'.
- Handle empty rows list gracefully (rendering headers and divider only).

## Non-Goals

- Do not implement full database querying or sorting.
- Do not require third-party libraries (tabulate, rich, etc.).

## Acceptance Criteria

- format_table formats headers and rows into clean aligned columns.
- Divider row separates headers from data rows.
- Cells exceeding max_column_width are truncated with '...'.
- echo_table outputs the formatted table to stdout or specified file stream.
- Existing formatting and help output tests pass without regressions.

## Edge Cases

- Empty rows list: renders headers and divider only.
- Different row lengths: pads shorter rows with empty cells.
- Rows containing integer, float, and None values.
- max_column_width smaller than column minimum padding.

## Verification

Your implementation must pass all targeted pytest test cases in `tests/test_table_formatting.py` and maintain full regression compatibility with the existing Click test suite.
