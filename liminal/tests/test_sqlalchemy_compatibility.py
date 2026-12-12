from datetime import datetime
from typing import Any

from sqlalchemy import Column as SqlColumn
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, configure_mappers

from liminal.base.base_validation_filters import BaseValidatorFilters
from liminal.enums import BenchlingEntityType, BenchlingFieldType
from liminal.enums.benchling_naming_strategy import BenchlingNamingStrategy
from liminal.orm.base import Base
from liminal.orm.base_model import BaseModel
from liminal.orm.base_results_model import BaseResultsModel
from liminal.orm.base_tables.registry_entity import RegistryEntity
from liminal.orm.base_tables.schema import Schema
from liminal.orm.base_tables.user import User
from liminal.orm.column import Column
from liminal.orm.mixins import CustomEntityMixin
from liminal.orm.relationship import multi_relationship, single_relationship
from liminal.orm.results_schema_properties import ResultsSchemaProperties
from liminal.orm.schema_properties import SchemaProperties
from liminal.validation import ValidationSeverity, liminal_validator


class SaCompatParent(BaseModel, CustomEntityMixin):
    __schema_properties__ = SchemaProperties(
        name="SA Compat Parent",
        warehouse_name="sa_compat_parent",
        prefix="SACP",
        entity_type=BenchlingEntityType.CUSTOM_ENTITY,
        naming_strategies=[BenchlingNamingStrategy.NEW_IDS],
    )

    label: SqlColumn = Column(
        name="Label",
        type=BenchlingFieldType.TEXT,
        required=True,
    )
    child_ids: SqlColumn = Column(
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

    parent_id: SqlColumn = Column(
        name="Parent",
        type=BenchlingFieldType.ENTITY_LINK,
        required=False,
        entity_link="sa_compat_parent",
        parent_link=True,
    )
    score: SqlColumn = Column(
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

    entity_id: SqlColumn = Column(
        name="Entity",
        type=BenchlingFieldType.ENTITY_LINK,
        required=True,
        entity_link="sa_compat_parent",
    )
    value: SqlColumn = Column(
        name="Value",
        type=BenchlingFieldType.INTEGER,
        required=False,
    )

    entity = single_relationship("SaCompatParent", entity_id)


def test_orm_models_relationships_queries_and_validation() -> None:
    configure_mappers()

    assert SaCompatParent.validate_model_definition() is True
    assert SaCompatChild.validate_model_definition() is True
    assert set(SaCompatParent.get_columns_dict(exclude_base_columns=True).keys()) == {
        "label",
        "child_ids",
    }
    assert SaCompatParent._sa_class_manager.class_.__name__ == "SaCompatParent"

    engine = create_engine("sqlite://")
    tables: list[Any] = [
        User.__table__,
        Schema.__table__,
        RegistryEntity.__table__,
        SaCompatParent.__table__,
        SaCompatChild.__table__,
        SaCompatResult.__table__,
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
        session.add_all([parent, child, result])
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
