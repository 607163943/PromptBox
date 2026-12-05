"""PromptBox 通用配置。

所有路径都基于包位置推导，不依赖启动时的工作目录。
"""

from __future__ import annotations

import os
from pathlib import Path

# .../PromptBox/backend（config.py 位于 src/backend/core/ 下，向上三级）
BACKEND_ROOT = Path(__file__).resolve().parents[3]

DEBUG = os.getenv("PROMPTBOX_DEBUG", "1") == "1"
USE_DEV_SERVER = os.getenv("PROMPTBOX_USE_DEV_SERVER", "1" if DEBUG else "0") == "1"
DEV_SERVER_URL = os.getenv("PROMPTBOX_DEV_URL", "http://127.0.0.1:8000")
FRONTEND_DIST_INDEX = BACKEND_ROOT.parent / "frontend" / "dist" / "index.html"

DB_PATH = Path(os.getenv("PROMPTBOX_DB_PATH", str(BACKEND_ROOT / "data.db")))

# 日志：PromptBox/log/prompt_box.log
# 每 10MB 滚动一次，最多保留 20 个旧文件（prompt_box.1.log ~ prompt_box.20.log）
LOG_DIR = BACKEND_ROOT.parent / "log"
LOG_FILE = LOG_DIR / "prompt_box.log"
LOG_MAX_BYTES = 10 * 1024 * 1024
LOG_BACKUP_COUNT = 20

CDP_PORT = 9222
WINDOW_TITLE = "PromptBox - Prompt 仓库"
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 800
WINDOW_MIN_WIDTH = 1024
WINDOW_MIN_HEIGHT = 720
