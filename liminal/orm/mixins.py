from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, cast

from sqlalchemy import DATETIME, Boolean, Numeric, String
from sqlalchemy import Column as SqlColumn
from sqlalchemy.orm import Mapped


class EntryMixin:
    display_id: Mapped[str | None] = cast(
        Any, SqlColumn("display_id$", String, nullable=True)
    )
    review_completed_at: Mapped[datetime | None] = cast(
        Any, SqlColumn("review_completed_at$", DATETIME, nullable=True)
    )
    review_initial_requested_at: Mapped[datetime | None] = cast(
        Any, SqlColumn("review_initial_requested_at$", DATETIME, nullable=True)
    )
    review_process_type: Mapped[str | None] = cast(
        Any, SqlColumn("review_process_type$", String, nullable=True)
    )
    review_process_version_id: Mapped[str | None] = cast(
        Any, SqlColumn("review_process_version_id$", String, nullable=True)
    )
    review_process: Mapped[str | None] = cast(
        Any, SqlColumn("review_process$", String, nullable=True)
    )
    review_requested_at: Mapped[datetime | None] = cast(
        Any, SqlColumn("review_requested_at$", DATETIME, nullable=True)
    )
    review_status_changed_at: Mapped[datetime | None] = cast(
        Any, SqlColumn("review_status_changed_at$", DATETIME, nullable=True)
    )
    review_status: Mapped[str | None] = cast(
        Any, SqlColumn("review_status$", String, nullable=True)
    )
    workflow_id: Mapped[str | None] = cast(
        Any, SqlColumn("workflow_id$", String, nullable=True)
    )


class CustomEntityMixin:
    file_registry_id: Mapped[str | None] = cast(
        Any, SqlColumn("file_registry_id$", String, nullable=True)
    )
    is_registered: Mapped[bool | None] = cast(
        Any, SqlColumn("is_registered$", Boolean, nullable=True)
    )
    project_id: Mapped[str | None] = cast(
        Any, SqlColumn("project_id$", String, nullable=True)
    )
    type: Mapped[str | None] = cast(Any, SqlColumn("type$", String, nullable=True))
    validation_status: Mapped[str | None] = cast(
        Any, SqlColumn("validation_status$", String, nullable=True)
    )


class DnaOligoMixin:
    # bases = SqlColumn("bases$", String, nullable=True)
    file_registry_id: Mapped[str | None] = cast(
        Any, SqlColumn("file_registry_id$", String, nullable=True)
    )
    is_registered: Mapped[bool | None] = cast(
        Any, SqlColumn("is_registered$", Boolean, nullable=True)
    )
    project_id: Mapped[str | None] = cast(
        Any, SqlColumn("project_id$", String, nullable=True)
    )
    type: Mapped[str | None] = cast(Any, SqlColumn("type$", String, nullable=True))
    validation_status: Mapped[str | None] = cast(
        Any, SqlColumn("validation_status$", String, nullable=True)
    )


class RnaOligoMixin:
    # bases = SqlColumn("bases$", String, nullable=True)
    file_registry_id: Mapped[str | None] = cast(
        Any, SqlColumn("file_registry_id$", String, nullable=True)
    )
    is_registered: Mapped[bool | None] = cast(
        Any, SqlColumn("is_registered$", Boolean, nullable=True)
    )
    project_id: Mapped[str | None] = cast(
        Any, SqlColumn("project_id$", String, nullable=True)
    )
    type: Mapped[str | None] = cast(Any, SqlColumn("type$", String, nullable=True))
    validation_status: Mapped[str | None] = cast(
        Any, SqlColumn("validation_status$", String, nullable=True)
    )


