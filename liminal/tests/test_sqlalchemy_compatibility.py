from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import Column as SqlColumn
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, configure_mappers

from liminal.base.base_dropdown import BaseDropdown
from liminal.base.base_validation_filters import BaseValidatorFilters
from liminal.base.properties.base_schema_properties import MixtureSchemaConfig
from liminal.enums import BenchlingEntityType, BenchlingFieldType
from liminal.enums.benchling_naming_strategy import BenchlingNamingStrategy
from liminal.orm.base import Base
from liminal.orm.base_model import BaseModel
from liminal.orm.base_results_model import BaseResultsModel
from liminal.orm.base_tables.registry_entity import RegistryEntity
from liminal.orm.base_tables.schema import Schema
from liminal.orm.base_tables.user import User
from liminal.orm.column import Column
from liminal.orm.mixins import CustomEntityMixin, EntryMixin, MixtureMixin
from liminal.orm.relationship import multi_relationship, single_relationship
from liminal.orm.results_schema_properties import ResultsSchemaProperties
from liminal.orm.schema_properties import SchemaProperties
from liminal.validation import ValidationSeverity, liminal_validator


class SaCompatDropdown(BaseDropdown):
    __benchling_name__ = "SA Compat Dropdown"
    __allowed_values__ = ["opt_a", "opt_b"]


class SaCompatParent(BaseModel, CustomEntityMixin):
    __schema_properties__ = SchemaProperties(
        name="SA Compat Parent",
        warehouse_name="sa_compat_parent",
        prefix="SACP",
        entity_type=BenchlingEntityType.CUSTOM_ENTITY,
        naming_strategies=[BenchlingNamingStrategy.NEW_IDS],
    )

    label = Column(
        name="Label",
        type=BenchlingFieldType.TEXT,
        required=True,
    )
    child_ids = Column(
        name="Child IDs",
        type=BenchlingFieldType.ENTITY_LINK,
        required=False,
        is_multi=True,
        entity_link="sa_compat_child",
    )

    children = multi_relationship("SaCompatChild", child_ids)

    @liminal_validator(validator_level=ValidationSeverity.HIGH)
    def has_label(self) -> None:
        assert self.label


class SaCompatChild(BaseModel, CustomEntityMixin):
    __schema_properties__ = SchemaProperties(
        name="SA Compat Child",
        warehouse_name="sa_compat_child",
        prefix="SACC",
        entity_type=BenchlingEntityType.CUSTOM_ENTITY,
        naming_strategies=[BenchlingNamingStrategy.NEW_IDS],
    )

    parent_id = Column(
        name="Parent",
        type=BenchlingFieldType.ENTITY_LINK,
        required=False,
        entity_link="sa_compat_parent",
        parent_link=True,
    )
    score = Column(
        name="Score",
        type=BenchlingFieldType.DECIMAL,
        required=False,
    )

    parent = single_relationship("SaCompatParent", parent_id)


class SaCompatResult(BaseResultsModel):
    __schema_properties__ = ResultsSchemaProperties(
        name="SA Compat Result",
        warehouse_name="sa_compat_result",
    )

    entity_id = Column(
        name="Entity",
        type=BenchlingFieldType.ENTITY_LINK,
        required=True,
        entity_link="sa_compat_parent",
    )
    value = Column(
        name="Value",
        type=BenchlingFieldType.INTEGER,
        required=False,
    )

    entity = single_relationship("SaCompatParent", entity_id)


class SaCompatLegacyAnnotated(BaseModel, EntryMixin):
    """Covers backwards compatibility for existing models using `: SqlColumn` annotations."""

    __schema_properties__ = SchemaProperties(
        name="SA Compat Legacy Annotated",
        warehouse_name="sa_compat_legacy_annotated",
        prefix="SACL",
        entity_type=BenchlingEntityType.ENTRY,
    )

    legacy_text: SqlColumn = Column(  # type: ignore[assignment]
        name="Legacy Text",
        type=BenchlingFieldType.TEXT,
        required=True,
    )


class SaCompatRichModel(BaseModel, MixtureMixin):
    """Covers explicit __init__, MixtureMixin, dropdown, boolean, datetime, JSON, and _warehouse_name."""

    __schema_properties__ = SchemaProperties(
        name="SA Compat Rich Model",
        warehouse_name="sa_compat_rich_model",
        prefix="SACR",
        entity_type=BenchlingEntityType.MIXTURE,
        naming_strategies=[BenchlingNamingStrategy.NEW_IDS],
        mixture_schema_config=MixtureSchemaConfig(allowMeasuredIngredients=False),
    )

    is_active = Column(
        name="Is Active",
        type=BenchlingFieldType.BOOLEAN,
        required=True,
    )
    recorded_at = Column(
        name="Recorded At",
        type=BenchlingFieldType.DATETIME,
        required=False,
    )
    metadata_blob = Column(
        name="Metadata Blob",
        type=BenchlingFieldType.BLOB_LINK,
        required=False,
    )
    choice = Column(
        name="Choice",
        type=BenchlingFieldType.DROPDOWN,
        required=False,
        dropdown=SaCompatDropdown,
    )
    aliased_field: Column[str | None] = Column(
        name="Aliased Field",
        type=BenchlingFieldType.TEXT,
        required=False,
        _warehouse_name="custom_wh_col",
    )

    def __init__(
        self,
        id: str,
        is_active: bool,
        recorded_at: datetime | None = None,
        metadata_blob: dict[str, Any] | None = None,
        choice: str | None = None,
        aliased_field: str | None = None,
        amount: Decimal | None = None,
    ) -> None:
        self.id = id
        self.is_active = is_active
        self.recorded_at = recorded_at
        self.metadata_blob = metadata_blob
        self.choice = choice
        self.aliased_field = aliased_field
        self.amount = amount
        SaCompatDropdown.validate(choice)


