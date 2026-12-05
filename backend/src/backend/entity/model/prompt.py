"""Prompt 表模型。"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Column, DateTime, Index, String, Text
from sqlmodel import Field, SQLModel


class Prompt(SQLModel, table=True):
    __tablename__ = "tb_prompt"
    __table_args__ = (
        Index("ix_tb_prompt_category_id", "category_id"),
        Index("ix_tb_prompt_update_time", "update_time"),
    )

    id: int | None = Field(default=None, primary_key=True)
    title: str = Field(sa_column=Column(String(200), nullable=False))
    content: str = Field(sa_column=Column(Text, nullable=False))
    # 0 表示「未分类」，不建立 0 号分类行
    category_id: int = Field(default=0, nullable=False)
    create_time: datetime = Field(
        default_factory=datetime.now, sa_column=Column(DateTime, nullable=False)
    )
    update_time: datetime = Field(
        default_factory=datetime.now, sa_column=Column(DateTime, nullable=False)
    )
