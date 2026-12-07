"""Windows 单实例控制：重复启动时唤起已有窗口，而不是再开一个窗口。"""

from __future__ import annotations

import ctypes
import logging
import sys
import threading
import time
from collections.abc import Callable

from backend.core import config

logger = logging.getLogger(__name__)

_ERROR_ALREADY_EXISTS = 183
_EVENT_MODIFY_STATE = 0x0002
_INFINITE = 0xFFFFFFFF
_WAIT_OBJECT_0 = 0
_ASFW_ANY = 0xFFFFFFFF
_SW_SHOW = 5
_SW_RESTORE = 9
# 主实例创建互斥量之后、创建事件之前有一个极短的空窗期，
# 启动瞬间的第二次点击需要短暂重试才能拿到事件句柄
_EVENT_OPEN_TIMEOUT = 3.0

if sys.platform == "win32":
    from ctypes import wintypes

    _kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    _user32 = ctypes.WinDLL("user32", use_last_error=True)

    _kernel32.CreateMutexW.argtypes = [
        ctypes.c_void_p,
        wintypes.BOOL,
        wintypes.LPCWSTR,
    ]
    _kernel32.CreateMutexW.restype = wintypes.HANDLE
    _kernel32.CreateEventW.argtypes = [
        ctypes.c_void_p,
        wintypes.BOOL,
        wintypes.BOOL,
        wintypes.LPCWSTR,
    ]
    _kernel32.CreateEventW.restype = wintypes.HANDLE
    _kernel32.OpenEventW.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.LPCWSTR]
    _kernel32.OpenEventW.restype = wintypes.HANDLE
    _kernel32.SetEvent.argtypes = [wintypes.HANDLE]
    _kernel32.SetEvent.restype = wintypes.BOOL
    _kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    _kernel32.WaitForSingleObject.restype = wintypes.DWORD
    _kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    _kernel32.CloseHandle.restype = wintypes.BOOL
    _user32.AllowSetForegroundWindow.argtypes = [wintypes.DWORD]
    _user32.AllowSetForegroundWindow.restype = wintypes.BOOL
    _user32.IsIconic.argtypes = [wintypes.HWND]
    _user32.IsIconic.restype = wintypes.BOOL
    _user32.IsWindowVisible.argtypes = [wintypes.HWND]
    _user32.IsWindowVisible.restype = wintypes.BOOL
    _user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    _user32.ShowWindow.restype = wintypes.BOOL
    _user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    _user32.SetForegroundWindow.restype = wintypes.BOOL


class SingleInstance:
    """按运行模式隔离的单实例守卫。

    主实例保留互斥量与事件句柄直到进程退出（句柄随进程自动关闭）；
    后续实例只负责通知主实例，调用方随后应直接结束进程。
    """

    def __init__(self) -> None:
        self._primary = True
        self._mutex: int | None = None
        self._event: int | None = None
        self._listener: threading.Thread | None = None
        if sys.platform != "win32":
            return

        namespace = f"PromptBox.{config.APP_MODE}"
        self._mutex_name = f"{namespace}.SingleInstance"
        self._event_name = f"{namespace}.Activate"

        mutex = _kernel32.CreateMutexW(None, False, self._mutex_name)
        if not mutex:
            # 互斥量创建失败时退化为不做单实例限制，避免应用完全无法启动
            logger.warning(
                "创建单实例互斥量失败（错误码 %d），本次启动不做单实例限制",
                ctypes.get_last_error(),
            )
            return

        self._mutex = mutex
        self._primary = ctypes.get_last_error() != _ERROR_ALREADY_EXISTS
        if not self._primary:
            return

        # 事件必须在窗口创建前就绪：启动瞬间的第二次点击也能被捕获，
        # 自动重置事件会保留信号，直到监听线程开始等待。
        event = _kernel32.CreateEventW(None, False, False, self._event_name)
        if not event:
            logger.warning(
                "创建单实例激活事件失败（错误码 %d），重复启动将无法唤起窗口",
                ctypes.get_last_error(),
            )
            return
        self._event = event

    @property
    def is_primary(self) -> bool:
        """是否为主实例（首次启动）。"""
        return self._primary

    def notify_existing(self) -> None:
        """后续实例调用：通知主实例把窗口带到前台，调用方随后应退出。"""
        if sys.platform != "win32" or self._primary:
            return

        event = self._open_activate_event()
        if not event:
            logger.warning("检测到已运行的 PromptBox 实例，但未找到其激活事件")
            return

        try:
            # 本进程由用户点击启动，持有前台权限；转授给主实例后，
            # 主实例的 SetForegroundWindow 才能把窗口真正提到最前
            _user32.AllowSetForegroundWindow(_ASFW_ANY)
            if _kernel32.SetEvent(event):
                logger.info("已通知现有 PromptBox 实例唤起窗口")
            else:
                logger.warning(
                    "通知现有 PromptBox 实例失败（错误码 %d）",
                    ctypes.get_last_error(),
                )
        finally:
            _kernel32.CloseHandle(event)

    def watch(self, activate: Callable[[], None]) -> None:
        """主实例调用：启动后台线程，收到激活通知时执行 ``activate``。"""
        if sys.platform != "win32" or not self._primary or self._event is None:
            return

        def _listen() -> None:
            while True:
                result = _kernel32.WaitForSingleObject(self._event, _INFINITE)
                if result != _WAIT_OBJECT_0:
                    logger.warning("等待单实例激活事件失败（返回值 %d）", result)
                    return
                try:
                    activate()
                except Exception:
                    logger.exception("唤起现有窗口失败")

        self._listener = threading.Thread(
            target=_listen,
            name="single-instance",
            daemon=True,
        )
        self._listener.start()

    def _open_activate_event(self) -> int | None:
        deadline = time.monotonic() + _EVENT_OPEN_TIMEOUT
        while True:
            event = _kernel32.OpenEventW(_EVENT_MODIFY_STATE, False, self._event_name)
            if event:
                return event
            if time.monotonic() >= deadline:
                return None
            time.sleep(0.05)
