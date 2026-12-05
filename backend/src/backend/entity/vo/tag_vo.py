"""标签返回值。"""

from backend.entity.vo.base import VOModel


class TagVO(VOModel):
    id: int
    name: str
    color: str
