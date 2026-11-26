import click
from click.testing import CliRunner
import pytest


def test_json_inline_object():
    @click.command()
    @click.option("--config", type=click.JSON)
    def cli(config):
        click.echo(f"keys:{sorted(config.keys())},val:{config['a']}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--config", '{"a": 42, "b": "hello"}'])
    assert result.exit_code == 0
    assert "keys:['a', 'b'],val:42" in result.output


def test_json_inline_array():
    @click.command()
    @click.option("--items", type=click.JSON)
    def cli(items):
        click.echo(f"count:{len(items)},sum:{sum(items)}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--items", "[10, 20, 30]"])
    assert result.exit_code == 0
    assert "count:3,sum:60" in result.output


def test_json_inline_primitives():
    @click.command()
    @click.option("--val", type=click.JSON)
    def cli(val):
        click.echo(f"type:{type(val).__name__},val:{val}")

    runner = CliRunner()
    res1 = runner.invoke(cli, ["--val", "true"])
    assert res1.exit_code == 0 and "type:bool,val:True" in res1.output
    res2 = runner.invoke(cli, ["--val", "123.45"])
    assert res2.exit_code == 0 and "type:float,val:123.45" in res2.output


def test_json_file_reference(tmp_path):
    f = tmp_path / "test.json"
    f.write_text('{"host": "127.0.0.1", "port": 9000}', encoding="utf-8")

    @click.command()
    @click.option("--cfg", type=click.JSON)
    def cli(cfg):
        click.echo(f"{cfg['host']}:{cfg['port']}")

    runner = CliRunner()
    result = runner.invoke(cli, ["--cfg", f"@{f}"])
    assert result.exit_code == 0
    assert "127.0.0.1:9000" in result.output


def test_json_invalid_inline_syntax():
    @click.command()
    @click.option("--config", type=click.JSON)
    def cli(config):
        click.echo("ok")

    runner = CliRunner()
    result = runner.invoke(cli, ["--config", '{"bad": json'])
    assert result.exit_code != 0
    assert "Invalid JSON" in result.output


def test_json_missing_file_reference():
    @click.command()
    @click.option("--config", type=click.JSON)
    def cli(config):
        click.echo("ok")

    runner = CliRunner()
    result = runner.invoke(cli, ["--config", "@nonexistent_file_xyz.json"])
    assert result.exit_code != 0
    assert "not found" in result.output


def test_json_passthrough_object():
    t = click.types.JSONParamType()
    data = {"already": "dict"}
    assert t.convert(data, None, None) is data
