from __future__ import annotations

from datetime import datetime

from sqlalchemy import DATETIME, Boolean, String
from sqlalchemy.orm import Mapped

from liminal.orm.base import Base, mapped_column


class User(Base):
    __tablename__ = "user$raw"

    id: Mapped[str] = mapped_column(String, nullable=False, primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DATETIME, nullable=False)
    email: Mapped[str] = mapped_column(String, nullable=False)
    handle: Mapped[str] = mapped_column(String, nullable=False)
    is_suspended: Mapped[bool] = mapped_column(Boolean, nullable=False)
    name: Mapped[str] = mapped_column(String, nullable=False)

    def __init__(
        self,
        id: str,
        created_at: datetime,
        email: str,
        handle: str,
        is_suspended: bool,
        name: str,
    ):
        self.id = id
        self.created_at = created_at
        self.email = email
        self.handle = handle
        self.is_suspended = is_suspended
        self.name = name
