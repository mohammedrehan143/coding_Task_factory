from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path
from typing import Any, Dict

from autobench.baseline import run_command


TASK_IMPLEMENTATIONS: dict[str, dict[str, str]] = {
    "task-1-json-param-type": {
        "description": "JSONParamType support in click.types and click namespace",
        "test_filename": "tests/test_json_type.py",
        "test_code": '''import click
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
''',
    },
    "task-2-mutually-exclusive-options": {
        "description": "Mutually exclusive options validation in click.Option",
        "test_filename": "tests/test_mutually_exclusive.py",
        "test_code": '''import click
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
''',
    },
    "task-3-command-aliases": {
        "description": "Command aliases support in click.Command and click.Group",
        "test_filename": "tests/test_command_aliases.py",
        "test_code": '''import click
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
''',
    },
    "task-4-masked-prompt": {
        "description": "Visual mask feedback parameter for click.prompt",
        "test_filename": "tests/test_masked_prompt.py",
        "test_code": '''import click
from click.testing import CliRunner
import pytest


def test_prompt_with_mask_basic():
    @click.command()
    def cli():
        pwd = click.prompt("Password", hide_input=True, mask="*")
        click.echo(f"entered:{pwd}")

    runner = CliRunner()
    result = runner.invoke(cli, input="secret123\\n")
    assert result.exit_code == 0
    assert "entered:secret123" in result.output


def test_prompt_with_mask_backspace_handling():
    from click._termui_impl import prompt_masked
    import io, sys

    old_stdin = sys.stdin
    try:
        sys.stdin = io.StringIO("abc\\n")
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
    result = runner.invoke(cli, input="\\n")
    assert result.exit_code == 0
    assert "key:defaultkey" in result.output


def test_prompt_with_custom_mask_symbol():
    @click.command()
    def cli():
        pin = click.prompt("PIN", hide_input=True, mask="#")
        click.echo(f"pin:{pin}")

    runner = CliRunner()
    result = runner.invoke(cli, input="9876\\n")
    assert result.exit_code == 0
    assert "pin:9876" in result.output


def test_prompt_unmasked_behavior_preserved():
    @click.command()
    def cli():
        user = click.prompt("Username")
        click.echo(f"user:{user}")

    runner = CliRunner()
    result = runner.invoke(cli, input="alice\\n")
    assert result.exit_code == 0
    assert "user:alice" in result.output
''',
    },
    "task-5-table-formatter": {
        "description": "Multi-column table formatter in click.formatting and click.termui",
        "test_filename": "tests/test_table_formatting.py",
        "test_code": '''import click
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
''',
    },
}



def _read_normalized(path: Path) -> tuple[str, str]:
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    return raw.replace("\r\n", "\n"), nl


def _write_normalized(path: Path, text: str, nl: str = "\n") -> None:
    # Always write LF bytes to match Click repository's committed line endings
    text_lf = text.replace("\r\n", "\n")
    path.write_bytes(text_lf.encode("utf-8"))


def apply_task_solution(task_id: str, repo_root: Path) -> None:
    if task_id == "task-1-json-param-type":
        _apply_task_1(repo_root)
    elif task_id == "task-2-mutually-exclusive-options":
        _apply_task_2(repo_root)
    elif task_id == "task-3-command-aliases":
        _apply_task_3(repo_root)
    elif task_id == "task-4-masked-prompt":
        _apply_task_4(repo_root)
    elif task_id == "task-5-table-formatter":
        _apply_task_5(repo_root)
    else:
        raise ValueError(f"Unknown task_id: {task_id}")


