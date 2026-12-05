"""PromptBox 桌面应用入口。"""

from __future__ import annotations

import ctypes
import logging
import sys

import webview

from backend.api import AppApi
from backend.core import config
from backend.core.database import init_db
from backend.core.logger import setup_logging

logger = logging.getLogger(__name__)

# frameless 会移除 WS_THICKFRAME，导致窗口失去鼠标边缘缩放；
# 窗口显示后补回该样式，自绘标题栏与原生边缘缩放可以并存。
_GWL_STYLE = -16
_WS_THICKFRAME = 0x00040000
_SWP_FRAMECHANGED = 0x0020
_SWP_NOMOVE = 0x0002
_SWP_NOSIZE = 0x0001
_SWP_NOZORDER = 0x0004


def _restore_resize_frame(window: webview.Window) -> None:
    """给 frameless 窗口补回 WS_THICKFRAME，恢复鼠标边缘缩放。"""
    if sys.platform != "win32":
        return
    if not window.events.shown.wait(10):
        logger.warning("等待窗口显示超时，未恢复边缘缩放")
        return

    hwnd = window.native.Handle.ToInt32()
    user32 = ctypes.windll.user32
    style = user32.GetWindowLongW(hwnd, _GWL_STYLE)
    if style & _WS_THICKFRAME:
        return

    user32.SetWindowLongW(hwnd, _GWL_STYLE, style | _WS_THICKFRAME)
    user32.SetWindowPos(
        hwnd,
        0,
        0,
        0,
        0,
        0,
        _SWP_FRAMECHANGED | _SWP_NOMOVE | _SWP_NOSIZE | _SWP_NOZORDER,
    )
    logger.info("已恢复 frameless 窗口的边缘缩放")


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

    api = AppApi()
    window = webview.create_window(
        config.WINDOW_TITLE,
        url,
        js_api=api,
        width=config.WINDOW_WIDTH,
        height=config.WINDOW_HEIGHT,
        min_size=(config.WINDOW_MIN_WIDTH, config.WINDOW_MIN_HEIGHT),
        background_color="#ffffff",
        # pywebview 默认禁止选中文本，Prompt 正文需要可选中复制
        text_select=True,
        # 隐藏系统标题栏，由页面顶部自绘；只从标题栏拖动，避免拖拽与文本选择冲突
        frameless=True,
        easy_drag=False,
    )
    api.window._bind(window)
    logger.info(
        "主窗口已创建：%dx%d（最小 %dx%d）",
        config.WINDOW_WIDTH,
        config.WINDOW_HEIGHT,
        config.WINDOW_MIN_WIDTH,
        config.WINDOW_MIN_HEIGHT,
    )
    # private_mode=False 才保留 localStorage（主题偏好）；
    # 启动后补回 frameless 窗口的缩放边框
    webview.start(
        _restore_resize_frame,
        [window],
        debug=config.DEBUG,
        private_mode=False,
    )
