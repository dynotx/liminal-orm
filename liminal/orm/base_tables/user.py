from __future__ import annotations

from datetime import datetime
from typing import Any, cast

from sqlalchemy import DATETIME, Boolean, Column, String
from sqlalchemy.orm import Mapped

from liminal.orm.base import Base


class User(Base):
    __tablename__ = "user$raw"

    id: Mapped[str] = cast(Any, Column(String, nullable=False, primary_key=True))
    created_at: Mapped[datetime] = cast(Any, Column(DATETIME, nullable=False))
    email: Mapped[str] = cast(Any, Column(String, nullable=False))
    handle: Mapped[str] = cast(Any, Column(String, nullable=False))
    is_suspended: Mapped[bool] = cast(Any, Column(Boolean, nullable=False))
    name: Mapped[str] = cast(Any, Column(String, nullable=False))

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
