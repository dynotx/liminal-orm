"""Adds `Mapped[...]` annotations to the columns of existing schema files.

Files are parsed, not imported. Only the annotations and imports that need to change are edited, so formatting
and comments are preserved."""

from __future__ import annotations

import ast
import re
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from liminal.enums import BenchlingFieldType
from liminal.orm.annotations import (
    get_mapped_annotation_string,
    is_annotation_shadowed,
)

IGNORED_DIRECTORIES = {"__pycache__", "node_modules", "site-packages", "venv"}

# Order of the positional arguments in Column(...)
COLUMN_ARGS = ["name", "type", "required", "is_multi"]

# Names used in annotations that need to be imported, and where they come from.
ANNOTATION_IMPORTS = {
    "datetime": "datetime",
    "Mapped": "sqlalchemy.orm",
    "Any": "typing",
}
ANNOTATION_BUILTINS = {"bool", "dict", "float", "int", "list", "str"}


class CannotConvertError(Exception):
    """Raised with the reason a column can't be converted."""


@dataclass
class ModernizeResult:
    source: bytes
    new_source: bytes
    num_columns: int = 0
    # Line number and description of each column that was not converted
    skipped: list[tuple[int, str]] = field(default_factory=list)

    @property
    def is_changed(self) -> bool:
        return self.source != self.new_source


@dataclass
class _Edit:
    """Replaces the source between two positions. Lines are 1-indexed and columns are byte offsets, matching ast."""

    start: tuple[int, int]
    end: tuple[int, int]
    text: str


def find_python_files(path: Path) -> list[Path]:
    """Returns the given file, or every python file in the given directory. Skips hidden directories and environments."""
    if path.is_file():
        return [path]
    return sorted(
        file
        for file in path.rglob("*.py")
        if not any(
            part.startswith(".") or part in IGNORED_DIRECTORIES
            for part in file.relative_to(path).parts
        )
    )


def modernize_source(source: bytes) -> ModernizeResult:
    """Adds a `Mapped[...]` annotation to each Liminal Column in the source, based on its `type`, `required`, and
    `is_multi` arguments. Replaces `: SqlColumn` and `: Column` annotations, and leaves `Mapped[...]` ones as they are.
    """
    result = ModernizeResult(source=source, new_source=source)
    try:
        source.decode("utf-8")
        tree = ast.parse(source)
    except (SyntaxError, ValueError) as e:
        result.skipped.append((getattr(e, "lineno", None) or 1, f"can't parse: {e}"))
        return result

    module = _Module(tree)
    if not module.column_names:
        return result

    edits: list[_Edit] = []
    new_imports: set[str] = set()
    for cls in (node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)):
        class_names = set(_get_bound_names(cls.body))
        for statement, call in _get_columns(cls, module):
            target = (
                statement.target
                if isinstance(statement, ast.AnnAssign)
                else statement.targets[0]
            )
            label = f"{cls.name}.{ast.unparse(target)}"
            try:
                if isinstance(statement, ast.Assign) and (
                    len(statement.targets) > 1 or not isinstance(target, ast.Name)
                ):
                    raise CannotConvertError("it is assigned to more than one name")
                if isinstance(statement, ast.AnnAssign):
                    if module.is_mapped(statement.annotation):
                        continue
                    if not module.is_column(statement.annotation):
                        raise CannotConvertError(
                            f"it has a custom annotation `{ast.unparse(statement.annotation)}`"
                        )
                annotation, imports = module.get_annotation(call)
                if is_annotation_shadowed(annotation, class_names):
                    raise CannotConvertError(
                        f"a name in `{annotation}` is also an attribute of the class"
                    )
            except CannotConvertError as e:
                result.skipped.append((statement.lineno, f"{label}: {e}"))
                continue

            new_imports |= imports
            result.num_columns += 1
            if isinstance(statement, ast.AnnAssign):
                edits.append(
                    _Edit(
                        _start(statement.annotation),
                        _end(statement.annotation),
                        annotation,
                    )
                )
            else:
                edits.append(_Edit(_end(target), _end(target), f": {annotation}"))

    if not edits:
        return result
    if new_imports and module.first_import:
        newline = "\r\n" if b"\r\n" in source else "\n"
        position = _start(module.first_import)
        text = "".join(f"{line}{newline}" for line in sorted(new_imports))
        edits.append(_Edit(position, position, text))
    new_source = _apply_edits(source, edits)
    new_source = _remove_unused_column_imports(new_source, tree)
    ast.parse(new_source)
    result.new_source = new_source
    return result


