"""日志系统与日志配置：标准库 logging，控制台 + 滚动文件输出。
"""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler

from backend.core import config

LOG_FORMAT = "%(asctime)s [%(levelname)s] [%(threadName)s] %(name)s - %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
LOG_LEVEL = logging.INFO

# 每 10MB 滚动一次，最多保留 20 个旧文件（默认命名 prompt_box.log.1 ~ prompt_box.log.20）
LOG_FILE = config.LOG_DIR / "prompt_box.log"
LOG_MAX_BYTES = 10 * 1024 * 1024
LOG_BACKUP_COUNT = 20

_configured = False


class _SkipPywebviewConsoleFilter(logging.Filter):
    """pywebview 自带控制台 handler，避免其日志在本应用控制台重复输出。"""

    def filter(self, record: logging.LogRecord) -> bool:
        return not record.name.startswith("pywebview")


def setup_logging() -> None:
    """初始化根 logger（幂等），应用启动时最先调用一次。"""
    global _configured
    if _configured:
        return

    config.LOG_DIR.mkdir(parents=True, exist_ok=True)
    formatter = logging.Formatter(LOG_FORMAT, datefmt=DATE_FORMAT)

    # 日志文件输出配置
    file_handler = RotatingFileHandler(
        LOG_FILE,
        maxBytes=LOG_MAX_BYTES,
        backupCount=LOG_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    # 控制台输出配置
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    # 提供自定义Pywebview过滤日志配置
    console_handler.addFilter(_SkipPywebviewConsoleFilter())

    # 创建日志实例
    root_logger = logging.getLogger()
    # 仅配置全局日志级别作为控制台和文件的输出级别限制
    root_logger.setLevel(LOG_LEVEL)
    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

    _configured = True