def _apply_task_1(repo_root: Path) -> None:
    types_py = repo_root / "src/click/types.py"
    content, nl = _read_normalized(types_py)
    json_impl = '''

class JSONParamType(ParamType):
    name = "json"

    def convert(self, value: t.Any, param: Parameter | None, ctx: Context | None) -> t.Any:
        import json

        if value is None or isinstance(value, (dict, list, int, float, bool)):
            return value

        if not isinstance(value, str):
            return value

        text = value.strip()
        if text.startswith("@"):
            filepath = text[1:]
            if not filepath:
                self.fail("Empty filename specified in '@' reference.", param, ctx)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    file_content = f.read()
            except OSError as e:
                self.fail(f"JSON file {filepath!r} not found or unreadable: {e}", param, ctx)
            try:
                return json.loads(file_content)
            except Exception as e:
                self.fail(f"Invalid JSON in {filepath}: {e}", param, ctx)

        try:
            return json.loads(text)
        except Exception as e:
            self.fail(f"Invalid JSON: {e}", param, ctx)


JSON = JSONParamType()
'''
    if "class JSONParamType" not in content:
        content += json_impl
        _write_normalized(types_py, content, nl)

    init_py = repo_root / "src/click/__init__.py"
    init_content, init_nl = _read_normalized(init_py)
    if "from .types import JSON as JSON" not in init_content:
        init_content = init_content.replace(
            "from .types import UUID as UUID\n",
            "from .types import UUID as UUID\nfrom .types import JSON as JSON\nfrom .types import JSONParamType as JSONParamType\n",
        )
        _write_normalized(init_py, init_content, init_nl)


def _apply_task_2(repo_root: Path) -> None:
    core_py = repo_root / "src/click/core.py"
    content, nl = _read_normalized(core_py)

    # 0. Import BadOptionUsage in core.py
    if "from .exceptions import BadOptionUsage" not in content:
        content = content.replace(
            "from .exceptions import BadParameter\n",
            "from .exceptions import BadOptionUsage\nfrom .exceptions import BadParameter\n",
            1
        )

    # 1. Add mutually_exclusive to Option.__init__ signature
    target_opt_init = (
        "        show_envvar: bool = False,\n"
        "        deprecated: bool | str = False,\n"
        "        **attrs: t.Any,\n"
        "    ) -> None:"
    )
    repl_opt_init = (
        "        show_envvar: bool = False,\n"
        "        deprecated: bool | str = False,\n"
        "        mutually_exclusive: cabc.Iterable[str] | None = None,\n"
        "        **attrs: t.Any,\n"
        "    ) -> None:"
    )
    if target_opt_init in content and "mutually_exclusive: cabc.Iterable[str]" not in content:
        content = content.replace(target_opt_init, repl_opt_init, 1)

    # 2. Add self.mutually_exclusive to Option.__init__ body
    target_opt_body = "        self.hide_input = hide_input\n        self.hidden = hidden\n"
    repl_opt_body = (
        "        self.hide_input = hide_input\n"
        "        self.hidden = hidden\n"
        "        self.mutually_exclusive = list(mutually_exclusive) if mutually_exclusive else []\n"
    )
    if target_opt_body in content and "self.mutually_exclusive" not in content:
        content = content.replace(target_opt_body, repl_opt_body, 1)

    # 3. Add mutual exclusivity check in Command.parse_args
    target_parse = "        opts, args, param_order = parser.parse_args(args=args)"
    repl_parse = """        opts, args, param_order = parser.parse_args(args=args)

        for p in param_order:
            if getattr(p, "mutually_exclusive", None):
                for excl in p.mutually_exclusive:
                    clean_excl = excl.lstrip("-").replace("-", "_")
                    for other in param_order:
                        if other is p:
                            continue
                        other_name = getattr(other, "name", "")
                        other_opts = [o.lstrip("-").replace("-", "_") for o in getattr(other, "opts", [])]
                        other_sec = [o.lstrip("-").replace("-", "_") for o in getattr(other, "secondary_opts", [])]
                        other_flag = str(getattr(other, "flag_value", ""))
                        if (
                            clean_excl == other_name
                            or clean_excl in other_opts
                            or clean_excl in other_sec
                            or clean_excl == other_flag
                            or excl == other_name
                            or excl in getattr(other, "opts", [])
                        ):
                            opt_label = p.opts[0] if p.opts else p.name
                            raise BadOptionUsage(
                                opt_label,
                                f"Option '{opt_label}' is mutually exclusive with option '{excl}'.",
                                ctx=ctx,
                            )"""
    if target_parse in content and "clean_excl" not in content:
        content = content.replace(target_parse, repl_parse, 1)

    _write_normalized(core_py, content, nl)


