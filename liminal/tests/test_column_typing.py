from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any, get_args

from sqlalchemy import Column as SqlColumn
from sqlalchemy import select
from sqlalchemy.orm import Mapped, Session

from liminal.base.base_dropdown import BaseDropdown
from liminal.enums import BenchlingEntityType, BenchlingFieldType
from liminal.mappers import (
    BoolFieldType,
    DatetimeFieldType,
    DictFieldType,
    FloatFieldType,
    IntFieldType,
    StrFieldType,
    map_benchling_type_to_python_type,
)
from liminal.orm.base_model import BaseModel
from liminal.orm.column import Column
from liminal.orm.mixins import CustomEntityMixin
from liminal.orm.schema_properties import SchemaProperties

if TYPE_CHECKING:
    from sqlalchemy.orm.attributes import InstrumentedAttribute


class _TypingTestDropdown(BaseDropdown):
    __benchling_name__ = "Typing Test Dropdown"
    __allowed_values__ = ["a", "b"]


class _TypingTestModel(BaseModel, CustomEntityMixin):
    __schema_properties__ = SchemaProperties(
        name="Typing Test Model",
        warehouse_name="typing_test_model",
        prefix="TTM",
        entity_type=BenchlingEntityType.CUSTOM_ENTITY,
    )

    req_int = Column(name="Req Int", type=BenchlingFieldType.INTEGER, required=True)
    opt_int = Column(name="Opt Int", type=BenchlingFieldType.INTEGER, required=False)
    req_float = Column(name="Req Float", type=BenchlingFieldType.DECIMAL, required=True)
    opt_float = Column(
        name="Opt Float", type=BenchlingFieldType.DECIMAL, required=False
    )
    req_bool = Column(name="Req Bool", type=BenchlingFieldType.BOOLEAN, required=True)
    opt_bool = Column(name="Opt Bool", type=BenchlingFieldType.BOOLEAN, required=False)
    req_date = Column(name="Req Date", type=BenchlingFieldType.DATE, required=True)
    opt_dt = Column(name="Opt Dt", type=BenchlingFieldType.DATETIME, required=False)
    req_blob = Column(name="Req Blob", type=BenchlingFieldType.BLOB_LINK, required=True)
    opt_blob = Column(
        name="Opt Blob", type=BenchlingFieldType.BLOB_LINK, required=False
    )
    req_multi_blob = Column(
        name="Req Multi Blob",
        type=BenchlingFieldType.BLOB_LINK,
        required=True,
        is_multi=True,
    )
    opt_multi_blob = Column(
        name="Opt Multi Blob",
        type=BenchlingFieldType.BLOB_LINK,
        required=False,
        is_multi=True,
    )
    req_str = Column(name="Req Str", type=BenchlingFieldType.TEXT, required=True)
    opt_str = Column(name="Opt Str", type=BenchlingFieldType.TEXT, required=False)
    req_multi_dropdown = Column(
        name="Req Multi Dropdown",
        type=BenchlingFieldType.DROPDOWN,
        required=True,
        is_multi=True,
        dropdown=_TypingTestDropdown,
    )
    opt_multi_dropdown = Column(
        name="Opt Multi Dropdown",
        type=BenchlingFieldType.DROPDOWN,
        required=False,
        is_multi=True,
        dropdown=_TypingTestDropdown,
    )
    legacy_annotated: SqlColumn = Column(
        name="Legacy Annotated", type=BenchlingFieldType.TEXT, required=True
    )