class _Module:
    """The top-level imports and names of a file, used to resolve what names in the file refer to."""

    def __init__(self, tree: ast.Module) -> None:
        self.bound_names = set(_get_bound_names(tree.body))
        # Local name -> (module, name) for `from module import name`
        self.imported_names: dict[str, tuple[str, str]] = {}
        # Module -> local name for `import module`
        self.imported_modules: dict[str, str] = {}
        self.first_import: ast.stmt | None = None
        for node in tree.body:
            if not isinstance(node, (ast.Import, ast.ImportFrom)):
                continue
            if isinstance(node, ast.ImportFrom) and node.module == "__future__":
                continue
            if self.first_import is None:
                self.first_import = node
            for alias in node.names:
                if isinstance(node, ast.ImportFrom):
                    self.imported_names[alias.asname or alias.name] = (
                        "." * node.level + (node.module or ""),
                        alias.name,
                    )
                elif alias.asname or "." not in alias.name:
                    self.imported_modules[alias.name] = alias.asname or alias.name
        self.column_names = {
            local
            for local, imported in self.imported_names.items()
            if imported == ("liminal.orm.column", "Column")
        }

    def is_mapped(self, annotation: ast.expr) -> bool:
        return self._get_annotation_name(annotation) == "Mapped"

    def is_column(self, annotation: ast.expr) -> bool:
        return self._get_annotation_name(annotation) == "Column"

    def _get_annotation_name(self, annotation: ast.expr) -> str | None:
        """Returns the original name of the annotation, without type arguments. Ex: `Column` for `SqlColumn[int]`."""
        if isinstance(annotation, ast.Constant) and isinstance(annotation.value, str):
            try:
                annotation = ast.parse(annotation.value, mode="eval").body
            except SyntaxError:
                return None
        if isinstance(annotation, ast.Subscript):
            annotation = annotation.value
        if isinstance(annotation, ast.Attribute):
            return annotation.attr
        if isinstance(annotation, ast.Name):
            return self.imported_names.get(annotation.id, ("", annotation.id))[1]
        return None

    def get_annotation(self, call: ast.Call) -> tuple[str, set[str]]:
        """Returns the annotation for a Column(...) call, and the import lines it needs."""
        if any(isinstance(arg, ast.Starred) for arg in call.args) or any(
            keyword.arg is None for keyword in call.keywords
        ):
            raise CannotConvertError("its arguments are unpacked with `*` or `**`")
        args = dict(zip(COLUMN_ARGS, call.args))
        args.update({k.arg: k.value for k in call.keywords if k.arg})
        annotation = get_mapped_annotation_string(
            self._get_field_type(args.get("type")),
            required=_get_bool(args, "required"),
            is_multi=_get_bool(args, "is_multi", default=False),
        )
        imports = set()
        names = set(re.findall(r"\w+", annotation))
        if reused := names & ANNOTATION_BUILTINS & self.bound_names:
            raise CannotConvertError(f"`{sorted(reused)[0]}` is redefined in this file")
        for name in sorted(names & ANNOTATION_IMPORTS.keys()):
            local_name, import_line = self._get_local_name(name)
            annotation = re.sub(rf"\b{name}\b", local_name, annotation)
            if import_line:
                imports.add(import_line)
        return annotation, imports

    def _get_field_type(self, node: ast.expr | None) -> BenchlingFieldType:
        if (
            isinstance(node, ast.Attribute)
            and node.attr in BenchlingFieldType.__members__
            and self._get_annotation_name(node.value) == "BenchlingFieldType"
        ):
            return BenchlingFieldType[node.attr]
        raise CannotConvertError("its `type` is not written as `BenchlingFieldType.X`")

    def _get_local_name(self, name: str) -> tuple[str, str | None]:
        """Returns how to refer to a name in this file, and the import line to add if it isn't imported."""
        module = ANNOTATION_IMPORTS[name]
        for local, imported in self.imported_names.items():
            if imported == (module, name):
                return local, None
        if module in self.imported_modules:
            return f"{self.imported_modules[module]}.{name}", None
        if name in self.bound_names:
            raise CannotConvertError(f"`{name}` is redefined in this file")
        return name, f"from {module} import {name}"


