"""标签业务逻辑。"""

from __future__ import annotations

import logging
from datetime import datetime

from backend.core.database import session_scope
from backend.dao import prompt_tag_dao, tag_dao
from backend.entity.dto.tag_dto import TagUpdateDTO
from backend.entity.model.tag import TAG_COLORS
from backend.entity.vo.tag_vo import TagVO

logger = logging.getLogger(__name__)


class TagService:
    MAX_NAME_LENGTH = 50

    def list_all(self) -> list[TagVO]:
        with session_scope() as session:
            tags = tag_dao.list_all(session)
            logger.debug("查询标签列表：%d 条", len(tags))
            return [self._to_vo(tag) for tag in tags]

    def create(self, name: str, color: str) -> TagVO:
        normalized = self._normalize_name(name)
        self._validate_color(color)
        with session_scope() as session:
            if tag_dao.get_by_name(session, normalized) is not None:
                raise ValueError("标签名称已存在")
            tag = tag_dao.create(session, normalized, color)
            vo = self._to_vo(tag)
        logger.info("创建标签：id=%s，name=%s，color=%s", vo.id, vo.name, vo.color)
        return vo

    def update(self, tag_id: int, dto: TagUpdateDTO) -> TagVO:
        with session_scope() as session:
            tag = tag_dao.get(session, tag_id)
            if tag is None:
                raise ValueError("标签不存在")

            if dto.name is not None:
                normalized = self._normalize_name(dto.name)
                duplicate = tag_dao.get_by_name(session, normalized, exclude_id=tag_id)
                if duplicate is not None:
                    raise ValueError("标签名称已存在")
                tag.name = normalized

            if dto.color is not None:
                self._validate_color(dto.color)
                tag.color = dto.color

            tag.update_time = datetime.now()
            session.add(tag)
            vo = self._to_vo(tag)
        logger.info("更新标签：id=%s，name=%s，color=%s", vo.id, vo.name, vo.color)
        return vo

    def remove(self, tag_id: int) -> None:
        """删除标签并解除全部关联，不删除任何 Prompt。"""
        with session_scope() as session:
            tag = tag_dao.get(session, tag_id)
            if tag is None:
                raise ValueError("标签不存在")
            name = tag.name
            prompt_tag_dao.delete_by_tag_id(session, tag_id)
            tag_dao.delete(session, tag)
        logger.info("删除标签：id=%s，name=%s", tag_id, name)

    @classmethod
    def _normalize_name(cls, name: str) -> str:
        normalized = name.strip()
        if not normalized:
            raise ValueError("标签名称不能为空")
        if len(normalized) > cls.MAX_NAME_LENGTH:
            raise ValueError(f"标签名称不能超过 {cls.MAX_NAME_LENGTH} 个字符")
        return normalized

    @staticmethod
    def _validate_color(color: str) -> None:
        if color not in TAG_COLORS:
            raise ValueError("标签颜色不合法")

    @staticmethod
    def _to_vo(tag) -> TagVO:
        return TagVO(id=tag.id or 0, name=tag.name, color=tag.color)