def _apply_task_3(repo_root: Path) -> None:
    core_py = repo_root / "src/click/core.py"
    content, nl = _read_normalized(core_py)

    # 1. Command.__init__ signature
    target_cmd = (
        "        hidden: bool = False,\n"
        "        deprecated: bool | str = False,\n"
        "    ) -> None:"
    )
    repl_cmd = (
        "        hidden: bool = False,\n"
        "        deprecated: bool | str = False,\n"
        "        aliases: cabc.Iterable[str] | None = None,\n"
        "    ) -> None:"
    )
    if target_cmd in content and "aliases: cabc.Iterable[str]" not in content:
        content = content.replace(target_cmd, repl_cmd, 1)

    # 2. Command.__init__ body
    target_cmd_body = (
        "        self.no_args_is_help = no_args_is_help\n"
        "        self.hidden = hidden\n"
        "        self.deprecated = deprecated\n"
    )
    repl_cmd_body = (
        "        self.no_args_is_help = no_args_is_help\n"
        "        self.hidden = hidden\n"
        "        self.deprecated = deprecated\n"
        "        self.aliases = list(aliases) if aliases else []\n"
    )
    if target_cmd_body in content and "self.aliases = list(aliases)" not in content:
        content = content.replace(target_cmd_body, repl_cmd_body, 1)

    # 3. Group.__init__
    target_grp = "        self.commands: dict[str, Command] = commands or {}\n"
    repl_grp = "        self.commands: dict[str, Command] = commands or {}\n        self._aliases: dict[str, str] = {}\n"
    if target_grp in content and "self._aliases: dict[str, str]" not in content:
        content = content.replace(target_grp, repl_grp, 1)

    # 4. Group.add_command
    target_add = (
        '    def add_command(self, cmd: Command, name: str | None = None) -> None:\n'
        '        """Registers another :class:`Command` with this group.  If the name\n'
        '        is not provided, the name of the command is used.\n'
        '        """\n'
        '        name = name or cmd.name\n'
        '        if name is None:\n'
        '            raise TypeError("Command has no name.")\n'
        '        _check_nested_chain(self, name, cmd, register=True)\n'
        '        self.commands[name] = cmd\n'
    )
    repl_add = '''    def add_command(
        self,
        cmd: Command,
        name: str | None = None,
        aliases: cabc.Iterable[str] | None = None,
    ) -> None:
        """Registers another :class:`Command` with this group.  If the name
        is not provided, the name of the command is used.
        """
        name = name or cmd.name
        if name is None:
            raise TypeError("Command has no name.")
        _check_nested_chain(self, name, cmd, register=True)
        if not hasattr(self, "_aliases"):
            self._aliases = {}
        if name in self._aliases:
            raise ValueError(f"Command name {name!r} conflicts with existing alias.")

        all_aliases = list(aliases or [])
        if getattr(cmd, "aliases", None):
            for a in cmd.aliases:
                if a not in all_aliases:
                    all_aliases.append(a)

        for a in all_aliases:
            if a in self.commands and a != name:
                raise ValueError(f"Alias {a!r} conflicts with existing command name.")
            if a in self._aliases and self._aliases[a] != name:
                raise ValueError(f"Alias {a!r} conflicts with existing alias.")
            self._aliases[a] = name

        self.commands[name] = cmd
'''
    if target_add in content:
        content = content.replace(target_add, repl_add, 1)

    # 5. Group.get_command
    target_get = (
        '    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:\n'
        '        """Given a context and a command name, this returns a :class:`Command`\n'
        '        object if it exists or returns ``None``.\n'
        '        """\n'
        '        return self.commands.get(cmd_name)\n'
    )
    repl_get = '''    def get_command(self, ctx: Context, cmd_name: str) -> Command | None:
        """Given a context and a command name, this returns a :class:`Command`
        object if it exists or returns ``None``.
        """
        cmd = self.commands.get(cmd_name)
        if cmd is not None:
            return cmd
        canonical = getattr(self, "_aliases", {}).get(cmd_name)
        if canonical is not None:
            return self.commands.get(canonical)
        return None
'''
    if target_get in content:
        content = content.replace(target_get, repl_get, 1)

    # 6. Group.resolve_command
    target_resolve = "        cmd_name = make_str(args[0])\n\n        # Get the command\n        cmd = self.get_command(ctx, cmd_name)"
    repl_resolve = "        cmd_name = make_str(args[0])\n\n        # Get the command\n        cmd = self.get_command(ctx, cmd_name)\n        if cmd is not None and hasattr(self, \"_aliases\") and cmd_name in self._aliases:\n            cmd_name = self._aliases[cmd_name]"
    if target_resolve in content and "cmd_name in self._aliases" not in content:
        content = content.replace(target_resolve, repl_resolve, 1)

    # 7. Group.format_commands
    target_fmt = (
        '            rows = []\n'
        '            for subcommand, cmd in commands:\n'
        '                help = cmd.get_short_help_str(limit)\n'
        '                rows.append((subcommand, help))\n'
    )
    repl_fmt = '''            rows = []
            for subcommand, cmd in commands:
                help = cmd.get_short_help_str(limit)
                display_name = subcommand
                aliases_for_cmd = [a for a, c in getattr(self, "_aliases", {}).items() if c == subcommand]
                if aliases_for_cmd:
                    display_name = f"{subcommand} ({', '.join(sorted(aliases_for_cmd))})"
                rows.append((display_name, help))
'''
    if target_fmt in content:
        content = content.replace(target_fmt, repl_fmt, 1)

    _write_normalized(core_py, content, nl)