def _get_columns(
    cls: ast.ClassDef, module: _Module
) -> Iterator[tuple[ast.Assign | ast.AnnAssign, ast.Call]]:
    """Yields each statement in the class body that assigns a Liminal Column."""
    for statement in cls.body:
        if (
            isinstance(statement, (ast.Assign, ast.AnnAssign))
            and isinstance(statement.value, ast.Call)
            and isinstance(statement.value.func, ast.Name)
            and statement.value.func.id in module.column_names
        ):
            yield statement, statement.value


def _get_bound_names(body: list[ast.stmt]) -> Iterator[str]:
    """Yields the names that are defined directly in a module or class body."""
    for node in body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            yield node.name
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for alias in node.names:
                yield alias.asname or alias.name.split(".")[0]
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                yield from (n.id for n in ast.walk(target) if isinstance(n, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            yield node.target.id


def _get_bool(
    args: dict[str, ast.expr], name: str, default: bool | None = None
) -> bool:
    node = args.get(name)
    if node is None and default is not None:
        return default
    if isinstance(node, ast.Constant) and isinstance(node.value, bool):
        return node.value
    raise CannotConvertError(f"its `{name}` is not written as `True` or `False`")


def _start(node: ast.expr | ast.stmt) -> tuple[int, int]:
    return node.lineno, node.col_offset


def _end(node: ast.expr | ast.stmt) -> tuple[int, int]:
    assert node.end_lineno is not None and node.end_col_offset is not None
    return node.end_lineno, node.end_col_offset


def _apply_edits(source: bytes, edits: list[_Edit]) -> bytes:
    line_offsets = [0]
    for line in source.splitlines(keepends=True):
        line_offsets.append(line_offsets[-1] + len(line))
    # Apply from the end of the file, so that earlier positions stay valid.
    for edit in sorted(edits, key=lambda e: e.start, reverse=True):
        start = line_offsets[edit.start[0] - 1] + edit.start[1]
        end = line_offsets[edit.end[0] - 1] + edit.end[1]
        source = source[:start] + edit.text.encode("utf-8") + source[end:]
    return source


def _remove_unused_column_imports(source: bytes, original_tree: ast.Module) -> bytes:
    """Removes sqlalchemy Column imports that were only used in the annotations that got replaced."""
    tree = ast.parse(source)
    used_before = {n.id for n in ast.walk(original_tree) if isinstance(n, ast.Name)}
    used_after = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    lines = source.splitlines(keepends=True)
    edits = []
    for node in tree.body:
        if not isinstance(node, ast.ImportFrom) or not (node.module or "").startswith(
            "sqlalchemy"
        ):
            continue
        unused = [
            alias
            for alias in node.names
            if alias.name == "Column"
            and (alias.asname or alias.name) in used_before - used_after
        ]
        assert node.end_lineno is not None and node.end_col_offset is not None
        statement = b"".join(lines[node.lineno - 1 : node.end_lineno])
        # Leave statements with comments or multiple statements on a line for the user to clean up.
        if not unused or b"#" in statement or b";" in statement:
            continue
        kept = [alias for alias in node.names if alias not in unused]
        if kept:
            text = ast.unparse(
                ast.ImportFrom(module=node.module, names=kept, level=node.level)
            )
            edits.append(_Edit(_start(node), _end(node), text))
        else:
            edits.append(_Edit(_start(node), (node.end_lineno + 1, 0), ""))
    return _apply_edits(source, edits)
