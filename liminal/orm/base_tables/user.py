from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import DATETIME, Boolean, Column, String

from liminal.orm.base import Base


class User(Base):
    __tablename__ = "user$raw"

    id: Any = Column(String, nullable=False, primary_key=True)
    created_at: Any = Column(DATETIME, nullable=False)
    email: Any = Column(String, nullable=False)
    handle: Any = Column(String, nullable=False)
    is_suspended: Any = Column(Boolean, nullable=False)
    name: Any = Column(String, nullable=False)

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
