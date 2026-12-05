"""Prompt 返回值。"""

from datetime import datetime

from backend.entity.vo.base import VOModel


class PromptVO(VOModel):
    id: int
    title: str
    content: str
    category_id: int
    tag_ids: list[int]
    create_time: datetime
    update_time: datetime
