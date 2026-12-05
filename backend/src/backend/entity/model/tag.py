"""标签表模型。"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import CheckConstraint, Column, DateTime, String
from sqlmodel import Field, SQLModel

TAG_COLORS: tuple[str, ...] = (
    "default",
    "gray",
    "brown",
    "orange",
    "yellow",
    "green",
    "blue",
    "purple",
    "pink",
    "red",
)

_COLOR_CHECK_SQL = "color IN ('default','gray','brown','orange','yellow','green','blue','purple','pink','red')"


class Tag(SQLModel, table=True):
    __tablename__ = "tb_tag"
    __table_args__ = (CheckConstraint(_COLOR_CHECK_SQL, name="ck_tb_tag_color"),)

    id: int | None = Field(default=None, primary_key=True)
    name: str = Field(
        sa_column=Column(String(50, collation="NOCASE"), nullable=False, unique=True)
    )
    color: str = Field(default="default", max_length=16, nullable=False)
    create_time: datetime = Field(
        default_factory=datetime.now, sa_column=Column(DateTime, nullable=False)
    )
    update_time: datetime = Field(
        default_factory=datetime.now, sa_column=Column(DateTime, nullable=False)
    )
