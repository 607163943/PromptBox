"""窗口生命周期 API：自绘标题栏所需的窗口操作。

窗口为 frameless（隐藏系统标题栏，由页面顶部自绘），前端通过
window.pywebview.api.window.* 调用：

    window.pywebview.api.window.minimize()
    window.pywebview.api.window.is_maximized()
    window.pywebview.api.window.toggle_maximize()
    window.pywebview.api.window.set_dark_mode(dark, titlebar_color)
    window.pywebview.api.window.close()

本模块只负责窗口生命周期与原生边框外观，不涉及任何业务数据。
"""

from __future__ import annotations

import ctypes
import sys

import webview

_DWMWA_USE_IMMERSIVE_DARK_MODE = 20
_DWMWA_CAPTION_COLOR = 35


class WindowControls:
    """自绘标题栏可调用的窗口生命周期操作。"""

    def __init__(self) -> None:
        self._window: webview.Window | None = None

    def _bind(self, window: webview.Window) -> None:
        self._window = window

    def _require_window(self) -> webview.Window:
        if self._window is None:
            raise RuntimeError("窗口尚未初始化")
        return self._window

    def minimize(self) -> None:
        self._require_window().minimize()

    def is_maximized(self) -> bool:
        return _is_maximized(self._require_window())

    def toggle_maximize(self) -> bool:
        window = self._require_window()
        if _is_maximized(window):
            window.restore()
            return False

        window.maximize()
        return True

    def set_dark_mode(self, dark: bool, titlebar_color: str = "") -> None:
        """让原生窗口边框跟随页面主题，并把非客户区染成标题栏颜色。

        仅处理 Windows 的 DWM 窗口外观；titlebar_color 传 #rrggbb，
        用于填平 frameless + WS_THICKFRAME 在窗口顶部留下的非客户区。
        """
        if sys.platform != "win32":
            return

        hwnd = self._require_window().native.Handle.ToInt32()
        dwmapi = ctypes.windll.dwmapi
        dark_value = ctypes.c_int(1 if dark else 0)
        dwmapi.DwmSetWindowAttribute(
            hwnd,
            _DWMWA_USE_IMMERSIVE_DARK_MODE,
            ctypes.byref(dark_value),
            ctypes.sizeof(dark_value),
        )

        colorref = _colorref(titlebar_color)
        if colorref is not None:
            color_value = ctypes.c_int(colorref)
            dwmapi.DwmSetWindowAttribute(
                hwnd,
                _DWMWA_CAPTION_COLOR,
                ctypes.byref(color_value),
                ctypes.sizeof(color_value),
            )

    def close(self) -> None:
        self._require_window().destroy()


def _colorref(color: str) -> int | None:
    """把 #rrggbb 转成 DWMWA 使用的 COLORREF（0x00BBGGRR）。"""
    value = color.strip().lstrip("#")
    if len(value) != 6:
        return None
    try:
        red, green, blue = (int(value[index : index + 2], 16) for index in (0, 2, 4))
    except ValueError:
        return None
    return red | (green << 8) | (blue << 16)


def _is_maximized(window: webview.Window) -> bool:
    if sys.platform != "win32":
        return False
    hwnd = window.native.Handle.ToInt32()
    return bool(ctypes.windll.user32.IsZoomed(hwnd))
