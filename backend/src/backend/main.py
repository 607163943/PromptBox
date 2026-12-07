"""PromptBox 桌面应用入口。"""

from __future__ import annotations

import logging

import webview

from backend.api import AppApi
from backend.core import config
from backend.core.database import init_db
from backend.core.logger import setup_logging
from backend.core.single_instance import SingleInstance

logger = logging.getLogger(__name__)


def main() -> None:
    # 单实例判断放在日志初始化之前：后续启动的实例只负责唤起已有窗口，
    # 不初始化日志 / 数据库，避免两个进程同时写同一个日志文件和数据库。
    instance = SingleInstance()
    if not instance.is_primary:
        instance.notify_existing()
        return

    setup_logging()
    try:
        run(instance)
    except Exception:
        logger.exception("PromptBox 启动失败")
        raise
    logger.info("PromptBox 已退出")


def run(instance: SingleInstance) -> None:
    logger.info(
        "PromptBox 启动：debug=%s，dev_server=%s，db=%s",
        config.DEBUG,
        config.USE_DEV_SERVER,
        config.DB_PATH,
    )

    # 检测是否为开发环境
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
        # 关闭内置控制台调试
        webview.settings["OPEN_DEVTOOLS_IN_DEBUG"] = False
        logger.info("WebView2 远程调试端口：%d", config.CDP_PORT)

    # 注册后端接口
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
    # 绑定控制窗口(现有后端接口需要与窗口交互，需要提供window实例)
    api.window._bind(window)
    # 后续启动的实例通过命名事件请求唤起这个窗口（还原最小化并切到前台）
    instance.watch(api.window._bring_to_front)
    logger.info(
        "主窗口已创建：%dx%d（最小 %dx%d）",
        config.WINDOW_WIDTH,
        config.WINDOW_HEIGHT,
        config.WINDOW_MIN_WIDTH,
        config.WINDOW_MIN_HEIGHT,
    )
    # private_mode=False 才保留 localStorage（主题偏好）；
    # 窗口显示后补回标准框架样式，恢复系统窗口动画
    webview.start(
        api.window._install_native_frame,
        debug=config.DEBUG,
        private_mode=False,
        # WebView2 用户数据目录按模式隔离，避免与其它模式/实例共用 profile 抢占
        storage_path=str(config.WEBVIEW_STORAGE_DIR),
        # 源码运行时任务栏显示项目图标；打包后由 exe 内嵌图标自动提供
        icon=str(config.APP_ICON) if config.APP_ICON else None,
    )