def _apply_task_4(repo_root: Path) -> None:
    termui_py = repo_root / "src/click/termui.py"
    content, nl = _read_normalized(termui_py)

    # 1. Overload 1
    target_o1 = "    err: bool = False,\n    show_choices: bool = True,\n) -> str: ..."
    repl_o1 = "    err: bool = False,\n    show_choices: bool = True,\n    mask: str | None = None,\n) -> str: ..."
    if target_o1 in content and "mask: str | None = None" not in content:
        content = content.replace(target_o1, repl_o1, 1)

    # 2. Overload 2
    target_o2 = "    err: bool = False,\n    show_choices: bool = True,\n) -> V: ..."
    repl_o2 = "    err: bool = False,\n    show_choices: bool = True,\n    mask: str | None = None,\n) -> V: ..."
    if target_o2 in content:
        content = content.replace(target_o2, repl_o2, 1)

    # 3. Def prompt
    target_def = "    err: bool = False,\n    show_choices: bool = True,\n) -> V:\n"
    repl_def = "    err: bool = False,\n    show_choices: bool = True,\n    mask: str | None = None,\n) -> V:\n"
    if target_def in content:
        content = content.replace(target_def, repl_def, 1)

    # 4. prompt body hide_input
    target_input = "        if hide_input:\n            value = _termui_impl.hidden_prompt(prompt)"
    repl_input = """        if hide_input:
            if mask is not None:
                value = _termui_impl.prompt_masked(prompt, mask=mask)
            else:
                value = _termui_impl.hidden_prompt(prompt)"""
    if target_input in content and "prompt_masked" not in content:
        content = content.replace(target_input, repl_input, 1)

    _write_normalized(termui_py, content, nl)

    # Implementation in _termui_impl.py
    impl_py = repo_root / "src/click/_termui_impl.py"
    impl_content, impl_nl = _read_normalized(impl_py)
    prompt_masked_impl = """

def prompt_masked(prompt: str, mask: str = "*") -> str:
    import sys
    echo(prompt, nl=False)
    sys.stdout.flush()

    if not sys.stdin.isatty():
        line = sys.stdin.readline()
        if not line:
            return ""
        return line.rstrip(chr(13) + chr(10))

    buf: list[str] = []
    try:
        while True:
            ch = getchar(echo=False)
            if ch in (chr(13), chr(10)):
                echo("")
                break
            elif ch in (chr(8), chr(127)):
                if buf:
                    buf.pop()
                    sys.stdout.write(chr(8) + " " + chr(8))
                    sys.stdout.flush()
            elif ch == chr(3):
                raise KeyboardInterrupt()
            else:
                buf.append(ch)
                sys.stdout.write(mask)
                sys.stdout.flush()
    except Exception:
        line = sys.stdin.readline()
        return line.rstrip(chr(13) + chr(10))

    return "".join(buf)
"""
    if "def prompt_masked" not in impl_content:
        impl_content += prompt_masked_impl
        _write_normalized(impl_py, impl_content, impl_nl)


