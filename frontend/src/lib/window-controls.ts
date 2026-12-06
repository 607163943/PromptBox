/**
 * 桌面窗口生命周期桥接。
 *
 * 只有 pywebview 桌面窗口会注入 `window.pywebview.api.window`；
 * 浏览器预览没有该对象，所有调用静默降级，保证纯 UI 调试不受影响。
 */
import type { PywebviewWindowApi } from '@/api/types'

function getWindowApi(): PywebviewWindowApi | null {
  if (typeof window === 'undefined') return null
  return window.pywebview?.api?.window ?? null
}

export async function minimizeWindow(): Promise<void> {
  try {
    await getWindowApi()?.minimize()
  } catch {
    /* 浏览器预览或窗口 API 尚未就绪时忽略 */
  }
}

/** 读取当前是否最大化；没有桌面窗口时返回 null。 */
export async function isWindowMaximized(): Promise<boolean | null> {
  const api = getWindowApi()
  if (!api) return null

  try {
    return await api.is_maximized()
  } catch {
    return null
  }
}

/** 返回切换后的最大化状态；没有桌面窗口时返回 null。 */
export async function toggleMaximizeWindow(): Promise<boolean | null> {
  const api = getWindowApi()
  if (!api) return null

  try {
    return await api.toggle_maximize()
  } catch {
    return null
  }
}

/**
 * 从页面标题栏启动原生拖动循环。
 * 最大化时由系统先还原到常态尺寸再跟随鼠标；调用会一直挂起到用户松开鼠标，
 * 调用方无需等待。浏览器预览或窗口 API 未就绪时静默忽略。
 */
export async function startWindowDrag(): Promise<void> {
  try {
    await getWindowApi()?.start_drag()
  } catch {
    /* 浏览器预览或窗口 API 尚未就绪时忽略 */
  }
}

export type WindowResizeDirection =
  'top' | 'bottom' | 'left' | 'right' | 'top-left' | 'top-right' | 'bottom-left' | 'bottom-right'

/**
 * 从页面缩放手柄启动原生缩放循环。
 * 调用会一直挂起到用户松开鼠标（系统模态循环结束），调用方无需等待；
 * 浏览器预览或窗口 API 未就绪时静默忽略。
 */
export async function startWindowResize(direction: WindowResizeDirection): Promise<void> {
  try {
    await getWindowApi()?.start_resize(direction)
  } catch {
    /* 浏览器预览或窗口 API 尚未就绪时忽略 */
  }
}

/**
 * 同步原生窗口外观：亮暗模式 + 原生窗口装饰颜色（与自绘标题栏同色）。
 * 浏览器预览下静默忽略。
 */
export async function setWindowTheme(dark: boolean, titlebarColor: string): Promise<void> {
  try {
    await getWindowApi()?.set_dark_mode(dark, titlebarColor)
  } catch {
    /* 浏览器预览或窗口 API 尚未就绪时忽略 */
  }
}

export async function closeWindow(): Promise<void> {
  try {
    await getWindowApi()?.close()
  } catch {
    /* 浏览器预览或窗口 API 尚未就绪时忽略 */
  }
}