class DnaSequenceMixin:
    # bases = SqlColumn("bases$", String, nullable=True)
    # bases_length_exceeds_limit = SqlColumn("bases_length_exceeds_limit$", Boolean, nullable=True)
    file_registry_id: Mapped[str | None] = cast(
        Any, SqlColumn("file_registry_id$", String, nullable=True)
    )
    is_registered: Mapped[bool | None] = cast(
        Any, SqlColumn("is_registered$", Boolean, nullable=True)
    )
    project_id: Mapped[str | None] = cast(
        Any, SqlColumn("project_id$", String, nullable=True)
    )
    type: Mapped[str | None] = cast(Any, SqlColumn("type$", String, nullable=True))
    validation_status: Mapped[str | None] = cast(
        Any, SqlColumn("validation_status$", String, nullable=True)
    )


class RnaSequenceMixin:
    # bases = SqlColumn("bases$", String, nullable=True)
    # bases_length_exceeds_limit = SqlColumn("bases_length_exceeds_limit$", Boolean, nullable=True)
    file_registry_id: Mapped[str | None] = cast(
        Any, SqlColumn("file_registry_id$", String, nullable=True)
    )
    is_registered: Mapped[bool | None] = cast(
        Any, SqlColumn("is_registered$", Boolean, nullable=True)
    )
    project_id: Mapped[str | None] = cast(
        Any, SqlColumn("project_id$", String, nullable=True)
    )
    type: Mapped[str | None] = cast(Any, SqlColumn("type$", String, nullable=True))
    validation_status: Mapped[str | None] = cast(
        Any, SqlColumn("validation_status$", String, nullable=True)
    )


class AaSequenceMixin:
    # amino_acids = SqlColumn("amino_acids$", String, nullable=True)
    # amino_acids_length_exceeds_limit = SqlColumn("amino_acids_length_exceeds_limit$", Boolean, nullable=True)
    file_registry_id: Mapped[str | None] = cast(
        Any, SqlColumn("file_registry_id$", String, nullable=True)
    )
    is_registered: Mapped[bool | None] = cast(
        Any, SqlColumn("is_registered$", Boolean, nullable=True)
    )
    project_id: Mapped[str | None] = cast(
        Any, SqlColumn("project_id$", String, nullable=True)
    )
    type: Mapped[str | None] = cast(Any, SqlColumn("type$", String, nullable=True))
    validation_status: Mapped[str | None] = cast(
        Any, SqlColumn("validation_status$", String, nullable=True)
    )


class MixtureMixin:
    allow_measured_ingredients: Mapped[bool | None] = cast(
        Any, SqlColumn("allow_measured_ingredients$", Boolean, nullable=True)
    )
    amount: Mapped[Decimal | None] = cast(
        Any, SqlColumn("amount$", Numeric, nullable=True)
    )
    file_registry_id: Mapped[str | None] = cast(
        Any, SqlColumn("file_registry_id$", String, nullable=True)
    )
    is_registered: Mapped[bool | None] = cast(
        Any, SqlColumn("is_registered$", Boolean, nullable=True)
    )
    project_id: Mapped[str | None] = cast(
        Any, SqlColumn("project_id$", String, nullable=True)
    )
    type: Mapped[str | None] = cast(Any, SqlColumn("type$", String, nullable=True))
    validation_status: Mapped[str | None] = cast(
        Any, SqlColumn("validation_status$", String, nullable=True)
    )


class MoleculeMixin:
    canonical_smiles: Mapped[str | None] = cast(
        Any, SqlColumn("canonical_smiles$", String, nullable=True)
    )
    file_registry_id: Mapped[str | None] = cast(
        Any, SqlColumn("file_registry_id$", String, nullable=True)
    )
    is_registered: Mapped[bool | None] = cast(
        Any, SqlColumn("is_registered$", Boolean, nullable=True)
    )
    project_id: Mapped[str | None] = cast(
        Any, SqlColumn("project_id$", String, nullable=True)
    )
    type: Mapped[str | None] = cast(Any, SqlColumn("type$", String, nullable=True))
    validation_status: Mapped[str | None] = cast(
        Any, SqlColumn("validation_status$", String, nullable=True)
    )
