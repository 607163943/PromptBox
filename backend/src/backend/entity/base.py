"""DTO / VO 共用的 pydantic 基类。提供驼峰映射、json转换"""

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
