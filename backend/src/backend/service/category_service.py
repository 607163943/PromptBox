"""分类业务逻辑。"""

from __future__ import annotations

import logging
from datetime import datetime

from backend.dao import category_dao, prompt_dao, prompt_tag_dao
from backend.entity.vo.category_vo import CategoryVO
from backend.core.database import session_scope

logger = logging.getLogger(__name__)


class CategoryService:
    RESERVED_NAMES = {"全部", "未分类"}
    MAX_NAME_LENGTH = 50

    def list_all(self) -> list[CategoryVO]:
        with session_scope() as session:
            categories = category_dao.list_all(session)
            logger.debug("查询分类列表：%d 条", len(categories))
            return [
                CategoryVO(id=category.id or 0, name=category.name)
                for category in categories
            ]

    def create(self, name: str) -> CategoryVO:
        normalized = self._normalize_name(name)
        with session_scope() as session:
            if category_dao.get_by_name(session, normalized) is not None:
                raise ValueError("分类名称已存在")
            category = category_dao.create(session, normalized)
            vo = CategoryVO(id=category.id or 0, name=category.name)
        logger.info("创建分类：id=%s，name=%s", vo.id, vo.name)
        return vo

    def rename(self, category_id: int, name: str) -> CategoryVO:
        normalized = self._normalize_name(name)
        with session_scope() as session:
            category = category_dao.get(session, category_id)
            if category is None:
                raise ValueError("分类不存在")
            duplicate = category_dao.get_by_name(session, normalized, exclude_id=category_id)
            if duplicate is not None:
                raise ValueError("分类名称已存在")
            category.name = normalized
            category.update_time = datetime.now()
            session.add(category)
            vo = CategoryVO(id=category.id or 0, name=category.name)
        logger.info("重命名分类：id=%s，name=%s", vo.id, vo.name)
        return vo

    def remove(self, category_id: int) -> None:
        """删除分类，并在同一事务内级联删除其下全部 Prompt。"""
        with session_scope() as session:
            category = category_dao.get(session, category_id)
            if category is None:
                raise ValueError("分类不存在")

            prompt_ids = prompt_dao.list_ids_by_category(session, category_id)
            prompt_tag_dao.delete_by_prompt_ids(session, prompt_ids)
            prompt_dao.delete_by_category(session, category_id)
            category_dao.delete(session, category)
        logger.info(
            "删除分类：id=%s，级联删除 Prompt %d 个",
            category_id,
            len(prompt_ids),
        )

    @classmethod
    def _normalize_name(cls, name: str) -> str:
        normalized = name.strip()
        if not normalized:
            raise ValueError("分类名称不能为空")
        if len(normalized) > cls.MAX_NAME_LENGTH:
            raise ValueError(f"分类名称不能超过 {cls.MAX_NAME_LENGTH} 个字符")
        if normalized in cls.RESERVED_NAMES:
            raise ValueError(f"「{normalized}」是系统分类名称，不能使用")
        return normalized
