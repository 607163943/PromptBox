<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from 'vue'
import { Search } from '@lucide/vue'
import { Checkbox } from '@/components/ui/checkbox'
import { Input } from '@/components/ui/input'
import { Kbd } from '@/components/ui/kbd'

defineProps<{
  searchQuery: string
  searchPlaceholder: string
  showFullText: boolean
  categoryName: string
  resultCount: number
}>()

const emit = defineEmits<{
  (e: 'update:searchQuery', value: string): void
  (e: 'update:showFullText', value: boolean): void
}>()

/* 键盘聚焦（Tab / Ctrl+K）显示完整轮廓，鼠标点击聚焦只显示细微轮廓 */
const keyboardFocus = ref(false)

function handlePointerFocus() {
  keyboardFocus.value = false
}

function focusSearch() {
  const search = document.getElementById('prompt-search')
  if (search instanceof HTMLInputElement) {
    search.focus()
    search.select()
  }
}

function handleShortcut(event: KeyboardEvent) {
  if (event.key === 'Tab') {
    keyboardFocus.value = true
  }

  if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
    event.preventDefault()
    keyboardFocus.value = true
    focusSearch()
  }
}

onMounted(() => window.addEventListener('keydown', handleShortcut))
onBeforeUnmount(() => window.removeEventListener('keydown', handleShortcut))
</script>

<template>
  <div class="shrink-0 border-b bg-background px-5 pt-3.5 pb-3">
    <div class="flex items-center gap-2.5">
      <div class="relative min-w-0 flex-1 sm:max-w-180">
        <Search
          class="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground"
        />
        <Input
          id="prompt-search"
          :model-value="searchQuery"
          :placeholder="searchPlaceholder"
          class="h-9 border-input bg-transparent pr-16 pl-9 text-[13px] shadow-none transition-[color,box-shadow] focus-visible:border-ring focus-visible:bg-transparent focus-visible:ring-ring focus-visible:outline-none dark:focus-visible:border-search-focus dark:focus-visible:ring-search-focus/30"
          :class="keyboardFocus ? 'focus-visible:ring-2' : 'focus-visible:ring-1'"
          @pointerdown="handlePointerFocus"
          @update:model-value="(value) => emit('update:searchQuery', String(value))"
        />
        <Kbd
          class="absolute top-1/2 right-2 -translate-y-1/2 border border-border/80 bg-background/70 px-1.5 text-[10px] text-muted-foreground/80"
        >
          Ctrl+K
        </Kbd>
      </div>

      <div class="ml-auto flex shrink-0 items-center gap-3">
        <span class="whitespace-nowrap text-xs text-muted-foreground">
          {{ categoryName }}
          <span class="font-medium text-foreground tabular-nums">{{ resultCount }}</span>
          条
        </span>
        <label
          for="show-full-text"
          class="flex cursor-pointer items-center gap-2 text-xs whitespace-nowrap text-muted-foreground select-none"
        >
          <Checkbox
            id="show-full-text"
            :model-value="showFullText"
            @update:model-value="(value) => emit('update:showFullText', value === true)"
          />
          显示全文
        </label>
      </div>
    </div>
  </div>
</template>
