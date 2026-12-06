"""PromptBox 通用配置。

路径按运行形态分三种模式：
- dev：源码运行（uv run backend），数据库在 backend/，日志在仓库根 log/；
- test：测试版打包产物（build.ps1 -Test），数据库与日志在 exe 同级目录；
- prod：正式打包产物 / 安装版，数据库与日志固定放当前用户的
  %LOCALAPPDATA%\\PromptBox，与程序安装路径无关（程序目录只读也不受影响）。
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# .../PromptBox/backend（config.py 位于 src/backend/core/ 下，向上三级）
BACKEND_ROOT = Path(__file__).resolve().parents[3]

IS_FROZEN = getattr(sys, "frozen", False)

if not IS_FROZEN:
    APP_MODE = "dev"
    FRONTEND_DIST_INDEX = BACKEND_ROOT.parent / "frontend" / "dist" / "index.html"
    DB_PATH = BACKEND_ROOT / "data.db"
    LOG_DIR = BACKEND_ROOT.parent / "log"
else:
    # 包内只读资源：onefile 为临时解压目录，onedir 为 exe 同级的 _internal
    RESOURCE_ROOT = Path(sys._MEIPASS)
    EXE_DIR = Path(sys.executable).resolve().parent

    # 测试版由 build.ps1 -Test 生成：产物目录为 dist/PromptBoxTest，
    # 构建脚本会在 _internal 写入 build_mode.txt；exe 名作为兜底判断。
    is_test_build = (RESOURCE_ROOT / "build_mode.txt").is_file() or (
        Path(sys.executable).stem.lower() == "promptboxtest"
    )
    APP_MODE = "test" if is_test_build else "prod"

    FRONTEND_DIST_INDEX = RESOURCE_ROOT / "frontend" / "dist" / "index.html"

    if APP_MODE == "test":
        # 测试版：数据与日志放到 exe 同级，方便直接验证打包效果；
        # 与正式版的 %LOCALAPPDATA% 数据互不影响。
        DB_PATH = EXE_DIR / "data.db"
        LOG_DIR = EXE_DIR / "log"
    else:
        # 正式版：持久化数据固定放当前用户目录，与程序安装路径无关；
        # 每个 Windows 账户使用各自的数据，互不影响。不能写 _MEIPASS（退出即删）。
        local_appdata = os.environ.get("LOCALAPPDATA")
        DATA_ROOT = Path(local_appdata) if local_appdata else Path.home() / "AppData" / "Local"
        DATA_ROOT = DATA_ROOT / "PromptBox"
        DB_PATH = DATA_ROOT / "data.db"
        LOG_DIR = DATA_ROOT / "log"


# 源码运行时由 pywebview 设置窗口 / 任务栏图标；打包后读取 exe 内嵌图标，无需传路径
APP_ICON = None if IS_FROZEN else BACKEND_ROOT / "assets" / "PromptBox.ico"

# 仅 dev 开启 CDP / DevTools 并加载 Vite；test / prod 使用打包进去的前端构建产物
DEBUG = APP_MODE == "dev"
USE_DEV_SERVER = DEBUG
DEV_SERVER_URL = "http://127.0.0.1:8000"

# 日志：源码为 PromptBox/log/prompt_box.log；测试版在 exe 同级 log/；
# 正式版为 %LOCALAPPDATA%\PromptBox\log/。
# 每 10MB 滚动一次，最多保留 20 个旧文件（默认命名 prompt_box.log.1 ~ prompt_box.log.20）
LOG_FILE = LOG_DIR / "prompt_box.log"
LOG_MAX_BYTES = 10 * 1024 * 1024
LOG_BACKUP_COUNT = 20

CDP_PORT = 9222
WINDOW_TITLE = "PromptBox - Prompt 仓库"
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 800
WINDOW_MIN_WIDTH = 1024
WINDOW_MIN_HEIGHT = 720
