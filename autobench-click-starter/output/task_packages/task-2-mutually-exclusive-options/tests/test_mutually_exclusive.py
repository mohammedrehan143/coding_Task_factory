import click
from click.testing import CliRunner
import pytest


def test_mutually_exclusive_conflict_raises():
    @click.command()
    @click.option("--tcp", is_flag=True, mutually_exclusive=["udp"])
    @click.option("--udp", is_flag=True, mutually_exclusive=["tcp"])
    def cli(tcp, udp):
        click.echo("ok")

    runner = CliRunner()
    result = runner.invoke(cli, ["--tcp", "--udp"])
    assert result.exit_code == 2
    assert "mutually exclusive with option" in result.output


def test_mutually_exclusive_single_option_success():
    @click.command()
    @click.option("--tcp", is_flag=True, mutually_exclusive=["udp"])
    @click.option("--udp", is_flag=True, mutually_exclusive=["tcp"])
    def cli(tcp, udp):
        click.echo(f"tcp={tcp}, udp={udp}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--tcp"])
    assert result.exit_code == 0
    assert "tcp=True, udp=False" in result.output


def test_mutually_exclusive_neither_provided_success():
    @click.command()
    @click.option("--tcp", is_flag=True, mutually_exclusive=["udp"])
    @click.option("--udp", is_flag=True, mutually_exclusive=["tcp"])
    def cli(tcp, udp):
        click.echo(f"tcp={tcp}, udp={udp}")

    runner = CliRunner()
    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert "tcp=False, udp=False" in result.output


def test_mutually_exclusive_with_defaults_no_false_positive():
    @click.command()
    @click.option("--tcp", is_flag=True, default=False, mutually_exclusive=["udp"])
    @click.option("--udp", is_flag=True, default=False, mutually_exclusive=["tcp"])
    def cli(tcp, udp):
        click.echo(f"tcp={tcp}, udp={udp}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--tcp"])
    assert result.exit_code == 0
    assert "tcp=True, udp=False" in result.output


def test_mutually_exclusive_triplet_conflict():
    @click.command()
    @click.option("--json", "out_fmt", flag_value="json", mutually_exclusive=["xml", "yaml"])
    @click.option("--xml", "out_fmt", flag_value="xml", mutually_exclusive=["json", "yaml"])
    @click.option("--yaml", "out_fmt", flag_value="yaml", mutually_exclusive=["json", "xml"])
    def cli(out_fmt):
        click.echo(f"fmt={out_fmt}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--json", "--xml"])
    assert result.exit_code == 2
    assert "mutually exclusive" in result.output
