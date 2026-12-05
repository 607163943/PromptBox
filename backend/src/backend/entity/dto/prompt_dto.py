"""Prompt 增改入参。"""

from __future__ import annotations

from pydantic import Field

from backend.entity.dto.base import CamelModel


class PromptSaveDTO(CamelModel):
    title: str
    category_id: int = 0
    tag_ids: list[int] = Field(default_factory=list)
    content: str = ""
