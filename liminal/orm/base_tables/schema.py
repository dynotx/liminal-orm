from __future__ import annotations

from typing import Any, cast

from sqlalchemy import Column
from sqlalchemy.orm import Mapped
from sqlalchemy.types import Boolean, String

from liminal.orm.base import Base


class Schema(Base):
    __tablename__ = "schema$raw"

    id: Mapped[str | None] = cast(
        Any, Column("id", String, nullable=True, primary_key=True)
    )
    schema_type: Mapped[str | None] = cast(
        Any, Column("schema_type", String, nullable=True)
    )
    name: Mapped[str | None] = cast(Any, Column("name", String, nullable=True))
    system_name: Mapped[str | None] = cast(
        Any, Column("system_name", String, nullable=True)
    )
    archived: Mapped[bool | None] = cast(
        Any, Column("archived$", Boolean, nullable=True)
    )
    archive_purpose: Mapped[str | None] = cast(
        Any, Column("archive_purpose$", String, nullable=True)
    )

    def __init__(
        self,
        id: str,
        schema_type: str,
        name: str,
        system_name: str,
        archived: bool,
        archive_purpose: str,
    ):
        self.id = id
        self.schema_type = schema_type
        self.name = name
        self.system_name = system_name
        self.archived = archived
        self.archive_purpose = archive_purpose
