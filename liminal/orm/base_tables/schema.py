from __future__ import annotations

from sqlalchemy.orm import Mapped
from sqlalchemy.types import Boolean, String

from liminal.orm.base import Base, mapped_column


class Schema(Base):
    __tablename__ = "schema$raw"

    id: Mapped[str | None] = mapped_column(
        "id", String, nullable=True, primary_key=True
    )
    schema_type: Mapped[str | None] = mapped_column(
        "schema_type", String, nullable=True
    )
    name: Mapped[str | None] = mapped_column("name", String, nullable=True)
    system_name: Mapped[str | None] = mapped_column(
        "system_name", String, nullable=True
    )
    archived: Mapped[bool | None] = mapped_column("archived$", Boolean, nullable=True)
    archive_purpose: Mapped[str | None] = mapped_column(
        "archive_purpose$", String, nullable=True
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
