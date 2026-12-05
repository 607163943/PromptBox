import type { PywebviewApi } from '@/api/types'

declare global {
  interface Window {
    pywebview?: {
      api?: PywebviewApi
    }
  }
}

export {}
