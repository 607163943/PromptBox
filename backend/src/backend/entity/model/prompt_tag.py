"""Prompt 与标签的关联表模型。"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Column, DateTime, Index, UniqueConstraint
from sqlmodel import Field, SQLModel


class PromptTag(SQLModel, table=True):
    __tablename__ = "tb_prompt_tag"
    __table_args__ = (
        UniqueConstraint("prompt_id", "tag_id", name="uq_tb_prompt_tag_prompt_tag"),
        Index("ix_tb_prompt_tag_tag_id", "tag_id"),
    )

    id: int | None = Field(default=None, primary_key=True)
    prompt_id: int = Field(nullable=False)
    tag_id: int = Field(nullable=False)
    create_time: datetime = Field(
        default_factory=datetime.now, sa_column=Column(DateTime, nullable=False)
    )
    update_time: datetime = Field(
        default_factory=datetime.now, sa_column=Column(DateTime, nullable=False)
    )
