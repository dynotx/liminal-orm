from typing import TYPE_CHECKING, Any, Type  # noqa: UP035

from sqlalchemy.sql.schema import Column as SqlColumn
from sqlalchemy.sql.schema import ForeignKey
from sqlalchemy.types import JSON

from liminal.base.base_dropdown import BaseDropdown
from liminal.base.properties.base_field_properties import BaseFieldProperties
from liminal.enums import BenchlingFieldType
from liminal.mappers import map_benchling_type_to_sql_alchemy_type


class Column(SqlColumn):
    """A wrapper class around sqlalchemy.Column that includes benchling properties to be used in benchling schema generation.
    It converts the given benchling type to a sqlalchemy type and instantiates a sqlalchemy Column.

    Parameters
    ----------
    name : str
        The external facing name of the field.
    type : BenchlingFieldType
        The type of the field.
    required : bool
        Whether the field is required.
    is_multi : bool = False
        Whether the field is a multi-value field.
    parent_link : bool = False
        Whether the entity link field is a parent of the entity schema.
    tooltip : str | None = None
        The tooltip text for the field.
    dropdown : Type[BaseDropdown] | None = None
        The dropdown for the field.
    entity_link : str | None = None
        The warehouse name of the entity the field links to.
    unit : str | None = None
        The unit of the field. Searches for the unit warehouse name in the Unit Dictionary.
    decimal_places : int | None = None
        The number of decimal places for the field. Must be (0-15).
    _warehouse_name : str | None = None
        The warehouse name of the column. Necessary when the variable name is not the same as the warehouse name.
    _archived : bool = False
        Whether the field is archived.
    """

    inherit_cache = True

    if TYPE_CHECKING:

        def __get__(self, instance: Any, owner: Any) -> Any: ...

        def __set__(self, instance: object, value: Any) -> None: ...

    def __init__(
        self,
        name: str,
        type: BenchlingFieldType,
        required: bool,
        is_multi: bool = False,
        parent_link: bool = False,
        tooltip: str | None = None,
        dropdown: Type[BaseDropdown] | None = None,  # noqa: UP006
        entity_link: str | None = None,
        unit_name: str | None = None,
        decimal_places: int | None = None,
        _warehouse_name: str | None = None,
        _archived: bool = False,
        **kwargs: Any,
    ):
        """Initializes a Benchling Column object. Validates the type BenchlingFieldType maps to a valid sqlalchemy type.
        Raises an error if the type is a dropdown and a dropdown is not passed in."""
        field_props: dict[str, Any] = dict(
            name=name,
            type=type,
            required=required,
            is_multi=is_multi,
            parent_link=parent_link,
            dropdown_link=dropdown.__benchling_name__ if dropdown else None,
            entity_link=entity_link,
            tooltip=tooltip,
            _archived=_archived,
            unit_name=unit_name,
            decimal_places=decimal_places,
        )
        for f in BaseFieldProperties.unsupported_field_properties(
            type, entity_link is not None
        ):
            field_props.pop(f, None)
        properties = BaseFieldProperties(**field_props)
        self.properties = properties

        nested_sql_type = map_benchling_type_to_sql_alchemy_type(type)
        sqlalchemy_type = JSON if is_multi else nested_sql_type
        if dropdown and type != BenchlingFieldType.DROPDOWN:
            raise ValueError(
                f"Column {name}: Dropdown can only be set if the field type is DROPDOWN."
            )
        if dropdown is None and type == BenchlingFieldType.DROPDOWN:
            raise ValueError(
                f"Column {name}: Dropdown must be set if the field type is DROPDOWN."
            )
        if unit_name and type not in BenchlingFieldType.get_number_field_types():
            raise ValueError(
                f"Column {name}: Unit can only be set if the field type is one of {BenchlingFieldType.get_number_field_types()}."
            )
        if decimal_places and type not in BenchlingFieldType.DECIMAL:
            raise ValueError(
                f"Column {name}: Decimal places can only be set if the field type is DECIMAL."
            )
        if decimal_places and (decimal_places < 0 or decimal_places > 15):
            raise ValueError(f"Column {name}: Decimal places must be between 0 and 15.")
        if entity_link and type not in BenchlingFieldType.get_entity_link_types():
            raise ValueError(
                f"Column {name}: Entity link can only be set if the field type is one of {BenchlingFieldType.get_entity_link_types()}."
            )
        if parent_link and type != BenchlingFieldType.ENTITY_LINK:
            raise ValueError(
                f"Column {name}: Parent link can only be set if the field type is ENTITY_LINK."
            )
        if type in BenchlingFieldType.get_non_multi_select_types() and is_multi is True:
            raise ValueError(
                f"Column {name}: Field type {type} cannot have multi-value set as True."
            )
        self.sqlalchemy_type = sqlalchemy_type
        foreign_key = None
        if type in BenchlingFieldType.get_entity_link_types() and entity_link:
            foreign_key = ForeignKey(f"{entity_link}$raw.id")
        if _warehouse_name:
            kwargs["name"] = _warehouse_name
        args: list[Any] = [self.sqlalchemy_type]
        if foreign_key is not None:
            args.append(foreign_key)
        super().__init__(
            *args,
            nullable=not required,
            info={"benchling_properties": properties},
            **kwargs,
        )

    @classmethod
    def from_sql_alchemy_column(cls, column: SqlColumn) -> "Column":
        """Given a sqlalchemy Column generated from a Benchling Column, create a Benchling Column using the benchling_properties stored in the Column.info dictionary.

        Parameters
        ----------
        column : Column
            A sqlalchemy Column generated from a Benchling Column.

        Returns
        -------
        A Benchling Column
        """
        if (
            properties := column.info.get("benchling_properties", None)
        ) is None or not isinstance(properties, BaseFieldProperties):
            raise ValueError(
                f"Could not set benchling properties for column {column.name}. Please check that the column has a valid benchling properties set."
            )
        return Column(**properties.model_dump())

    def _constructor(self, *args: Any, **kwargs: Any) -> SqlColumn:
        """Returns a new instance of the SqlAlchemy Column class."""
        return SqlColumn(*args, **kwargs)
