import os
import subprocess
import sys
from pathlib import Path
from textwrap import dedent

import pytest

from liminal.cli.modernize_schemas import (
    ModernizeResult,
    find_python_files,
    modernize_source,
)

IMPORTS = """from liminal.enums import BenchlingFieldType
from liminal.orm.column import Column
"""


def _modernize(source: str) -> ModernizeResult:
    result = modernize_source(source.encode("utf-8"))
    # Running it again never changes anything else.
    assert not modernize_source(result.new_source).is_changed
    return result


def _modernize_column(column: str, imports: str = IMPORTS) -> str:
    result = _modernize(f"{imports}\nclass Pizza(BaseModel):\n    {column}\n")
    assert result.skipped == []
    return result.new_source.decode("utf-8")


def _get_skip_reason(body: str, imports: str = IMPORTS) -> str:
    result = _modernize(f"{imports}\nclass Pizza(BaseModel):\n    {body}\n")
    assert not result.is_changed
    assert len(result.skipped) == 1
    return result.skipped[0][1]


def test_entity_schema() -> None:
    source = dedent(
        '''\
        """Pizza schema — é."""
        from __future__ import annotations

        from sqlalchemy import Column as SqlColumn
        from liminal.enums import BenchlingFieldType
        from liminal.orm.base_model import BaseModel
        from liminal.orm.column import Column
        from liminal.orm.relationship import single_relationship


        class Pizza(BaseModel, CustomEntityMixin):
            __schema_properties__ = SchemaProperties(name="Pizza")

            # How long to cook it for
            cook_time: SqlColumn = Column(
                name="Cook Time – é",   # keep this comment
                type=BenchlingFieldType.INTEGER,
                required=False,
            )
            sauce: Column = Column(name="Sauce", type=BenchlingFieldType.TEXT, required=True)
            toppings = Column(name="Toppings", type=BenchlingFieldType.DROPDOWN, required=False, is_multi=True, dropdown=Toppings)
            é = Column(name="E", type=BenchlingFieldType.BLOB_LINK, required=True); other = 1
            baked_at: Mapped[datetime] = Column(name="Baked", type=BenchlingFieldType.DATE, required=True)

            oven = single_relationship("Oven", sauce)

            def __init__(self, sauce: str, cook_time: int | None = None):
                self.sauce = sauce
                self.cook_time = cook_time
        '''
    )
    expected = (
        source.replace(
            "from sqlalchemy import Column as SqlColumn\n",
            "from sqlalchemy.orm import Mapped\nfrom typing import Any\n",
        )
        .replace("cook_time: SqlColumn =", "cook_time: Mapped[int | None] =")
        .replace("sauce: Column =", "sauce: Mapped[str] =")
        .replace("toppings =", "toppings: Mapped[list[str] | None] =")
        .replace("é = Column", "é: Mapped[dict[str, Any]] = Column")
    )
    result = _modernize(source)
    assert result.new_source.decode("utf-8") == expected
    assert result.num_columns == 4
    assert result.skipped == []


def test_results_schema() -> None:
    source = dedent(
        """\
        from liminal.orm.base_results_model import BaseResultsModel
        from liminal.orm.column import Column
        from liminal.enums import BenchlingFieldType


        class PizzaResult(BaseResultsModel):
            __schema_properties__ = ResultsSchemaProperties(name="Pizza Result")

            pizza = Column(name="Pizza", type=BenchlingFieldType.ENTITY_LINK, required=True)
            score: Column = Column(name="Score", type=BenchlingFieldType.DECIMAL, required=False)
        """
    )
    new_source = _modernize(source).new_source.decode("utf-8")
    assert new_source.startswith("from sqlalchemy.orm import Mapped\n")
    assert "    pizza: Mapped[str] = Column(" in new_source
    assert "    score: Mapped[float | None] = Column(" in new_source


def test_reuses_existing_imports() -> None:
    column = 'baked_at = Column(name="B", type=Type.DATE, required=True)'
    imports = """import datetime
from sqlalchemy.orm import Mapped as M
from liminal.enums import BenchlingFieldType as Type
from liminal.orm.column import Column
"""
    assert "baked_at: M[datetime.datetime] = Column(" in _modernize_column(
        column, imports
    )
    assert "baked_at: M[dt] = Column(" in _modernize_column(
        column,
        imports.replace("import datetime", "from datetime import datetime as dt"),
    )


def test_positional_arguments() -> None:
    assert "x: Mapped[list[str]] = Column(" in _modernize_column(
        'x = Column("X", BenchlingFieldType.ENTITY_LINK, True, True)'
    )