class _MappedTypingTestModel(BaseModel, CustomEntityMixin):
    __schema_properties__ = SchemaProperties(
        name="Mapped Typing Test Model",
        warehouse_name="mapped_typing_test_model",
        prefix="MTTM",
        entity_type=BenchlingEntityType.CUSTOM_ENTITY,
    )

    req_int: Mapped[int] = Column(
        name="Req Int", type=BenchlingFieldType.INTEGER, required=True
    )
    opt_int: Mapped[int | None] = Column(
        name="Opt Int", type=BenchlingFieldType.INTEGER, required=False
    )
    req_blob: Mapped[dict[str, Any]] = Column(
        name="Req Blob", type=BenchlingFieldType.BLOB_LINK, required=True
    )
    opt_multi_dropdown: Mapped[list[str] | None] = Column(
        name="Opt Multi Dropdown",
        type=BenchlingFieldType.DROPDOWN,
        required=False,
        is_multi=True,
        dropdown=_TypingTestDropdown,
    )

    def __init__(
        self,
        req_int: int,
        req_blob: dict[str, Any],
        opt_int: int | None = None,
        opt_multi_dropdown: list[str] | None = None,
    ) -> None:
        self.req_int = req_int
        self.req_blob = req_blob
        self.opt_int = opt_int
        self.opt_multi_dropdown = opt_multi_dropdown


def _check_mapped_static_types(model: _MappedTypingTestModel) -> None:
    """Verifies `Mapped[T] = Column(...)` types in mypy and Pyright. Mismatches are only reported by Pyright."""
    v_req_int: int = model.req_int
    v_opt_int: int | None = model.opt_int
    v_opt_multi_dd: list[str] | None = model.opt_multi_dropdown
    cls_int: InstrumentedAttribute[int] = _MappedTypingTestModel.req_int
    _ = (v_req_int, v_opt_int, v_opt_multi_dd, cls_int)

    wrong_type: Mapped[str] = Column(  # pyright: ignore[reportAssignmentType]
        name="Wrong Type", type=BenchlingFieldType.INTEGER, required=True
    )
    missing_none: Mapped[int] = Column(  # pyright: ignore[reportAssignmentType]
        name="Missing None", type=BenchlingFieldType.INTEGER, required=False
    )
    missing_list: Mapped[str] = Column(  # pyright: ignore[reportAssignmentType]
        name="Missing List",
        type=BenchlingFieldType.ENTITY_LINK,
        required=True,
        is_multi=True,
    )
    extra_list: Mapped[list[str]] = Column(  # pyright: ignore[reportAssignmentType]
        name="Extra List", type=BenchlingFieldType.ENTITY_LINK, required=True
    )
    _ = (wrong_type, missing_none, missing_list, extra_list)


