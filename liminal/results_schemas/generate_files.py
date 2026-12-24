import shutil
from pathlib import Path

from rich import print

from liminal.base.base_dropdown import BaseDropdown
from liminal.connection import BenchlingService
from liminal.dropdowns.utils import get_benchling_dropdown_name_to_classname_map
from liminal.entity_schemas.api import list_entity_schemas
from liminal.enums import BenchlingFieldType
from liminal.orm.annotations import (
    get_mapped_annotation_string,
    get_python_type_string,
    is_annotation_shadowed,
)
from liminal.orm.base_model import BaseModel
from liminal.results_schemas.utils import get_converted_results_schemas
from liminal.utils import to_python_identifier, to_pascal_case, to_module_name

TAB = "    "


def generate_all_results_schema_files(
    benchling_service: BenchlingService, write_path: Path, overwrite: bool = False
) -> None:
    """Generate all results schema files from your Benchling tenant and writes to the given results_schemas/ path.
    This is used to initialize your code for Liminal and transfer the information from your Benchling tenant to your local codebase.

    Parameters
    ----------
    benchling_service : BenchlingService
        The Benchling service object that is connected to a specified Benchling tenant.
    write_path : Path
        The path to write the generated files to. results_schemas/ directory will be created within this path.
    overwrite : bool
        Whether to overwrite existing files in the results_schemas/ directory.
    """
    write_path = write_path / "results_schemas"
    if write_path.exists() and overwrite:
        shutil.rmtree(write_path)
        print(f"[dim]Removed directory: {write_path}")
    if not write_path.exists():
        write_path.mkdir(parents=True, exist_ok=True)
        print(f"[green]Created directory: {write_path}")

    results_schemas = get_converted_results_schemas(benchling_service)
    entity_schemas_wh_name_to_classname = _get_entity_schemas_wh_name_to_classname(
        benchling_service
    )
    dropdown_name_to_classname_map = _get_dropdown_name_to_classname_map(
        benchling_service
    )
    init_file_imports = []
    num_files_written = 0

    for schema_properties, field_properties_dict in results_schemas:
        has_date = False
        warehouse_name = schema_properties.warehouse_name
        file_name = to_module_name(warehouse_name) + ".py"
        schema_name = to_pascal_case(warehouse_name)
        init_file_imports.append(
            f"from .{to_module_name(warehouse_name)} import {schema_name}"
        )
        import_strings = [
            "from liminal.orm.base_results_model import BaseResultsModel",
            "from liminal.orm.results_schema_properties import ResultsSchemaProperties",
            "from liminal.orm.column import Column",
            "from liminal.enums import BenchlingFieldType",
        ]
        init_strings = [f"{TAB}def __init__(", f"{TAB}self,"]
        column_strings = []
        dropdowns = []
        relationship_strings = []
        col_names = {to_python_identifier(n) for n in field_properties_dict}
        for wh_col_name, col in field_properties_dict.items():
            col_name = to_python_identifier(wh_col_name)
            column_props = col.column_dump()
            if col_name != wh_col_name:
                column_props["_warehouse_name"] = wh_col_name
            dropdown_classname = None
            if col.dropdown_link:
                dropdown_classname = dropdown_name_to_classname_map[col.dropdown_link]
                dropdowns.append(dropdown_classname)
                column_props["dropdown_link"] = dropdown_classname
            column_props_string = ""
            for k, v in column_props.items():
                if k == "dropdown_link":
                    column_props_string += f"""dropdown={v},"""
                else:
                    column_props_string += f"""{k}={v.__repr__()},"""
            annotation_string = ""
            if col.type:
                annotation = get_mapped_annotation_string(
                    col.type, col.required, col.is_multi
                )
                if not is_annotation_shadowed(annotation, col_names):
                    annotation_string = f": {annotation}"
                    import_strings.append("from sqlalchemy.orm import Mapped")
                if "Any" in annotation:
                    import_strings.append("from typing import Any")
            column_string = f"""{TAB}{col_name}{annotation_string} = Column({column_props_string.rstrip(',')})"""
            column_strings.append(column_string)
            if col.required and col.type:
                py_type = get_python_type_string(col.type, col.is_multi)
                init_strings.append(f"""{TAB}{col_name}: {py_type},""")

            if (
                col.type == BenchlingFieldType.DATE
                or col.type == BenchlingFieldType.DATETIME
            ):
                if not has_date:
                    import_strings.append("from datetime import datetime")
            if (
                col.type in BenchlingFieldType.get_entity_link_types()
                and col.entity_link is not None
            ):
                entity_classname = entity_schemas_wh_name_to_classname.get(
                    col.entity_link
                )
                if entity_classname is not None:
                    if not col.is_multi:
                        relationship_strings.append(
                            f"""{TAB}{col_name}_entity = single_relationship("{entity_classname}", {col_name})"""
                        )
                        import_strings.append(
                            "from liminal.orm.relationship import single_relationship"
                        )
                    else:
                        relationship_strings.append(
                            f"""{TAB}{col_name}_entities = multi_relationship("{entity_classname}", {col_name})"""
                        )
                        import_strings.append(
                            "from liminal.orm.relationship import multi_relationship"
                        )
        for wh_col_name, col in field_properties_dict.items():
            col_name = to_python_identifier(wh_col_name)
            if not col.required and col.type:
                py_type = get_python_type_string(col.type, col.is_multi)
                init_strings.append(f"""{TAB}{col_name}: {py_type} | None = None,""")
        init_strings.append("):")
        for col_name in [to_python_identifier(n) for n in field_properties_dict.keys()]:
            init_strings.append(f"{TAB}self.{col_name} = {col_name}")
        if len(dropdowns) > 0:
            import_strings.append(f"from ..dropdowns import {', '.join(dropdowns)}")
        for wh_col_name, col in field_properties_dict.items():
            col_name = to_python_identifier(wh_col_name)
            if col.dropdown_link:
                init_strings.append(
                    TAB
                    + dropdown_name_to_classname_map[col.dropdown_link]
                    + f".validate({col_name})"
                )

        import_string = "\n".join(list(set(import_strings)))
        columns_string = "\n".join(column_strings)
        relationship_string = "\n".join(relationship_strings)
        init_string = (
            f"\n{TAB}".join(init_strings) if len(field_properties_dict) > 0 else ""
        )
        schema_content = f"""{import_string}


class {schema_name}(BaseResultsModel):
    __schema_properties__ = {schema_properties.__repr__()}

{columns_string}

{relationship_string}

{init_string}
"""

        if overwrite or not (write_path / file_name).exists():
            with open(write_path / file_name, "w") as file:
                file.write(schema_content)
            num_files_written += 1

    if num_files_written > 0:
        with open(write_path / "__init__.py", "w") as file:
            file.write("\n".join(init_file_imports))
        print(
            f"[green]Generated {write_path / '__init__.py'} with {len(results_schemas)} entity schema imports. {num_files_written} results schema files written."
        )
    else:
        print(
            "[green dim]No new results schema files to be written. If you want to overwrite existing files, run with -o flag."
        )


