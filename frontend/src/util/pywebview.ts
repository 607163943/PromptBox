import type { PywebviewApi } from '@/api/types'

/**
 * pywebview JS API 适配器。
 *
 * - window.pywebview 在页面导航完成后才注入，必须等 `pywebviewready`；
 * - 纯浏览器开发环境（没有 pywebview）在 DEV 下回退到内存 mock，便于只调 UI；
 * - 生产环境没有桥接时直接报错，避免静默失败。
 */

function getInjectedApi(): PywebviewApi | null {
  const api = window.pywebview?.api
  if (api && api.category && api.prompt && api.tag) return api
  return null
}

let apiPromise: Promise<PywebviewApi> | null = null

async function resolveApi(): Promise<PywebviewApi> {
  const injected = getInjectedApi()
  if (injected) return injected

  const api = await new Promise<PywebviewApi | null>((resolve) => {
    const onReady = () => {
      window.removeEventListener('pywebviewready', onReady)
      resolve(getInjectedApi())
    }

    window.addEventListener('pywebviewready', onReady, { once: true })

    if (import.meta.env.DEV) {
      // 普通 Chrome 里永远不会触发 pywebviewready，超时后走 mock
      window.setTimeout(() => {
        window.removeEventListener('pywebviewready', onReady)
        resolve(getInjectedApi())
      }, 2000)
    }
  })

  if (api) return api

  if (import.meta.env.DEV) {
    const { createMockApi } = await import('@/api/mock')
    console.info('[PromptBox] 未检测到 pywebview，已启用浏览器内存 mock')
    return createMockApi()
  }

  throw new Error('未检测到 pywebview 桥接，请通过桌面应用启动 PromptBox')
}

export default function getPywebviewApi(): Promise<PywebviewApi> {
  if (!apiPromise) apiPromise = resolveApi()
  return apiPromise
}
