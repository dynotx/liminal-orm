import re
from collections.abc import Iterable

from liminal.enums import BenchlingFieldType
from liminal.mappers import map_benchling_type_to_python_type


def get_python_type_string(type: BenchlingFieldType, is_multi: bool | None) -> str:
    """Returns the source code of the python type for a field, not including whether it is optional. Ex: `list[str]`."""
    python_type = map_benchling_type_to_python_type(type)
    type_string = (
        "dict[str, Any]" if python_type.__name__ == "dict" else python_type.__name__
    )
    return f"list[{type_string}]" if is_multi else type_string


def get_mapped_annotation_string(
    type: BenchlingFieldType, required: bool | None, is_multi: bool | None
) -> str:
    """Returns the source code of the annotation for a column. Ex: `Mapped[int | None]`."""
    type_string = get_python_type_string(type, is_multi)
    return f"Mapped[{type_string}]" if required else f"Mapped[{type_string} | None]"


def is_annotation_shadowed(annotation: str, class_names: Iterable[str]) -> bool:
    """Whether a name in the annotation is also an attribute of the class, which would make the annotation
    resolve to that attribute. Ex: `Mapped[datetime]` on a class that has a `datetime` column."""
    return not set(re.findall(r"\w+", annotation)).isdisjoint(class_names)
