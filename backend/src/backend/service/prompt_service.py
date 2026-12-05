"""Prompt 业务逻辑。"""

from __future__ import annotations

import logging
from datetime import datetime

from sqlmodel import Session

from backend.core.database import session_scope
from backend.dao import category_dao, prompt_dao, prompt_tag_dao, tag_dao
from backend.entity.dto.prompt_dto import PromptSaveDTO
from backend.entity.model.prompt import Prompt
from backend.entity.vo.prompt_vo import PromptVO

logger = logging.getLogger(__name__)


class PromptService:
    MAX_TITLE_LENGTH = 200

    def list_all(self) -> list[PromptVO]:
        with session_scope() as session:
            prompts = prompt_dao.list_all(session)
            tag_ids_by_prompt: dict[int, list[int]] = {}
            for link in prompt_tag_dao.list_all(session):
                tag_ids_by_prompt.setdefault(link.prompt_id, []).append(link.tag_id)

            logger.debug("查询 Prompt 列表：%d 条", len(prompts))
            return [
                self._to_vo(prompt, tag_ids_by_prompt.get(prompt.id or 0, []))
                for prompt in prompts
            ]

    def create(self, dto: PromptSaveDTO) -> PromptVO:
        with session_scope() as session:
            title, tag_ids = self._validate(session, dto)
            prompt = prompt_dao.create(session, title, dto.content, dto.category_id)
            prompt_tag_dao.replace_for_prompt(session, prompt.id or 0, tag_ids)
            vo = self._to_vo(prompt, tag_ids)
        logger.info(
            "创建 Prompt：id=%s，title=%s，category_id=%s，标签 %d 个",
            vo.id,
            vo.title,
            vo.category_id,
            len(vo.tag_ids),
        )
        return vo

    def update(self, prompt_id: int, dto: PromptSaveDTO) -> PromptVO:
        with session_scope() as session:
            prompt = prompt_dao.get(session, prompt_id)
            if prompt is None:
                raise ValueError("Prompt 不存在")

            title, tag_ids = self._validate(session, dto)
            prompt.title = title
            prompt.content = dto.content
            prompt.category_id = dto.category_id
            prompt.update_time = datetime.now()
            session.add(prompt)
            session.flush()

            prompt_tag_dao.replace_for_prompt(session, prompt_id, tag_ids)
            vo = self._to_vo(prompt, tag_ids)
        logger.info(
            "更新 Prompt：id=%s，title=%s，category_id=%s，标签 %d 个",
            vo.id,
            vo.title,
            vo.category_id,
            len(vo.tag_ids),
        )
        return vo

    def save_as(self, dto: PromptSaveDTO) -> PromptVO:
        """另存为：标题追加「副本」，复制分类、标签与正文。"""
        duplicated_title = f"{dto.title.strip()} 副本"
        duplicated = dto.model_copy(update={"title": duplicated_title})
        vo = self.create(duplicated)
        logger.info("另存为 Prompt：源 title=%s，新 id=%s", dto.title, vo.id)
        return vo

    def remove(self, prompt_id: int) -> None:
        with session_scope() as session:
            prompt = prompt_dao.get(session, prompt_id)
            if prompt is None:
                raise ValueError("Prompt 不存在")
            title = prompt.title
            prompt_tag_dao.delete_by_prompt_id(session, prompt_id)
            prompt_dao.delete(session, prompt)
        logger.info("删除 Prompt：id=%s，title=%s", prompt_id, title)

    def _validate(self, session: Session, dto: PromptSaveDTO) -> tuple[str, list[int]]:
        title = dto.title.strip()
        if not title:
            raise ValueError("标题不能为空")
        if len(title) > self.MAX_TITLE_LENGTH:
            raise ValueError(f"标题不能超过 {self.MAX_TITLE_LENGTH} 个字符")

        if dto.category_id != 0 and category_dao.get(session, dto.category_id) is None:
            raise ValueError("分类不存在")

        tag_ids = list(dict.fromkeys(dto.tag_ids))
        for tag_id in tag_ids:
            if tag_dao.get(session, tag_id) is None:
                raise ValueError("标签不存在")

        return title, tag_ids

    @staticmethod
    def _to_vo(prompt: Prompt, tag_ids: list[int]) -> PromptVO:
        return PromptVO(
            id=prompt.id or 0,
            title=prompt.title,
            content=prompt.content,
            category_id=prompt.category_id,
            tag_ids=tag_ids,
            create_time=prompt.create_time,
            update_time=prompt.update_time,
        )
