"""DTO / VO 共用的 pydantic 基类。

Python 内部使用 snake_case，跨 pywebview 桥时按 camelCase 序列化，
前端可直接使用设计稿里的 camelCase 字段。
"""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, populate_by_name=True)


class VOModel(CamelModel):
    """返回给前端的实体基类。"""

    def to_dict(self) -> dict[str, Any]:
        return self.model_dump(mode="json", by_alias=True)
