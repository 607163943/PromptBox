"""窗口生命周期 API：自绘标题栏与边缘缩放所需的窗口操作。

窗口为 frameless（隐藏系统标题栏，由页面顶部自绘），前端通过
window.pywebview.api.window.* 调用：

    window.pywebview.api.window.minimize()
    window.pywebview.api.window.is_maximized()
    window.pywebview.api.window.toggle_maximize()
    window.pywebview.api.window.start_drag()
    window.pywebview.api.window.start_resize(direction)
    window.pywebview.api.window.set_dark_mode(dark, titlebar_color)
    window.pywebview.api.window.close()

窗口说明：frameless 隐藏系统标题栏，由页面顶部自绘。窗口显示后补回
WS_CAPTION / WS_THICKFRAME / WS_MINIMIZEBOX / WS_MAXIMIZEBOX，并常驻
WM_NCCALCSIZE 子类让客户区铺满整窗（最大化时限制在显示器工作区），
系统因此会播放最小化 / 最大化 / 还原过渡动画，自绘标题栏不受影响。

拖动说明：不使用 pywebview 的 pywebview-drag-region（JS 逐帧调用
window.move → SetWindowPos，只会平移最大化窗口、不会先还原），改为页面
标题栏 mousedown 后发送 WM_NCLBUTTONDOWN / HTCAPTION 进入系统原生拖动
循环；最大化时由系统还原到常态尺寸再跟随鼠标，并保留贴边等原生行为。

缩放说明：WebView2 占满客户区并吞掉 WM_NCHITTEST，父窗口收不到边缘命中，
所以由页面透明手柄接住 mousedown，再发送 WM_NCLBUTTONDOWN，让 Windows
进入原生缩放循环；WS_THICKFRAME 与 NCCALCSIZE 子类已常驻。

本模块只负责窗口生命周期与原生边框外观，不涉及任何业务数据。
"""

from __future__ import annotations

import ctypes
import logging
import sys

import webview

logger = logging.getLogger(__name__)

_DWMWA_USE_IMMERSIVE_DARK_MODE = 20
_DWMWA_CAPTION_COLOR = 35

_WM_NCLBUTTONDOWN = 0x00A1
_HT_CAPTION = 0x0002
_WM_NCCALCSIZE = 0x0083
_WM_NCUAHDRAWCAPTION = 0x00AE
_WM_NCUAHDRAWFRAME = 0x00AF
_GWL_STYLE = -16
_WS_CAPTION = 0x00C00000
_WS_THICKFRAME = 0x00040000
_WS_MINIMIZEBOX = 0x00020000
_WS_MAXIMIZEBOX = 0x00010000
# 系统只给带标准框架样式的窗口播放最小化 / 最大化 / 还原过渡动画
_NATIVE_FRAME_STYLE = _WS_CAPTION | _WS_THICKFRAME | _WS_MINIMIZEBOX | _WS_MAXIMIZEBOX
_VK_LBUTTON = 0x01
_MONITOR_DEFAULTTONEAREST = 0x00000002

_SWP_FRAMECHANGED = 0x0020
_SWP_NOMOVE = 0x0002
_SWP_NOSIZE = 0x0001
_SWP_NOZORDER = 0x0004
_SWP_NOACTIVATE = 0x0010
_SWP_RESTORE_FRAME = (
    _SWP_FRAMECHANGED | _SWP_NOMOVE | _SWP_NOSIZE | _SWP_NOZORDER | _SWP_NOACTIVATE
)

_SW_SHOW = 5
_SW_RESTORE = 9

_SUBCLASS_ID = 0x5042  # 'PB'，缩放期间临时安装
_FRAME_SUBCLASS_ID = 0x5043  # 'PC'，窗口生命周期内常驻

_RESIZE_HIT_TEST = {
    "left": 10,
    "right": 11,
    "top": 12,
    "top-left": 13,
    "top-right": 14,
    "bottom": 15,
    "bottom-left": 16,
    "bottom-right": 17,
}

