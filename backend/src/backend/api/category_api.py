"""分类接口（暴露给 window.pywebview.api.category）。"""

from __future__ import annotations

from typing import Any

from backend.service.category_service import CategoryService


class CategoryApi:
    def __init__(self, service: CategoryService) -> None:
        self._service = service

    def list(self) -> list[dict[str, Any]]:
        return [vo.to_dict() for vo in self._service.list_all()]

    def create(self, name: str) -> dict[str, Any]:
        return self._service.create(name).to_dict()

    def rename(self, category_id: int, name: str) -> dict[str, Any]:
        return self._service.rename(category_id, name).to_dict()

    def remove(self, category_id: int) -> None:
        self._service.remove(category_id)
