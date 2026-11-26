from __future__ import annotations

import ast
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

from autobench.models import RepositoryInventory


class RepositoryASTVisitor(ast.NodeVisitor):
    def __init__(self, filename: str) -> None:
        self.filename = filename
        self.classes: list[dict[str, Any]] = []
        self.functions: list[dict[str, Any]] = []
        self.decorators: list[dict[str, Any]] = []
        self.public_apis: list[dict[str, Any]] = []
        self.cli_commands: list[dict[str, Any]] = []
        self.cli_options: list[dict[str, Any]] = []
        self.all_exports: list[str] = []

    def visit_Assign(self, node: ast.Assign) -> None:
        for target in node.targets:
            if isinstance(target, ast.Name) and target.id == "__all__":
                if isinstance(node.value, (ast.List, ast.Tuple)):
                    for elt in node.value.elts:
                        if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                            self.all_exports.append(elt.value)
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        base_names: list[str] = []
        for b in node.bases:
            if isinstance(b, ast.Name):
                base_names.append(b.id)
            elif isinstance(b, ast.Attribute):
                base_names.append(f"{ast.unparse(b.value)}.{b.attr}")

        methods: list[str] = []
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                methods.append(item.name)

        doc = ast.get_docstring(node) or ""
        class_info = {
            "file": self.filename,
            "name": node.name,
            "line": node.lineno,
            "bases": base_names,
            "methods": methods,
            "docstring": doc.split("\n")[0] if doc else "",
        }
        self.classes.append(class_info)

        # Detect CLI core components
        if any(base in {"Command", "Group", "MultiCommand", "BaseCommand"} for base in base_names):
            self.cli_commands.append(class_info)
        if any(base in {"Parameter", "Option", "Argument", "ParamType"} for base in base_names):
            self.cli_options.append(class_info)

        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._record_func(node)
        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._record_func(node)
        self.generic_visit(node)

    def _record_func(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        decorator_names: list[str] = []
        for d in node.decorator_list:
            if isinstance(d, ast.Name):
                decorator_names.append(d.id)
            elif isinstance(d, ast.Call):
                if isinstance(d.func, ast.Name):
                    decorator_names.append(d.func.id)
                elif isinstance(d.func, ast.Attribute):
                    decorator_names.append(f"{ast.unparse(d.func.value)}.{d.func.attr}")
            elif isinstance(d, ast.Attribute):
                decorator_names.append(f"{ast.unparse(d.value)}.{d.attr}")

        doc = ast.get_docstring(node) or ""
        func_info = {
            "file": self.filename,
            "name": node.name,
            "line": node.lineno,
            "args": [a.arg for a in node.args.args],
            "decorators": decorator_names,
            "docstring": doc.split("\n")[0] if doc else "",
        }
        self.functions.append(func_info)

        if not node.name.startswith("_"):
            self.public_apis.append(func_info)


def analyze_python_repository(root: Path, source_root: str = "src/click", test_root: str = "tests") -> RepositoryInventory:
    src_dir = root / source_root
    test_dir = root / test_root

    source_files = sorted(str(p.relative_to(root)).replace("\\", "/") for p in src_dir.rglob("*.py"))
    test_files = sorted(str(p.relative_to(root)).replace("\\", "/") for p in test_dir.rglob("test_*.py"))

    modules: list[str] = []
    classes: list[dict[str, Any]] = []
    functions: list[dict[str, Any]] = []
    decorators: list[dict[str, Any]] = []
    public_apis: list[dict[str, Any]] = []
    cli_commands: list[dict[str, Any]] = []
    cli_options: list[dict[str, Any]] = []
    test_symbols: list[str] = []

    for rel in source_files:
        path = root / rel
        try:
            content = path.read_text(encoding="utf-8")
            tree = ast.parse(content, filename=rel)
        except (SyntaxError, UnicodeDecodeError):
            continue

        modules.append(rel)
        visitor = RepositoryASTVisitor(rel)
        visitor.visit(tree)

        classes.extend(visitor.classes)
        functions.extend(visitor.functions)
        public_apis.extend(visitor.public_apis)
        cli_commands.extend(visitor.cli_commands)
        cli_options.extend(visitor.cli_options)

    # Collect test symbols and map test functions
    for rel in test_files:
        path = root / rel
        try:
            content = path.read_text(encoding="utf-8")
            tree = ast.parse(content, filename=rel)
        except (SyntaxError, UnicodeDecodeError):
            continue

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test"):
                test_symbols.append(f"{rel}::{node.name}")

    return RepositoryInventory(
        root=root,
        source_files=source_files,
        test_files=test_files,
        python_modules=modules,
        classes=classes,
        functions=functions,
        test_symbols=test_symbols,
        public_apis=public_apis,
        decorators=decorators,
        cli_commands=cli_commands,
        cli_options=cli_options,
    )


def generate_inventory_report(
    inventory: RepositoryInventory,
    output_path: Path,
) -> dict[str, Any]:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "repository_root": str(inventory.root).replace("\\", "/"),
        "total_source_files": len(inventory.source_files),
        "total_test_files": len(inventory.test_files),
        "total_classes": len(inventory.classes),
        "total_functions": len(inventory.functions),
        "total_test_symbols": len(inventory.test_symbols),
        "source_files": inventory.source_files,
        "test_files": inventory.test_files,
        "classes": inventory.classes,
        "functions": inventory.functions,
        "public_apis": inventory.public_apis[:100],  # sample top public apis
        "cli_commands": inventory.cli_commands,
        "cli_options": inventory.cli_options,
        "test_symbols_sample": inventory.test_symbols[:50],
        "extension_points": [
            {
                "subsystem": "types",
                "base_class": "click.ParamType",
                "description": "Custom parameter parsing and conversion via convert() and get_metavar()",
            },
            {
                "subsystem": "options",
                "base_class": "click.Option",
                "description": "Custom option handling, mutual exclusivity, flag clustering, environment overrides",
            },
            {
                "subsystem": "formatting",
                "base_class": "click.HelpFormatter",
                "description": "Help rendering, sections, table layouts, and custom epilogues/prologues",
            },
            {
                "subsystem": "context",
                "base_class": "click.Context",
                "description": "Execution metadata, lifecycle teardown hooks (call_on_close), timing and profiling",
            },
            {
                "subsystem": "termui",
                "base_class": "click.termui",
                "description": "Interactive prompting, masked input, confirmations, progress displays",
            },
            {
                "subsystem": "commands",
                "base_class": "click.Command / click.Group",
                "description": "Command dispatch, aliases, subcommands, chaining, fallback invocation",
            },
        ],
    }
    output_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Repository inventory written to {output_path}")
    print(f"Summary: {len(inventory.source_files)} sources, {len(inventory.test_files)} tests, {len(inventory.classes)} classes, {len(inventory.functions)} functions, {len(inventory.test_symbols)} test symbols.")
    return payload