def test_keeps_other_names_when_removing_column_import() -> None:
    column = (
        'x: SqlColumn = Column(name="X", type=BenchlingFieldType.TEXT, required=True)'
    )
    source = _modernize_column(
        column, "from sqlalchemy import Column as SqlColumn, String\n" + IMPORTS
    )
    assert "from sqlalchemy import String\n" in source
    assert "SqlColumn" not in source

    # Still used somewhere else in the file
    source = _modernize_column(
        column,
        "from sqlalchemy import Column as SqlColumn\n" + IMPORTS + "y = SqlColumn()\n",
    )
    assert "from sqlalchemy import Column as SqlColumn\n" in source


def test_preserves_windows_newlines() -> None:
    source = (
        IMPORTS
        + "class Pizza:\n    x = Column(name='X', type=BenchlingFieldType.TEXT, required=True)\n"
    ).replace("\n", "\r\n")
    new_source = _modernize(source).new_source
    assert b"x: Mapped[str] = Column(" in new_source
    assert new_source.count(b"\n") == new_source.count(b"\r\n")


@pytest.mark.parametrize(
    "body, reason",
    [
        ("x = Column(name='X', type=TYPE, required=True)", "`type`"),
        (
            "x = Column(name='X', type=BenchlingFieldType.TEXT, required=REQUIRED)",
            "`required`",
        ),
        ("x = Column(name='X', type=BenchlingFieldType.TEXT)", "`required`"),
        ("x = Column(**props)", "unpacked"),
        (
            "x = y = Column(name='X', type=BenchlingFieldType.TEXT, required=True)",
            "more than one name",
        ),
        (
            "x: Any = Column(name='X', type=BenchlingFieldType.TEXT, required=True)",
            "custom annotation `Any`",
        ),
        (
            "datetime = 1\n    x = Column(name='X', type=BenchlingFieldType.DATE, required=True)",
            "also an attribute of the class",
        ),
    ],
)
def test_reports_columns_it_cannot_convert(body: str, reason: str) -> None:
    assert reason in _get_skip_reason(body)


def test_reports_names_that_are_redefined_in_the_file() -> None:
    column = "x = Column(name='X', type=BenchlingFieldType.DATE, required=True)"
    assert "`datetime` is redefined" in _get_skip_reason(
        column, IMPORTS + "from pendulum import datetime\n"
    )


def test_ignores_files_without_liminal_columns() -> None:
    source = b"from sqlalchemy import Column\nclass A:\n    x = Column(String)\n"
    result = modernize_source(source)
    assert not result.is_changed
    assert result.skipped == []


def test_reports_syntax_errors() -> None:
    result = modernize_source(b"class A(:\n")
    assert not result.is_changed
    assert "can't parse" in result.skipped[0][1]


def test_find_python_files_skips_environments(tmp_path: Path) -> None:
    for name in ("a.py", "nested/b.py", ".venv/c.py", "venv/d.py", "nested/e.txt"):
        file = tmp_path / name
        file.parent.mkdir(exist_ok=True)
        file.touch()
    assert find_python_files(tmp_path) == [tmp_path / "a.py", tmp_path / "nested/b.py"]
    assert find_python_files(tmp_path / "a.py") == [tmp_path / "a.py"]


def test_command(tmp_path: Path) -> None:
    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-m", "liminal.cli.cli", "modernize-schemas", *args],
            capture_output=True,
            text=True,
            cwd=tmp_path,
            env={**os.environ, "PYTHONPATH": str(Path(__file__).parents[2])},
        )

    column = "Column(name='X', type=BenchlingFieldType.TEXT, required=True)"
    files = [tmp_path / "entity_schemas/a.py", tmp_path / "results_schemas/b.py"]
    source = f"{IMPORTS}\nclass Pizza:\n    x = {column}\n"
    for file in files:
        file.parent.mkdir()
        file.write_text(source)

    # Prints the changes without writing them
    result = run(str(tmp_path))
    assert result.returncode == 0, result.stderr
    assert result.stdout.count(f"+    x: Mapped[str] = {column}") == 2
    assert "2 column(s) in 2 file(s)" in result.stdout
    assert all(file.read_text() == source for file in files)

    # Searches the current directory by default
    assert "2 column(s) in 2 file(s)" in run().stdout

    assert run(str(tmp_path), "--check").returncode == 1
    assert run(str(tmp_path), "--check", "--write").returncode == 2
    assert all(file.read_text() == source for file in files)

    assert run(str(tmp_path), "--write").returncode == 0
    assert all(f"x: Mapped[str] = {column}" in file.read_text() for file in files)
    assert run(str(tmp_path), "--check").returncode == 0

    assert run(str(tmp_path / "missing")).returncode == 2
