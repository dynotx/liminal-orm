from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import DATETIME, Boolean, Numeric, String
from sqlalchemy.orm import Mapped

from liminal.orm.base import mapped_column


class EntryMixin:
    display_id: Mapped[str | None] = mapped_column("display_id$", String, nullable=True)
    review_completed_at: Mapped[datetime | None] = mapped_column(
        "review_completed_at$", DATETIME, nullable=True
    )
    review_initial_requested_at: Mapped[datetime | None] = mapped_column(
        "review_initial_requested_at$", DATETIME, nullable=True
    )
    review_process_type: Mapped[str | None] = mapped_column(
        "review_process_type$", String, nullable=True
    )
    review_process_version_id: Mapped[str | None] = mapped_column(
        "review_process_version_id$", String, nullable=True
    )
    review_process: Mapped[str | None] = mapped_column(
        "review_process$", String, nullable=True
    )
    review_requested_at: Mapped[datetime | None] = mapped_column(
        "review_requested_at$", DATETIME, nullable=True
    )
    review_status_changed_at: Mapped[datetime | None] = mapped_column(
        "review_status_changed_at$", DATETIME, nullable=True
    )
    review_status: Mapped[str | None] = mapped_column(
        "review_status$", String, nullable=True
    )
    workflow_id: Mapped[str | None] = mapped_column(
        "workflow_id$", String, nullable=True
    )


class CustomEntityMixin:
    file_registry_id: Mapped[str | None] = mapped_column(
        "file_registry_id$", String, nullable=True
    )
    is_registered: Mapped[bool | None] = mapped_column(
        "is_registered$", Boolean, nullable=True
    )
    project_id: Mapped[str | None] = mapped_column("project_id$", String, nullable=True)
    type: Mapped[str | None] = mapped_column("type$", String, nullable=True)
    validation_status: Mapped[str | None] = mapped_column(
        "validation_status$", String, nullable=True
    )


class DnaOligoMixin:
    # bases = mapped_column("bases$", String, nullable=True)
    file_registry_id: Mapped[str | None] = mapped_column(
        "file_registry_id$", String, nullable=True
    )
    is_registered: Mapped[bool | None] = mapped_column(
        "is_registered$", Boolean, nullable=True
    )
    project_id: Mapped[str | None] = mapped_column("project_id$", String, nullable=True)
    type: Mapped[str | None] = mapped_column("type$", String, nullable=True)
    validation_status: Mapped[str | None] = mapped_column(
        "validation_status$", String, nullable=True
    )


class RnaOligoMixin:
    # bases = mapped_column("bases$", String, nullable=True)
    file_registry_id: Mapped[str | None] = mapped_column(
        "file_registry_id$", String, nullable=True
    )
    is_registered: Mapped[bool | None] = mapped_column(
        "is_registered$", Boolean, nullable=True
    )
    project_id: Mapped[str | None] = mapped_column("project_id$", String, nullable=True)
    type: Mapped[str | None] = mapped_column("type$", String, nullable=True)
    validation_status: Mapped[str | None] = mapped_column(
        "validation_status$", String, nullable=True
    )


class DnaSequenceMixin:
    # bases = mapped_column("bases$", String, nullable=True)
    # bases_length_exceeds_limit = mapped_column("bases_length_exceeds_limit$", Boolean, nullable=True)
    file_registry_id: Mapped[str | None] = mapped_column(
        "file_registry_id$", String, nullable=True
    )
    is_registered: Mapped[bool | None] = mapped_column(
        "is_registered$", Boolean, nullable=True
    )
    project_id: Mapped[str | None] = mapped_column("project_id$", String, nullable=True)
    type: Mapped[str | None] = mapped_column("type$", String, nullable=True)
    validation_status: Mapped[str | None] = mapped_column(
        "validation_status$", String, nullable=True
    )


class RnaSequenceMixin:
    # bases = mapped_column("bases$", String, nullable=True)
    # bases_length_exceeds_limit = mapped_column("bases_length_exceeds_limit$", Boolean, nullable=True)
    file_registry_id: Mapped[str | None] = mapped_column(
        "file_registry_id$", String, nullable=True
    )
    is_registered: Mapped[bool | None] = mapped_column(
        "is_registered$", Boolean, nullable=True
    )
    project_id: Mapped[str | None] = mapped_column("project_id$", String, nullable=True)
    type: Mapped[str | None] = mapped_column("type$", String, nullable=True)
    validation_status: Mapped[str | None] = mapped_column(
        "validation_status$", String, nullable=True
    )


class AaSequenceMixin:
    # amino_acids = mapped_column("amino_acids$", String, nullable=True)
    # amino_acids_length_exceeds_limit = mapped_column("amino_acids_length_exceeds_limit$", Boolean, nullable=True)
    file_registry_id: Mapped[str | None] = mapped_column(
        "file_registry_id$", String, nullable=True
    )
    is_registered: Mapped[bool | None] = mapped_column(
        "is_registered$", Boolean, nullable=True
    )
    project_id: Mapped[str | None] = mapped_column("project_id$", String, nullable=True)
    type: Mapped[str | None] = mapped_column("type$", String, nullable=True)
    validation_status: Mapped[str | None] = mapped_column(
        "validation_status$", String, nullable=True
    )


class MixtureMixin:
    allow_measured_ingredients: Mapped[bool | None] = mapped_column(
        "allow_measured_ingredients$", Boolean, nullable=True
    )
    amount: Mapped[Decimal | None] = mapped_column("amount$", Numeric, nullable=True)
    file_registry_id: Mapped[str | None] = mapped_column(
        "file_registry_id$", String, nullable=True
    )
    is_registered: Mapped[bool | None] = mapped_column(
        "is_registered$", Boolean, nullable=True
    )
    project_id: Mapped[str | None] = mapped_column("project_id$", String, nullable=True)
    type: Mapped[str | None] = mapped_column("type$", String, nullable=True)
    validation_status: Mapped[str | None] = mapped_column(
        "validation_status$", String, nullable=True
    )


class MoleculeMixin:
    canonical_smiles: Mapped[str | None] = mapped_column(
        "canonical_smiles$", String, nullable=True
    )
    file_registry_id: Mapped[str | None] = mapped_column(
        "file_registry_id$", String, nullable=True
    )
    is_registered: Mapped[bool | None] = mapped_column(
        "is_registered$", Boolean, nullable=True
    )
    project_id: Mapped[str | None] = mapped_column("project_id$", String, nullable=True)
    type: Mapped[str | None] = mapped_column("type$", String, nullable=True)
    validation_status: Mapped[str | None] = mapped_column(
        "validation_status$", String, nullable=True
    )
