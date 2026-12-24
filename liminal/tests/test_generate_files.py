import importlib
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from unittest.mock import Mock, patch

import pytest

from liminal.base.properties.base_field_properties import BaseFieldProperties as Props
from liminal.entity_schemas.generate_files import generate_all_entity_schema_files
from liminal.enums import BenchlingEntityType
from liminal.enums import BenchlingFieldType as Type
from liminal.orm.name_template import NameTemplate
from liminal.orm.results_schema_properties import ResultsSchemaProperties
from liminal.orm.schema_properties import SchemaProperties
from liminal.results_schemas.generate_files import generate_all_results_schema_files

DROPDOWN_MAP = {"Generated Toppings": "GeneratedToppings"}
DROPDOWN_FILE = """from liminal.base.base_dropdown import BaseDropdown


class GeneratedToppings(BaseDropdown):
    __benchling_name__ = "Generated Toppings"
    __allowed_values__ = ["cheese", "basil"]
"""


def _fields() -> dict[str, Props]:
    return {
        "cook_time": Props(name="Cook Time", type=Type.INTEGER, required=False),
        "sauce": Props(name="Sauce", type=Type.TEXT, required=True),
        "baked_at": Props(name="Baked At", type=Type.DATETIME, required=True),
        "photo": Props(name="Photo", type=Type.BLOB_LINK, required=True),
        "photos": Props(
            name="Photos", type=Type.BLOB_LINK, required=False, is_multi=True
        ),
        "toppings": Props(
            name="Toppings",
            type=Type.DROPDOWN,
            required=False,
            is_multi=True,
            dropdown_link="Generated Toppings",
        ),
        "yield": Props(name="Yield", type=Type.DECIMAL, required=False),
    }


EXPECTED_COLUMNS = [
    "cook_time: Mapped[int | None] = Column(",
    "sauce: Mapped[str] = Column(",
    "baked_at: Mapped[datetime] = Column(",
    "photo: Mapped[dict[str, Any]] = Column(",
    "photos: Mapped[list[dict[str, Any]] | None] = Column(",
    "toppings: Mapped[list[str] | None] = Column(",
    "yield_: Mapped[float | None] = Column(",
]


@pytest.fixture
def package(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    path = tmp_path / "generated_models"
    path.mkdir()
    (path / "__init__.py").write_text("")
    (path / "dropdowns.py").write_text(DROPDOWN_FILE)
    monkeypatch.syspath_prepend(str(tmp_path))
    yield path
    for name in [n for n in sys.modules if n.startswith("generated_models")]:
        del sys.modules[name]


def _generate_entity_schema(package: Path, name: str, fields: dict[str, Props]) -> None:
    schema_properties = SchemaProperties(
        name=name,
        warehouse_name=name.lower().replace(" ", "_"),
        prefix=name.replace(" ", ""),
        entity_type=BenchlingEntityType.CUSTOM_ENTITY,
    )
    module = "liminal.entity_schemas.generate_files"
    with (
        patch(
            f"{module}.get_converted_entity_schemas",
            return_value=[(schema_properties, NameTemplate(), fields)],
        ),
        patch(
            f"{module}.get_benchling_dropdown_name_to_classname_map",
            return_value=DROPDOWN_MAP,
        ),
    ):
        generate_all_entity_schema_files(Mock(), package)


def _check_model(model: Any) -> None:
    now = Mock()
    row = model(sauce="tomato", baked_at=now, photo={"id": "1"}, toppings=["basil"])
    assert row.sauce == "tomato"
    assert row.baked_at is now
    assert row.toppings == ["basil"]
    assert row.cook_time is None
    with pytest.raises(ValueError):
        model(sauce="tomato", baked_at=now, photo={}, toppings=["not a topping"])


def test_generated_entity_schema_has_mapped_annotations(package: Path) -> None:
    _generate_entity_schema(package, "Generated Pizza", _fields())
    content = (
        package / "entity_schemas" / "custom_entities" / "generated_pizza.py"
    ).read_text()
    for column in EXPECTED_COLUMNS:
        assert column in content
    assert "photo: dict[str, Any]," in content
    assert "photos: list[dict[str, Any]] | None = None," in content

    _check_model(
        importlib.import_module("generated_models.entity_schemas").GeneratedPizza
    )


def test_generated_results_schema_has_mapped_annotations(package: Path) -> None:
    schema_properties = ResultsSchemaProperties(
        name="Generated Result", warehouse_name="generated_result"
    )
    module = "liminal.results_schemas.generate_files"
    with (
        patch(
            f"{module}.get_converted_results_schemas",
            return_value=[(schema_properties, _fields())],
        ),
        patch(
            f"{module}._get_entity_schemas_wh_name_to_classname",
            return_value={},
        ),
        patch(
            f"{module}._get_dropdown_name_to_classname_map", return_value=DROPDOWN_MAP
        ),
    ):
        generate_all_results_schema_files(Mock(), package)
    content = (package / "results_schemas" / "generated_result.py").read_text()
    for column in EXPECTED_COLUMNS:
        assert column in content

    _check_model(
        importlib.import_module("generated_models.results_schemas").GeneratedResult
    )


def test_column_is_not_annotated_when_its_type_is_shadowed(package: Path) -> None:
    fields = {
        "datetime": Props(name="Datetime", type=Type.TEXT, required=True),
        "baked_at": Props(name="Baked At", type=Type.DATETIME, required=True),
    }
    _generate_entity_schema(package, "Generated Shadowed Pizza", fields)
    content = (
        package / "entity_schemas" / "custom_entities" / "generated_shadowed_pizza.py"
    ).read_text()
    assert "datetime: Mapped[str] = Column(" in content
    assert "baked_at = Column(" in content
    importlib.import_module("generated_models.entity_schemas")