def test_orm_models_relationships_queries_and_validation() -> None:
    configure_mappers()

    assert SaCompatParent.validate_model_definition() is True
    assert SaCompatChild.validate_model_definition() is True
    assert set(SaCompatParent.get_columns_dict(exclude_base_columns=True).keys()) == {
        "label",
        "child_ids",
    }
    assert SaCompatParent.__mapper__.class_.__name__ == "SaCompatParent"

    engine = create_engine("sqlite://")
    tables: list[Any] = [
        User.__table__,
        Schema.__table__,
        RegistryEntity.__table__,
        SaCompatParent.__table__,
        SaCompatChild.__table__,
        SaCompatResult.__table__,
        SaCompatLegacyAnnotated.__table__,
        SaCompatRichModel.__table__,
    ]
    Base.metadata.create_all(engine, tables=tables)

    now = datetime(2026, 1, 1, 12, 0, 0)
    with Session(engine) as session:
        user = User(
            id="usr_1",
            created_at=now,
            email="test@example.com",
            handle="tester",
            is_suspended=False,
            name="Test User",
        )
        session.add(user)

        parent = SaCompatParent(
            id="ent_p1",
            archived=False,
            is_registered=True,
            created_at=now,
            modified_at=now,
            creator_id="usr_1",
            label="parent-1",
            child_ids=["ent_c1"],
        )
        child = SaCompatChild(
            id="ent_c1",
            archived=False,
            is_registered=True,
            created_at=now,
            modified_at=now,
            creator_id="usr_1",
            parent_id="ent_p1",
            score=3.14,
        )
        result = SaCompatResult(
            id="res_1",
            archived=False,
            created_at=now,
            modified_at=now,
            creator_id="usr_1",
            v3_id="ent_p1",
            entity_id="ent_p1",
            value=42,
        )
        legacy = SaCompatLegacyAnnotated(
            id="etr_1",
            archived=False,
            created_at=now,
            modified_at=now,
            creator_id="usr_1",
            display_id="EXP001",
            review_completed_at=now,
            legacy_text="still works on 2.x",
        )
        rich = SaCompatRichModel(
            id="mix_1",
            is_active=True,
            recorded_at=now,
            metadata_blob={"k": "v"},
            choice="opt_a",
            aliased_field="aliased-val",
            amount=Decimal("12.50"),
        )
        session.add_all([parent, child, result, legacy, rich])
        session.commit()

        # Entity queries, relationships, and dataframe conversion
        parents = SaCompatParent.all(session)
        assert len(parents) == 1
        assert parents[0].creator.name == "Test User"
        assert [c.id for c in parents[0].children] == ["ent_c1"]

        children = SaCompatChild.all(session)
        assert len(children) == 1
        assert children[0].parent.id == "ent_p1"

        parent_df = SaCompatParent.df(session)
        assert len(parent_df) == 1
        assert parent_df["label"].tolist() == ["parent-1"]

        # Base filters and validation
        filtered = SaCompatParent.apply_base_filters(
            SaCompatParent.query(session),
            base_filters=BaseValidatorFilters(entity_ids=["ent_p1"]),
        ).all()
        assert [p.id for p in filtered] == ["ent_p1"]

        reports = SaCompatParent.validate(session)
        assert len(reports) == 1
        assert reports[0].valid is True

        reports_df = SaCompatParent.validate_to_df(session)
        assert len(reports_df) == 1

        # Results queries, relationships, and dataframe conversion
        results = SaCompatResult.all(session)
        assert len(results) == 1
        assert results[0].creator.name == "Test User"
        assert results[0].entity.id == "ent_p1"

        results_df = SaCompatResult.df(session)
        assert len(results_df) == 1
        assert results_df["value"].tolist() == [42]

        # SQLAlchemy 2.0-style select() queries and relationship joins
        selected_parent = session.scalars(
            select(SaCompatParent).where(SaCompatParent.label == "parent-1")
        ).one()
        assert selected_parent.id == "ent_p1"

        joined_children = session.scalars(
            select(SaCompatChild)
            .join(SaCompatChild.parent)
            .where(SaCompatParent.label == "parent-1")
        ).all()
        assert [c.id for c in joined_children] == ["ent_c1"]

        # Legacy `: SqlColumn` annotated model + EntryMixin
        selected_legacy = session.scalars(select(SaCompatLegacyAnnotated)).one()
        legacy_text: Any = selected_legacy.legacy_text
        assert legacy_text == "still works on 2.x"
        assert selected_legacy.display_id == "EXP001"

        # Explicit __init__, MixtureMixin, boolean, datetime, JSON, dropdown, _warehouse_name
        selected_rich = session.scalars(
            select(SaCompatRichModel).where(
                SaCompatRichModel.aliased_field == "aliased-val"
            )
        ).one()
        assert selected_rich.is_active is True
        assert selected_rich.recorded_at == now
        assert selected_rich.metadata_blob == {"k": "v"}
        assert selected_rich.choice == "opt_a"
        assert selected_rich.amount == Decimal("12.50")
