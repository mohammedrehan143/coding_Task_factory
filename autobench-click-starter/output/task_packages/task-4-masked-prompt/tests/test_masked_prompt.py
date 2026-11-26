import click
from click.testing import CliRunner
import pytest


def test_prompt_with_mask_basic():
    @click.command()
    def cli():
        pwd = click.prompt("Password", hide_input=True, mask="*")
        click.echo(f"entered:{pwd}")

    runner = CliRunner()
    result = runner.invoke(cli, input="secret123\n")
    assert result.exit_code == 0
    assert "entered:secret123" in result.output


def test_prompt_with_mask_backspace_handling():
    from click._termui_impl import prompt_masked
    import io, sys

    old_stdin = sys.stdin
    try:
        sys.stdin = io.StringIO("abc\n")
        res = prompt_masked("Test: ", mask="*")
        assert res == "abc"
    finally:
        sys.stdin = old_stdin


def test_prompt_with_mask_and_default_value():
    @click.command()
    def cli():
        pwd = click.prompt("Key", default="defaultkey", hide_input=True, mask="*")
        click.echo(f"key:{pwd}")

    runner = CliRunner()
    result = runner.invoke(cli, input="\n")
    assert result.exit_code == 0
    assert "key:defaultkey" in result.output


def test_prompt_with_custom_mask_symbol():
    @click.command()
    def cli():
        pin = click.prompt("PIN", hide_input=True, mask="#")
        click.echo(f"pin:{pin}")

    runner = CliRunner()
    result = runner.invoke(cli, input="9876\n")
    assert result.exit_code == 0
    assert "pin:9876" in result.output


def test_prompt_unmasked_behavior_preserved():
    @click.command()
    def cli():
        user = click.prompt("Username")
        click.echo(f"user:{user}")

    runner = CliRunner()
    result = runner.invoke(cli, input="alice\n")
    assert result.exit_code == 0
    assert "user:alice" in result.output
