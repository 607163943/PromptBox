"""标签增量修改入参。"""

from __future__ import annotations

from backend.entity.dto.base import CamelModel


class TagUpdateDTO(CamelModel):
    name: str | None = None
    color: str | None = None