if sys.platform == "win32":
    from ctypes import wintypes

    _user32 = ctypes.WinDLL("user32", use_last_error=True)
    _comctl32 = ctypes.WinDLL("comctl32", use_last_error=True)

    class _MONITORINFO(ctypes.Structure):
        _fields_ = [
            ("cbSize", wintypes.DWORD),
            ("rcMonitor", wintypes.RECT),
            ("rcWork", wintypes.RECT),
            ("dwFlags", wintypes.DWORD),
        ]

    class _NCCALCSIZE_PARAMS(ctypes.Structure):
        _fields_ = [
            ("rgrc", wintypes.RECT * 3),
            ("lppos", ctypes.c_void_p),
        ]

    _SubclassProc = ctypes.WINFUNCTYPE(
        ctypes.c_ssize_t,
        wintypes.HWND,
        wintypes.UINT,
        wintypes.WPARAM,
        wintypes.LPARAM,
        ctypes.c_size_t,
        ctypes.c_size_t,
    )

    _comctl32.SetWindowSubclass.argtypes = [
        wintypes.HWND,
        _SubclassProc,
        ctypes.c_size_t,
        ctypes.c_size_t,
    ]
    _comctl32.SetWindowSubclass.restype = wintypes.BOOL
    _comctl32.RemoveWindowSubclass.argtypes = [
        wintypes.HWND,
        _SubclassProc,
        ctypes.c_size_t,
    ]
    _comctl32.RemoveWindowSubclass.restype = wintypes.BOOL
    _comctl32.DefSubclassProc.argtypes = [
        wintypes.HWND,
        wintypes.UINT,
        wintypes.WPARAM,
        wintypes.LPARAM,
    ]
    _comctl32.DefSubclassProc.restype = ctypes.c_ssize_t
    _user32.SendMessageW.argtypes = [
        wintypes.HWND,
        wintypes.UINT,
        wintypes.WPARAM,
        wintypes.LPARAM,
    ]
    _user32.SendMessageW.restype = ctypes.c_ssize_t
    _user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
    _user32.MonitorFromWindow.restype = wintypes.HMONITOR
    _user32.GetMonitorInfoW.argtypes = [
        wintypes.HMONITOR,
        ctypes.POINTER(_MONITORINFO),
    ]
    _user32.GetMonitorInfoW.restype = wintypes.BOOL
    _user32.IsZoomed.argtypes = [wintypes.HWND]
    _user32.IsZoomed.restype = wintypes.BOOL
    _user32.IsIconic.argtypes = [wintypes.HWND]
    _user32.IsIconic.restype = wintypes.BOOL
    _user32.IsWindowVisible.argtypes = [wintypes.HWND]
    _user32.IsWindowVisible.restype = wintypes.BOOL
    _user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    _user32.ShowWindow.restype = wintypes.BOOL
    _user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    _user32.SetForegroundWindow.restype = wintypes.BOOL

    def _frame_subclass_proc(
        hwnd: int,
        message: int,
        wparam: int,
        lparam: int,
        _subclass_id: int,
        _ref_data: int,
    ) -> int:
        """让原生框架样式不产生非客户区，并把最大化客户区限制在工作区内。"""
        if message == _WM_NCCALCSIZE:
            if wparam:
                params = ctypes.cast(lparam, ctypes.POINTER(_NCCALCSIZE_PARAMS)).contents
                if _user32.IsZoomed(hwnd):
                    monitor = _user32.MonitorFromWindow(hwnd, _MONITOR_DEFAULTTONEAREST)
                    info = _MONITORINFO()
                    info.cbSize = ctypes.sizeof(_MONITORINFO)
                    if monitor and _user32.GetMonitorInfoW(monitor, ctypes.byref(info)):
                        work = info.rcWork
                        params.rgrc[0].left = work.left
                        params.rgrc[0].top = work.top
                        params.rgrc[0].right = work.right
                        params.rgrc[0].bottom = work.bottom
                # 非最大化：保留系统传入的整窗矩形，客户区铺满窗口
            return 0
        if message in (_WM_NCUAHDRAWCAPTION, _WM_NCUAHDRAWFRAME):
            return 0
        return _comctl32.DefSubclassProc(hwnd, message, wparam, lparam)

    _FRAME_SUBCLASS = _SubclassProc(_frame_subclass_proc)


