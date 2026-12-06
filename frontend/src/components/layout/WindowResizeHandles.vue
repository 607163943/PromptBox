<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { startWindowResize, type WindowResizeDirection } from '@/lib/window-controls'

interface ResizeHandle {
  direction: WindowResizeDirection
  class: string
}

/*
 * 窗口为 frameless，WebView2 占满客户区并吞掉边缘的 WM_NCHITTEST，
 * 因此用页面上的透明手柄接住 mousedown，再由后端启动 Windows 原生缩放循环。
 * 手柄只在桌面窗口存在时渲染，浏览器预览不产生边缘死区。
 */
const handles: ResizeHandle[] = [
  { direction: 'top', class: 'top-0 right-2 left-2 h-1.5 cursor-ns-resize' },
  { direction: 'bottom', class: 'right-2 bottom-0 left-2 h-1.5 cursor-ns-resize' },
  { direction: 'left', class: 'top-2 bottom-2 left-0 w-1.5 cursor-ew-resize' },
  { direction: 'right', class: 'top-2 right-0 bottom-2 w-1.5 cursor-ew-resize' },
  { direction: 'top-left', class: 'top-0 left-0 size-2 cursor-nwse-resize' },
  { direction: 'top-right', class: 'top-0 right-0 size-2 cursor-nesw-resize' },
  { direction: 'bottom-left', class: 'bottom-0 left-0 size-2 cursor-nesw-resize' },
  { direction: 'bottom-right', class: 'right-0 bottom-0 size-2 cursor-nwse-resize' },
]

const hasWindowApi = ref(false)

function syncWindowApi() {
  hasWindowApi.value = Boolean(window.pywebview?.api?.window)
}

function handleMouseDown(direction: WindowResizeDirection, event: MouseEvent) {
  if (event.button !== 0) return
  event.preventDefault()
  void startWindowResize(direction)
}

onMounted(() => {
  syncWindowApi()
  window.addEventListener('pywebviewready', syncWindowApi)
})

onBeforeUnmount(() => {
  window.removeEventListener('pywebviewready', syncWindowApi)
})
</script>

<template>
  <template v-if="hasWindowApi">
    <div
      v-for="handle in handles"
      :key="handle.direction"
      aria-hidden="true"
      class="pointer-events-auto fixed z-[9999]"
      :class="handle.class"
      @mousedown="handleMouseDown(handle.direction, $event)"
    />
  </template>
</template>
