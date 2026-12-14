from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import Column, ForeignKey
from sqlalchemy.types import DATETIME, Boolean, String

from liminal.orm.base import Base
from liminal.orm.relationship import single_relationship


class RegistryEntity(Base):
    __tablename__ = "registry_entity$raw"

    id: Any = Column("id", String, nullable=True, primary_key=True)
    archived: Any = Column("archived$", Boolean, nullable=True)
    archive_purpose: Any = Column("archive_purpose$", String, nullable=True)
    created_at: Any = Column("created_at", DATETIME, nullable=True)
    creator_id: Any = Column(
        "creator_id", String, ForeignKey("user$raw.id"), nullable=True
    )
    file_registry_id: Any = Column("file_registry_id", String, nullable=True)
    folder_id: Any = Column("folder_id", String, nullable=True)
    modified_at: Any = Column("modified_at", DATETIME, nullable=True)
    name: Any = Column("name", String, nullable=True)
    project_id: Any = Column("project_id", String, nullable=True)
    schema_id: Any = Column("schema_id", String, nullable=True)
    source_id: Any = Column("source_id", String, nullable=True)
    url: Any = Column("url", String, nullable=True)
    validation_status: Any = Column("validation_status", String, nullable=True)

    creator = single_relationship("User", creator_id)

    def __init__(
        self,
        id: str,
        archived: bool,
        archive_purpose: str,
        created_at: datetime,
        file_registry_id: str,
        folder_id: str,
        modified_at: datetime,
        name: str,
        project_id: str,
        schema: str,
        schema_id: str,
        source_id: str,
        url: str,
        validation_status: str,
    ):
        self.id = id
        self.archived = archived
        self.archive_purpose = archive_purpose
        self.created_at = created_at
        self.file_registry_id = file_registry_id
        self.folder_id = folder_id
        self.modified_at = modified_at
        self.name = name
        self.project_id = project_id
        self.schema = schema
        self.schema_id = schema_id
        self.source_id = source_id
        self.url = url
        self.validation_status = validation_status