def _get_dropdown_name_to_classname_map(
    benchling_service: BenchlingService,
) -> dict[str, str]:
    """Gets the dropdown name to classname map.
    If there are dropdowns imported, use BenchlingDropdown.get_all_subclasses()
    Otherwise, it will query for Benchling dropdowns and use those.
    """
    if len(BaseDropdown.get_all_subclasses()) > 0:
        return {
            dropdown.__benchling_name__: dropdown.__name__
            for dropdown in BaseDropdown.get_all_subclasses()
        }
    return get_benchling_dropdown_name_to_classname_map(benchling_service)


def _get_entity_schemas_wh_name_to_classname(
    benchling_service: BenchlingService,
) -> dict[str, str]:
    """Gets the entity schema warehouse name to classname map.
    If there are entity schemas imported, use BenchlingEntitySchema.get_all_subclasses()
    Otherwise, it will query for Benchling entity schemas and use those.
    """
    if len(BaseModel.get_all_subclasses()) > 0:
        return {
            s.__schema_properties__.warehouse_name: s.__name__
            for s in BaseModel.get_all_subclasses()
        }
    return {
        schema["systemName"]: to_pascal_case(schema["systemName"])
        for schema in list_entity_schemas(benchling_service)
        if schema["systemName"] != "liminal_remote"
    }
