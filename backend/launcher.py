"""PyInstaller 打包入口：与 `uv run backend` 启动同一个 main()。"""

from backend import main

if __name__ == "__main__":
    main()
