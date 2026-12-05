"""组合四个命名空间，作为 pywebview 的 js_api 对象。

pywebview 会递归暴露公开属性并转换为嵌套对象：
    window.pywebview.api.category.list()
    window.pywebview.api.prompt.create(payload)
    window.pywebview.api.tag.update(tagId, patch)
    window.pywebview.api.window.toggle_maximize()
"""

from backend.api.category_api import CategoryApi
from backend.api.prompt_api import PromptApi
from backend.api.tag_api import TagApi
from backend.api.window_api import WindowControls
from backend.service.category_service import CategoryService
from backend.service.prompt_service import PromptService
from backend.service.tag_service import TagService


class AppApi:
    def __init__(self) -> None:
        self.category = CategoryApi(CategoryService())
        self.prompt = PromptApi(PromptService())
        self.tag = TagApi(TagService())
        # 自绘标题栏的窗口生命周期操作，main.py 创建窗口后绑定
        self.window = WindowControls()
