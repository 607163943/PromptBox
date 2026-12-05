/**
 * WebView2 下 navigator.clipboard 可能因权限等待而挂起，
 * 优先使用同步的 execCommand，失败后再回退到 Clipboard API。
 */

function copyWithExecCommand(text: string, host: HTMLElement | null): boolean {
  const activeElement = document.activeElement
  const selectionStart =
    activeElement instanceof HTMLTextAreaElement ? activeElement.selectionStart : null
  const selectionEnd =
    activeElement instanceof HTMLTextAreaElement ? activeElement.selectionEnd : null

  const helper = document.createElement('textarea')
  helper.value = text
  helper.setAttribute('readonly', '')
  helper.style.position = 'fixed'
  helper.style.top = '0'
  helper.style.left = '0'
  helper.style.opacity = '0'

  const target = host ?? document.body
  target.appendChild(helper)
  helper.select()

  let succeeded = false
  try {
    succeeded = document.execCommand('copy')
  } catch {
    succeeded = false
  }

  target.removeChild(helper)

  if (activeElement instanceof HTMLElement) activeElement.focus()
  if (activeElement instanceof HTMLTextAreaElement && selectionStart !== null) {
    activeElement.setSelectionRange(selectionStart, selectionEnd ?? selectionStart)
  }

  return succeeded
}

/** 同步复制，返回是否成功（失败时不自动回退）。 */
export function copyText(text: string, host: HTMLElement | null = null): boolean {
  if (!text) return false
  return copyWithExecCommand(text, host)
}

/** 优先 execCommand，失败后回退 Clipboard API。 */
export async function copyTextAsync(
  text: string,
  host: HTMLElement | null = null,
): Promise<boolean> {
  if (!text) return false
  if (copyWithExecCommand(text, host)) return true

  try {
    await navigator.clipboard.writeText(text)
    return true
  } catch {
    return false
  }
}
