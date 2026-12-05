"""分类表模型。"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Column, DateTime, String
from sqlmodel import Field, SQLModel


class Category(SQLModel, table=True):
    __tablename__ = "tb_category"

    id: int | None = Field(default=None, primary_key=True)
    # 名称忽略大小写唯一（SQLite COLLATE NOCASE）
    name: str = Field(
        sa_column=Column(String(50, collation="NOCASE"), nullable=False, unique=True)
    )
    create_time: datetime = Field(
        default_factory=datetime.now, sa_column=Column(DateTime, nullable=False)
    )
    update_time: datetime = Field(
        default_factory=datetime.now, sa_column=Column(DateTime, nullable=False)
    )
