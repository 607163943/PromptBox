"""标签接口（暴露给 window.pywebview.api.tag）。"""

from __future__ import annotations

from typing import Any

from backend.entity.dto.tag_dto import TagUpdateDTO
from backend.service.tag_service import TagService


class TagApi:
    def __init__(self, service: TagService) -> None:
        self._service = service

    def list(self) -> list[dict[str, Any]]:
        return [vo.to_dict() for vo in self._service.list_all()]

    def create(self, name: str, color: str) -> dict[str, Any]:
        return self._service.create(name, color).to_dict()

    def update(self, tag_id: int, patch: dict[str, Any]) -> dict[str, Any]:
        dto = TagUpdateDTO.model_validate(patch)
        return self._service.update(tag_id, dto).to_dict()

    def remove(self, tag_id: int) -> None:
        self._service.remove(tag_id)
