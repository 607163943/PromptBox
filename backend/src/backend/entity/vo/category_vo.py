"""分类返回值。"""

from backend.entity.vo.base import VOModel


class CategoryVO(VOModel):
    id: int
    name: str
