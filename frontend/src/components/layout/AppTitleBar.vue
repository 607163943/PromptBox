<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { Copy, Minus, Sparkles, Square, X } from '@lucide/vue'
import { useTheme } from '@/composables/useTheme'
import {
  closeWindow,
  isWindowMaximized,
  minimizeWindow,
  setWindowTheme,
  startWindowDrag,
  toggleMaximizeWindow,
} from '@/lib/window-controls'

/* 最大化状态以窗口壳为准；浏览器预览没有窗口 API，图标保持最大化样式 */
const isMaximized = ref(false)
let resizeSyncTimer: number | undefined
const { isDark } = useTheme()

/*
 * 原生窗口边框跟随主题；pywebviewready 用于补上挂载时 API 尚未注入的那次同步。
 * titlebar-color 用于让原生窗口装饰与自绘标题栏保持同色。
 */
function syncWindowTheme() {
  const titlebarColor =
    getComputedStyle(document.documentElement).getPropertyValue('--sidebar').trim() ||
    (isDark.value ? '#1c1c1c' : '#fbfaf8')
  void setWindowTheme(isDark.value, titlebarColor)
}

/* 系统快捷键 / 双击标题栏 / 拖拽缩放都可能改变窗口状态，resize 时回读真实最大化状态 */
async function syncMaximizedState() {
  const maximized = await isWindowMaximized()
  if (maximized !== null) isMaximized.value = maximized
}

/* 边缘拖拽缩放会连续触发 resize，合并成一次回读即可 */
function scheduleMaximizedSync() {
  window.clearTimeout(resizeSyncTimer)
  resizeSyncTimer = window.setTimeout(() => {
    resizeSyncTimer = undefined
    void syncMaximizedState()
  }, 120)
}

watch(isDark, syncWindowTheme)

onMounted(() => {
  syncWindowTheme()
  void syncMaximizedState()
  window.addEventListener('pywebviewready', syncWindowTheme)
  window.addEventListener('pywebviewready', syncMaximizedState)
  window.addEventListener('resize', scheduleMaximizedSync)
})

onBeforeUnmount(() => {
  window.clearTimeout(resizeSyncTimer)
  window.removeEventListener('pywebviewready', syncWindowTheme)
  window.removeEventListener('pywebviewready', syncMaximizedState)
  window.removeEventListener('resize', scheduleMaximizedSync)
})

/*
 * 标题栏拖动走系统原生拖动循环（最大化时由系统先还原），
 * 原生循环会接管后续鼠标消息，页面收不到 mouseup，@dblclick 不可靠，
 * 因此在 mousedown 里按时间与位移自行判断双击。
 */
const DOUBLE_CLICK_INTERVAL = 500
const DOUBLE_CLICK_DISTANCE = 4
let lastDragDownTime = 0
let lastDragDownX = 0
let lastDragDownY = 0

function handleTitlebarMouseDown(event: MouseEvent) {
  if (event.button !== 0) return
  event.preventDefault()

  const now = performance.now()
  const isDoubleClick =
    now - lastDragDownTime <= DOUBLE_CLICK_INTERVAL &&
    Math.abs(event.screenX - lastDragDownX) <= DOUBLE_CLICK_DISTANCE &&
    Math.abs(event.screenY - lastDragDownY) <= DOUBLE_CLICK_DISTANCE
  lastDragDownTime = now
  lastDragDownX = event.screenX
  lastDragDownY = event.screenY

  if (isDoubleClick) {
    /* 重置计时，避免三连击再次触发 */
    lastDragDownTime = 0
    void handleToggleMaximize()
    return
  }

  void startWindowDrag()
}

function handleMinimize() {
  void minimizeWindow()
}

async function handleToggleMaximize() {
  const next = await toggleMaximizeWindow()
  if (next !== null) isMaximized.value = next
}

function handleClose() {
  void closeWindow()
}
</script>

<template>
  <div class="flex h-9 shrink-0 items-stretch border-b bg-sidebar text-sidebar-foreground">
    <div
      class="flex min-w-0 flex-1 items-center gap-2 px-3 select-none"
      @mousedown="handleTitlebarMouseDown"
    >
      <span
        class="flex size-[18px] shrink-0 items-center justify-center rounded-[5px] bg-primary text-primary-foreground"
        aria-hidden="true"
      >
        <Sparkles class="size-3" />
      </span>
      <span class="truncate text-xs font-medium tracking-wide text-muted-foreground"
        >PromptBox</span
      >
    </div>

    <div class="flex shrink-0 items-stretch">
      <button
        type="button"
        class="flex w-11 items-center justify-center text-muted-foreground transition-colors hover:bg-accent hover:text-foreground focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-ring focus-visible:outline-none"
        title="最小化"
        aria-label="最小化"
        @click="handleMinimize"
      >
        <Minus class="size-3.5" />
      </button>
      <button
        type="button"
        class="flex w-11 items-center justify-center text-muted-foreground transition-colors hover:bg-accent hover:text-foreground focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-ring focus-visible:outline-none"
        :title="isMaximized ? '还原' : '最大化'"
        :aria-label="isMaximized ? '还原' : '最大化'"
        @click="handleToggleMaximize"
      >
        <Copy v-if="isMaximized" class="size-3.5" />
        <Square v-else class="size-3" />
      </button>
      <button
        type="button"
        class="flex w-11 items-center justify-center text-muted-foreground transition-colors hover:bg-titlebar-close-hover hover:text-titlebar-close-foreground focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-ring focus-visible:outline-none"
        title="关闭"
        aria-label="关闭"
        @click="handleClose"
      >
        <X class="size-3.5" />
      </button>
    </div>
  </div>
</template>
