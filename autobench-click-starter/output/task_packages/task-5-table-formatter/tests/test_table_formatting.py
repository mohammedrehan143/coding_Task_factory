import click
from click.testing import CliRunner
import pytest


def test_format_table_basic():
    headers = ["ID", "Name", "Role"]
    rows = [
        ["1", "Alice", "Admin"],
        ["2", "Bob", "User"],
    ]
    out = click.format_table(headers, rows)
    lines = out.splitlines()
    assert len(lines) == 4
    assert lines[0].startswith("ID")
    assert "---" in lines[1]
    assert "Alice" in lines[2]
    assert "Bob" in lines[3]


def test_format_table_variable_lengths():
    headers = ["Service", "Status"]
    rows = [
        ["authentication-service", "active"],
        ["db", "active"],
    ]
    out = click.format_table(headers, rows)
    lines = out.splitlines()
    assert len(lines[1].split()[0]) == len("authentication-service")


def test_format_table_max_width_truncation():
    headers = ["Title", "Desc"]
    rows = [
        ["Note", "This is a very long description that exceeds max column width"],
    ]
    out = click.format_table(headers, rows, max_column_width=15)
    assert "..." in out
    assert "This is a ve..." in out


def test_format_table_empty_rows():
    headers = ["ColA", "ColB"]
    out = click.format_table(headers, [])
    lines = out.splitlines()
    assert len(lines) == 2
    assert "ColA" in lines[0]
    assert "----" in lines[1]


def test_format_table_type_coercion():
    headers = ["Count", "Active", "Data"]
    rows = [
        [42, True, None],
    ]
    out = click.format_table(headers, rows)
    assert "42" in out
    assert "True" in out


def test_echo_table_output_stream():
    @click.command()
    def cli():
        click.echo_table(["K", "V"], [["key1", "val1"]])

    runner = CliRunner()
    result = runner.invoke(cli)
    assert result.exit_code == 0
    assert "key1" in result.output
    assert "val1" in result.output
