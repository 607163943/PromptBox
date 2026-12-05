"""数据库表模型统一导出（导入本模块即完成元数据注册）。"""

from backend.entity.model.category import Category
from backend.entity.model.prompt import Prompt
from backend.entity.model.prompt_tag import PromptTag
from backend.entity.model.tag import TAG_COLORS, Tag

__all__ = ["Category", "Prompt", "PromptTag", "TAG_COLORS", "Tag"]
