"""PromptBox 桌面应用入口。"""

from __future__ import annotations

import logging

import webview

from backend.api import AppApi
from backend.core import config
from backend.core.database import init_db
from backend.core.logger import setup_logging

logger = logging.getLogger(__name__)


def main() -> None:
    setup_logging()
    try:
        _run()
    except Exception:
        logger.exception("PromptBox 启动失败")
        raise
    logger.info("PromptBox 已退出")


def _run() -> None:
    logger.info(
        "PromptBox 启动：debug=%s，dev_server=%s，db=%s",
        config.DEBUG,
        config.USE_DEV_SERVER,
        config.DB_PATH,
    )

    # 检测开发/生产环境
    if config.USE_DEV_SERVER:
        url = config.DEV_SERVER_URL
    else:
        if not config.FRONTEND_DIST_INDEX.exists():
            logger.error("未找到前端构建产物：%s", config.FRONTEND_DIST_INDEX)
            raise FileNotFoundError("程序文件不完整，缺少界面资源。请重新安装")
        url = str(config.FRONTEND_DIST_INDEX)
    logger.info("窗口地址：%s", url)

    init_db()

    if config.DEBUG:
        # WebView2 远程调试：先启动应用，待端口可用后再让 MCP 附加
        webview.settings["REMOTE_DEBUGGING_PORT"] = config.CDP_PORT
        webview.settings["OPEN_DEVTOOLS_IN_DEBUG"] = False
        logger.info("WebView2 远程调试端口：%d", config.CDP_PORT)

    webview.create_window(
        config.WINDOW_TITLE,
        url,
        js_api=AppApi(),
        width=config.WINDOW_WIDTH,
        height=config.WINDOW_HEIGHT,
        min_size=(config.WINDOW_MIN_WIDTH, config.WINDOW_MIN_HEIGHT),
        background_color="#ffffff",
        # pywebview 默认禁止选中文本，Prompt 正文需要可选中复制
        text_select=True,
    )
    logger.info(
        "主窗口已创建：%dx%d（最小 %dx%d）",
        config.WINDOW_WIDTH,
        config.WINDOW_HEIGHT,
        config.WINDOW_MIN_WIDTH,
        config.WINDOW_MIN_HEIGHT,
    )
    # private_mode=False 才会持久化 localStorage（主题偏好）
    webview.start(debug=config.DEBUG, private_mode=False)
