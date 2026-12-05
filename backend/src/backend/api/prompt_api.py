"""Prompt 接口（暴露给 window.pywebview.api.prompt）。"""

from __future__ import annotations

from typing import Any

from backend.entity.dto.prompt_dto import PromptSaveDTO
from backend.service.prompt_service import PromptService


class PromptApi:
    def __init__(self, service: PromptService) -> None:
        self._service = service

    def list(self) -> list[dict[str, Any]]:
        return [vo.to_dict() for vo in self._service.list_all()]

    def create(self, payload: dict[str, Any]) -> dict[str, Any]:
        dto = PromptSaveDTO.model_validate(payload)
        return self._service.create(dto).to_dict()

    def update(self, prompt_id: int, payload: dict[str, Any]) -> dict[str, Any]:
        dto = PromptSaveDTO.model_validate(payload)
        return self._service.update(prompt_id, dto).to_dict()

    def save_as(self, payload: dict[str, Any]) -> dict[str, Any]:
        dto = PromptSaveDTO.model_validate(payload)
        return self._service.save_as(dto).to_dict()

    def remove(self, prompt_id: int) -> None:
        self._service.remove(prompt_id)
