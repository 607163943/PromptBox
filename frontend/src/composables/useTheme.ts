import { readonly, ref } from 'vue'

const STORAGE_KEY = 'promptbox-theme'

/**
 * 主题是应用级 UI 状态：用模块级单例共享，避免多个调用方各持一份。
 * 主题偏好是设计稿唯一的本地持久化项，写入 localStorage；
 * 刷新或重新打开后保持上次选择，其余业务数据仍只存在内存中。
 */
function readStoredDark(): boolean {
  if (typeof window === 'undefined') return false

  try {
    const stored = window.localStorage.getItem(STORAGE_KEY)
    if (stored === 'dark') return true
    if (stored === 'light') return false
  } catch {
    /* 本地存储不可用时退回 <html> 现状 */
  }

  return typeof document !== 'undefined' && document.documentElement.classList.contains('dark')
}

function persistTheme(dark: boolean) {
  try {
    window.localStorage.setItem(STORAGE_KEY, dark ? 'dark' : 'light')
  } catch {
    /* 隐私模式等场景下只保留当前会话 */
  }
}

/* Tailwind 的 dark 变体匹配 .dark 下的元素，因此把标记挂在 <html> 上 */
function applyTheme(dark: boolean) {
  if (typeof document === 'undefined') return
  document.documentElement.classList.toggle('dark', dark)
}

/* 与 index.html 的首屏内联脚本使用同一个存储键，模块加载时再校准一次状态 */
const isDark = ref(readStoredDark())
applyTheme(isDark.value)

export function useTheme() {
  function setDark(dark: boolean) {
    isDark.value = dark
    applyTheme(dark)
    persistTheme(dark)
  }

  function toggleTheme() {
    setDark(!isDark.value)
  }

  return { isDark: readonly(isDark), toggleTheme }
}