def _check_static_types(model: _TypingTestModel, session: Session) -> None:
    """Checked by mypy: verifies instance, assignment, and query expression types."""
    # Instance attribute reads
    v_req_int: int = model.req_int
    v_opt_int: int | None = model.opt_int
    v_req_float: float = model.req_float
    v_opt_float: float | None = model.opt_float
    v_req_bool: bool = model.req_bool
    v_opt_bool: bool | None = model.opt_bool
    v_req_date: datetime = model.req_date
    v_opt_dt: datetime | None = model.opt_dt
    v_req_blob: dict[str, Any] = model.req_blob
    v_opt_blob: dict[str, Any] | None = model.opt_blob
    v_req_multi_blob: list[dict[str, Any]] = model.req_multi_blob
    v_opt_multi_blob: list[dict[str, Any]] | None = model.opt_multi_blob
    v_req_str: str = model.req_str
    v_opt_str: str | None = model.opt_str
    v_req_multi_dd: list[str] = model.req_multi_dropdown
    v_opt_multi_dd: list[str] | None = model.opt_multi_dropdown

    # Instance attribute writes
    model.req_int = v_req_int
    model.opt_int = v_opt_int
    model.req_float = v_req_float
    model.opt_float = v_opt_float
    model.req_bool = v_req_bool
    model.opt_bool = v_opt_bool
    model.req_date = v_req_date
    model.opt_dt = v_opt_dt
    model.req_blob = v_req_blob
    model.opt_blob = v_opt_blob
    model.req_multi_blob = v_req_multi_blob
    model.opt_multi_blob = v_opt_multi_blob
    model.req_str = v_req_str
    model.opt_str = v_opt_str
    model.req_multi_dropdown = v_req_multi_dd
    model.opt_multi_dropdown = v_opt_multi_dd

    # Class-level descriptor types and SQLAlchemy 2.0 query expressions
    cls_int: InstrumentedAttribute[int] = _TypingTestModel.req_int
    cls_opt_int: InstrumentedAttribute[int | None] = _TypingTestModel.opt_int
    cls_multi_dd: InstrumentedAttribute[list[str] | None] = (
        _TypingTestModel.opt_multi_dropdown
    )
    _ = (cls_int, cls_opt_int, cls_multi_dd)

    stmt = (
        select(_TypingTestModel.req_int)
        .where(_TypingTestModel.req_int > 0)
        .where(_TypingTestModel.opt_int.is_(None))
        .where(_TypingTestModel.req_str == "ok")
    )
    results: list[int] = list(session.scalars(stmt).all())
    _ = results

    # Negative cases: each line must be rejected by mypy (verified via warn_unused_ignores = true).
    # If any Column ever regresses to Any, mypy will fail with [unused-ignore].
    _bad_read_int: str = model.opt_int  # type: ignore[assignment]
    _bad_read_non_null: int = model.opt_int  # type: ignore[assignment]
    _bad_read_str: int = model.req_str  # type: ignore[assignment]
    _bad_read_multi: str | None = model.opt_multi_dropdown  # type: ignore[assignment]
    _bad_math = model.opt_int + 1  # type: ignore[operator]

    model.req_int = "not an int"  # type: ignore[assignment]
    model.req_int = None  # type: ignore[assignment]
    model.req_float = "1.5"  # type: ignore[assignment]
    model.req_bool = "true"  # type: ignore[assignment]
    model.req_date = "2026-01-01"  # type: ignore[assignment]
    model.req_blob = "not a dict"  # type: ignore[assignment]
    model.req_str = None  # type: ignore[assignment]
    model.opt_multi_dropdown = "not a list"  # type: ignore[assignment]
    model.req_multi_blob = {"k": "v"}  # type: ignore[assignment]

    _bad_cls_attr: InstrumentedAttribute[str] = _TypingTestModel.req_int  # type: ignore[assignment]
    _bad_select: list[str] = list(
        session.scalars(select(_TypingTestModel.opt_int)).all()  # type: ignore[arg-type]
    )
    _ = (
        _bad_read_int,
        _bad_read_non_null,
        _bad_read_str,
        _bad_read_multi,
        _bad_math,
        _bad_cls_attr,
        _bad_select,
    )


def test_field_type_aliases_match_python_type_mapper() -> None:
    """Ensure every BenchlingFieldType is covered by exactly one Literal alias and matches map_benchling_type_to_python_type."""
    alias_to_python_type: list[tuple[Any, Any]] = [
        (IntFieldType, int),
        (FloatFieldType, float),
        (BoolFieldType, bool),
        (DatetimeFieldType, datetime),
        (DictFieldType, dict[str, Any]),
        (StrFieldType, str),
    ]

    seen: set[BenchlingFieldType] = set()
    for alias, expected_py_type in alias_to_python_type:
        members = get_args(alias)
        assert len(members) > 0
        for member in members:
            assert (
                member not in seen
            ), f"{member} appears in multiple field type aliases"
            seen.add(member)
            assert map_benchling_type_to_python_type(member) == expected_py_type

    assert seen == set(BenchlingFieldType)


def test_mapped_columns_match_unannotated_columns_at_runtime() -> None:
    for name in ("req_int", "opt_int", "req_blob", "opt_multi_dropdown"):
        mapped = _MappedTypingTestModel.__table__.c[name]
        unannotated = _TypingTestModel.__table__.c[name]
        assert mapped.nullable == unannotated.nullable
        assert type(mapped.type) is type(unannotated.type)
        assert mapped.info == unannotated.info

    model = _MappedTypingTestModel(req_int=1, req_blob={"a": 1})
    assert model.req_int == 1
    assert model.opt_int is None


def test_column_runtime_construction() -> None:
    col = Column(name="Cook Time", type=BenchlingFieldType.INTEGER, required=False)
    assert isinstance(col, SqlColumn)
    assert isinstance(col, Column)
    assert col.properties.name == "Cook Time"
    assert col.properties.type == BenchlingFieldType.INTEGER
    assert col.properties.required is False

    reconstructed = Column.from_sql_alchemy_column(col)
    assert isinstance(reconstructed, Column)
    assert reconstructed.properties == col.properties