class WindowControls:
    """自绘标题栏可调用的窗口生命周期操作。

    本类实例作为 js_api 的 window 命名空间，pywebview 会把全部公开方法暴露给前端，
    因此 _bind、_install_native_frame 等仅供 Python 侧装配的方法使用下划线前缀，不属于 JS 桥接契约。
    """

    def __init__(self) -> None:
        self._window: webview.Window | None = None

    def _bind(self, window: webview.Window) -> None:
        self._window = window

    def _require_window(self) -> webview.Window:
        if self._window is None:
            raise RuntimeError("窗口尚未初始化")
        return self._window

    def _install_native_frame(self) -> None:
        """窗口显示后补回标准框架样式，恢复系统窗口过渡动画。

        frameless 创建出的 FormBorderStyle.None 窗口没有 WS_CAPTION 等样式，
        系统不会播放最小化 / 最大化 / 还原动画。补回样式后窗口在系统看来
        是标准框架窗口；常驻的 WM_NCCALCSIZE 子类继续让客户区铺满整窗，
        自绘标题栏、拖拽和边缘缩放的现有逻辑保持不变。

        仅 win32 生效；其他平台静默忽略。由 main.py 在 webview.start 回调中调用。
        """
        if sys.platform != "win32":
            return

        window = self._require_window()
        if not window.events.shown.wait(10):
            logger.warning("等待窗口显示超时，未安装原生框架样式")
            return

        def _apply() -> None:
            hwnd = window.native.Handle.ToInt32()
            # 先装子类再改样式，避免加 WS_CAPTION 的瞬间出现非客户区
            _comctl32.SetWindowSubclass(hwnd, _FRAME_SUBCLASS, _FRAME_SUBCLASS_ID, 0)
            style = _user32.GetWindowLongW(hwnd, _GWL_STYLE)
            _user32.SetWindowLongW(hwnd, _GWL_STYLE, style | _NATIVE_FRAME_STYLE)
            _user32.SetWindowPos(hwnd, None, 0, 0, 0, 0, _SWP_RESTORE_FRAME)
            logger.info("已安装原生框架样式，窗口动画交由系统处理")

        from System import Action

        try:
            window.native.Invoke(Action(_apply))
        except Exception:
            logger.exception("安装原生框架样式失败")

    def _bring_to_front(self) -> None:
        """由单实例监听线程调用：还原最小化窗口并切到前台。

        私有方法，仅 Python 侧使用，不暴露给前端 JS；仅 win32 生效，
        其他平台静默忽略。
        """
        if sys.platform != "win32":
            return

        window = self._require_window()
        if not window.events.shown.wait(10):
            logger.warning("等待窗口显示超时，无法唤起窗口")
            return

        def _activate() -> None:
            hwnd = window.native.Handle.ToInt32()
            if _user32.IsIconic(hwnd):
                _user32.ShowWindow(hwnd, _SW_RESTORE)
            elif not _user32.IsWindowVisible(hwnd):
                _user32.ShowWindow(hwnd, _SW_SHOW)
            _user32.SetForegroundWindow(hwnd)
            logger.info("已唤起主窗口")

        # 监听线程不直接操作 WinForms 控件，统一切到 UI 线程执行
        from System import Action

        window.native.Invoke(Action(_activate))

    def minimize(self) -> None:
        self._require_window().minimize()

    def start_drag(self) -> None:
        """从自绘标题栏启动 Windows 原生拖动循环。

        最大化时由系统先还原到常态尺寸再跟随鼠标，保留还原动画与贴边行为。
        调用会挂起到用户松开鼠标（系统模态循环结束）。仅 win32 生效；
        其他平台静默忽略。
        """
        if sys.platform != "win32":
            return

        window = self._require_window()
        hwnd = window.native.Handle.ToInt32()

        def _drag_on_ui_thread() -> None:
            # 快速点击可能在调用到达 UI 线程前已松开左键，直接忽略
            left_button_down = _user32.GetAsyncKeyState(_VK_LBUTTON) & 0x8000
            if not left_button_down:
                return

            _user32.ReleaseCapture()
            _user32.SendMessageW(hwnd, _WM_NCLBUTTONDOWN, _HT_CAPTION, 0)

        # js_api 方法在 pywebview 的 worker 线程执行；
        # ReleaseCapture 与模态循环必须在 UI 线程
        from System import Action

        window.native.Invoke(Action(_drag_on_ui_thread))

    def is_maximized(self) -> bool:
        return _is_maximized(self._require_window())

    def toggle_maximize(self) -> bool:
        window = self._require_window()
        if _is_maximized(window):
            window.restore()
            return False

        window.maximize()
        return True

    def start_resize(self, direction: str) -> None:
        """从页面边缘启动 Windows 原生缩放循环。

        direction 取 top / bottom / left / right 及四个角（如 top-left）。
        仅 win32 生效；其他平台静默忽略。
        """
        if sys.platform != "win32":
            return

        hit_test = _RESIZE_HIT_TEST.get(direction)
        if hit_test is None:
            return

        window = self._require_window()
        hwnd = window.native.Handle.ToInt32()

        def _resize_on_ui_thread() -> None:
            # 最大化窗口不可缩放；触发前左键已松开（快速点击）也直接忽略
            left_button_down = _user32.GetAsyncKeyState(_VK_LBUTTON) & 0x8000
            if _user32.IsZoomed(hwnd) or not left_button_down:
                return

            style = _user32.GetWindowLongW(hwnd, _GWL_STYLE)
            # 稳态样式与常驻子类已由 _install_native_frame 安装；
            # 这里用独立 ID 再装一次做兜底，不会移除常驻子类
            _comctl32.SetWindowSubclass(hwnd, _FRAME_SUBCLASS, _SUBCLASS_ID, 0)
            # SC_SIZE 循环要求 WS_THICKFRAME
            _user32.SetWindowLongW(hwnd, _GWL_STYLE, style | _WS_THICKFRAME)
            try:
                _user32.ReleaseCapture()
                _user32.SendMessageW(hwnd, _WM_NCLBUTTONDOWN, hit_test, 0)
            finally:
                _user32.SetWindowLongW(hwnd, _GWL_STYLE, style)
                _user32.SetWindowPos(hwnd, None, 0, 0, 0, 0, _SWP_RESTORE_FRAME)
                _comctl32.RemoveWindowSubclass(hwnd, _FRAME_SUBCLASS, _SUBCLASS_ID)

        # js_api 方法在 pywebview 的 worker 线程执行；
        # ReleaseCapture 与模态循环必须在 UI 线程
        from System import Action

        window.native.Invoke(Action(_resize_on_ui_thread))

    def set_dark_mode(self, dark: bool, titlebar_color: str = "") -> None:
        """让原生窗口边框跟随页面主题。

        仅处理 Windows 的 DWM 窗口外观；titlebar_color 传 #rrggbb，
        用于让原生窗口装饰与自绘标题栏同色。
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
