# -*- mode: python ; coding: utf-8 -*-
"""PromptBox 的 PyInstaller onedir 打包配置。

前端 dist 作为包内资源放进 _internal/frontend/dist；
data.db 与 log/ 由 config.py 按运行模式选择位置（测试版在 exe 同级，
正式版在 %LOCALAPPDATA%\\PromptBox），不在这里收集。
产物名由环境变量 PROMPTBOX_BUILD_NAME 控制：默认 PromptBox；
build.ps1 -Test 会设为 PromptBoxTest，输出到 dist/PromptBoxTest。
"""

import os
from pathlib import Path

spec_dir = Path(SPECPATH)
project_root = spec_dir.parent  # PromptBox/

# 测试版通过环境变量改名，避免覆盖正式产物；默认正式版
build_name = os.environ.get("PROMPTBOX_BUILD_NAME", "PromptBox")

a = Analysis(
    [str(spec_dir / "launcher.py")],
    pathex=[str(spec_dir / "src")],
    datas=[(str(project_root / "frontend" / "dist"), "frontend/dist")],
    hiddenimports=[],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,
    name=build_name,
    console=False,
    upx=False,
    # 应用图标：EXE 资源内嵌，任务栏 / Explorer / Alt+Tab 共用；源文件见 assets/PromptBox.svg
    icon=str(spec_dir / "assets" / "PromptBox.ico"),
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name=build_name,
)
