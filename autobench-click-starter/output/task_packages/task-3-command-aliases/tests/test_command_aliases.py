import click
from click.testing import CliRunner
import pytest


def test_invoke_command_via_alias():
    @click.group()
    def cli():
        pass

    @cli.command("status", aliases=["st"])
    def status():
        click.echo("status executed")

    runner = CliRunner()
    res1 = runner.invoke(cli, ["status"])
    assert res1.exit_code == 0
    assert "status executed" in res1.output

    res2 = runner.invoke(cli, ["st"])
    assert res2.exit_code == 0
    assert "status executed" in res2.output


def test_invoke_command_via_multiple_aliases():
    @click.group()
    def cli():
        pass

    @cli.command("checkout", aliases=["co", "switch"])
    def checkout():
        click.echo("checked out")

    runner = CliRunner()
    res1 = runner.invoke(cli, ["co"])
    assert res1.exit_code == 0 and "checked out" in res1.output
    res2 = runner.invoke(cli, ["switch"])
    assert res2.exit_code == 0 and "checked out" in res2.output


def test_canonical_name_in_context():
    canonical_invoked = None

    @click.group()
    @click.pass_context
    def cli(ctx):
        pass

    @cli.command("deploy", aliases=["dp"])
    @click.pass_context
    def deploy(ctx):
        nonlocal canonical_invoked
        canonical_invoked = ctx.info_name

    runner = CliRunner()
    runner.invoke(cli, ["dp"])
    assert canonical_invoked == "deploy"


def test_aliases_rendered_in_group_help():
    @click.group()
    def cli():
        pass

    @cli.command("commit", aliases=["ci"], help="Record changes")
    def commit():
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "commit (ci)" in result.output


def test_alias_collision_with_command_raises():
    @click.group()
    def cli():
        pass

    @cli.command("status")
    def status():
        pass

    with pytest.raises(ValueError, match="conflicts with existing command"):
        @cli.command("state", aliases=["status"])
        def state():
            pass