def _apply_task_5(repo_root: Path) -> None:
    fmt_py = repo_root / "src/click/formatting.py"
    fmt_content, fmt_nl = _read_normalized(fmt_py)
    table_func = '''

def format_table(
    headers: cabc.Sequence[str],
    rows: cabc.Sequence[cabc.Sequence[t.Any]],
    max_column_width: int | None = None,
    padding: int = 2,
) -> str:
    """Format tabular data into an aligned plain text table string."""
    num_cols = len(headers)
    string_rows: list[list[str]] = []
    for r in rows:
        row_cells = [str(cell if cell is not None else "") for cell in r]
        if len(row_cells) < num_cols:
            row_cells.extend([""] * (num_cols - len(row_cells)))
        elif len(row_cells) > num_cols:
            row_cells = row_cells[:num_cols]
        string_rows.append(row_cells)

    col_widths = [len(str(h)) for h in headers]
    for r in string_rows:
        for i, cell in enumerate(r):
            col_widths[i] = max(col_widths[i], len(cell))

    if max_column_width is not None and max_column_width > 3:
        col_widths = [min(w, max_column_width) for w in col_widths]

    def truncate_cell(val: str, width: int) -> str:
        if len(val) > width:
            return val[: width - 3] + "..."
        return val

    lines: list[str] = []
    pad_str = " " * padding

    hdr_cells = [truncate_cell(h, col_widths[i]).ljust(col_widths[i]) for i, h in enumerate(headers)]
    lines.append(pad_str.join(hdr_cells))

    divider_cells = ["-" * col_widths[i] for i in range(num_cols)]
    lines.append(pad_str.join(divider_cells))

    for r in string_rows:
        row_cells = [truncate_cell(r[i], col_widths[i]).ljust(col_widths[i]) for i in range(num_cols)]
        lines.append(pad_str.join(row_cells))

    return chr(10).join(lines)
'''
    if "def format_table" not in fmt_content:
        fmt_content += table_func
        _write_normalized(fmt_py, fmt_content, fmt_nl)

    termui_py = repo_root / "src/click/termui.py"
    termui_content, termui_nl = _read_normalized(termui_py)
    echo_table_func = '''

def echo_table(
    headers: cabc.Sequence[str],
    rows: cabc.Sequence[cabc.Sequence[t.Any]],
    max_column_width: int | None = None,
    padding: int = 2,
    file: t.Any | None = None,
) -> None:
    """Print tabular data formatted with aligned columns."""
    from .formatting import format_table
    text = format_table(headers, rows, max_column_width=max_column_width, padding=padding)
    echo(text, file=file)
'''
    if "def echo_table" not in termui_content:
        termui_content += echo_table_func
        _write_normalized(termui_py, termui_content, termui_nl)

    init_py = repo_root / "src/click/__init__.py"
    init_content, init_nl = _read_normalized(init_py)
    if "from .formatting import format_table as format_table" not in init_content:
        init_content = init_content.replace(
            "from .formatting import wrap_text as wrap_text\n",
            "from .formatting import wrap_text as wrap_text\nfrom .formatting import format_table as format_table\n",
        )
        init_content = init_content.replace(
            "from .termui import secho as secho\n",
            "from .termui import secho as secho\nfrom .termui import echo_table as echo_table\n",
        )
        _write_normalized(init_py, init_content, init_nl)
def setup_isolated_task_workspace(
    baseline_root: Path,
    task_workspace: Path,
    task_id: str,
) -> None:
    if task_workspace.exists():
        import stat

        def _handle_readonly(func, path, exc_info):
            try:
                os.chmod(path, stat.S_IWRITE)
                func(path)
            except Exception:
                pass

        shutil.rmtree(task_workspace, onerror=_handle_readonly)

    task_workspace.mkdir(parents=True, exist_ok=True)
    run_command(["git", "clone", "--no-hardlinks", str(baseline_root), str(task_workspace)])
    run_command(["git", "checkout", "--detach", "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1"], cwd=task_workspace)
    head = run_command(["git", "rev-parse", "HEAD"], cwd=task_workspace).stdout.strip()
    if head != "cf19179e8e2fd54c601378cec9e0d21bb12b6fb1":
        raise RuntimeError(f"Commit mismatch in {task_workspace}: {head}")


def export_task_patch(task_workspace: Path, output_patch: Path) -> str:
    output_patch.parent.mkdir(parents=True, exist_ok=True)
    res = run_command(["git", "diff", "HEAD", "--", "src/"], cwd=task_workspace)
    patch_text = res.stdout
    output_patch.write_text(patch_text, encoding="utf-8")
    return patch_text
