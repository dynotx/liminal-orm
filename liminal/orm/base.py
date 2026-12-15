import warnings

from sqlalchemy import MetaData
from sqlalchemy.orm import declarative_base

try:
    from sqlalchemy.orm import mapped_column
except ImportError:  # SQLAlchemy 1.4
    from sqlalchemy import Column as mapped_column  # type: ignore[assignment]

    warnings.warn(
        "SQLAlchemy 1.4 support is deprecated and will be removed in Liminal v6. Please upgrade to SQLAlchemy 2.x.",
        FutureWarning,
        stacklevel=2,
    )

# This is necessary for SQLAlchemy, all DBmodels inherit from Base, either directly or indirectly.
# apply a naming convention to the metadata instance (for use in alembic revisions)

convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class _Base:
    # Legacy Liminal models annotate columns as `name: SqlColumn = Column(...)`, including generated
    # model files. SQLAlchemy 2.0 rejects non-`Mapped[]` annotations on mapped attributes unless
    # this flag is set; SQLAlchemy 1.4 ignores it. Keeps existing user models working on both.
    __allow_unmapped__ = True


meta = MetaData(naming_convention=convention)
Base = declarative_base(metadata=meta, cls=_Base)

__all__ = ["Base", "convention", "mapped_column", "meta"]
