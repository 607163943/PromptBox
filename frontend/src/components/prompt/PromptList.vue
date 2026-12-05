<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { ChevronDown, Inbox } from '@lucide/vue'
import { Button } from '@/components/ui/button'
import { ScrollArea } from '@/components/ui/scroll-area'
import PromptCard from '@/components/prompt/PromptCard.vue'
import type { PromptListItem } from '@/data/prompt'

const PAGE_SIZE = 3

const props = defineProps<{
  items: PromptListItem[]
  showFullText: boolean
  copiedId: string | null
  activeId: string | null
}>()

const emit = defineEmits<{
  (e: 'reset-filters'): void
  (e: 'activate', prompt: PromptListItem): void
  (e: 'copy', prompt: PromptListItem): void
  (e: 'edit', prompt: PromptListItem): void
  (e: 'delete', prompt: PromptListItem): void
}>()

const visibleCount = ref(PAGE_SIZE)

const visibleItems = computed(() => props.items.slice(0, visibleCount.value))
const canLoadMore = computed(() => visibleCount.value < props.items.length)
const scrollKey = computed(() => props.items.map((item) => item.id).join('|'))

function loadMore() {
  if (!canLoadMore.value) return
  visibleCount.value = Math.min(visibleCount.value + PAGE_SIZE, props.items.length)
}

function handleScroll(event: Event) {
  const target = event.target
  if (!(target instanceof HTMLElement) || target.dataset.slot !== 'scroll-area-viewport') return

  const distanceToBottom = target.scrollHeight - target.scrollTop - target.clientHeight
  if (distanceToBottom < 24) loadMore()
}

watch(
  () => props.items,
  () => {
    visibleCount.value = PAGE_SIZE
  },
  { flush: 'post' },
)
</script>

<template>
  <div class="flex min-h-0 flex-1 flex-col bg-canvas">
    <div
      v-if="items.length === 0"
      class="flex flex-1 flex-col items-center justify-center gap-3 px-6 pb-16"
    >
      <div
        class="flex size-10 items-center justify-center rounded-full border bg-background text-muted-foreground"
      >
        <Inbox class="size-5" />
      </div>
      <div class="text-center">
        <p class="text-sm font-medium">没有找到匹配的 Prompt</p>
        <p class="mt-1 text-xs text-muted-foreground">试试更换关键词，或清除当前筛选条件</p>
      </div>
      <Button variant="outline" size="sm" class="h-8 text-xs" @click="emit('reset-filters')">
        清除筛选
      </Button>
    </div>

    <ScrollArea v-else :key="scrollKey" class="min-h-0 flex-1" @scroll.capture="handleScroll">
      <div class="flex flex-col gap-3 px-5 py-4">
        <PromptCard
          v-for="item in visibleItems"
          :key="item.id"
          :prompt="item"
          :show-full-text="showFullText"
          :copied="copiedId === item.id"
          :active="activeId === item.id"
          @activate="emit('activate', item)"
          @copy="emit('copy', item)"
          @edit="emit('edit', item)"
          @delete="emit('delete', item)"
        />

        <div class="flex min-h-8 items-center justify-center py-1">
          <button
            v-if="canLoadMore"
            type="button"
            class="flex items-center gap-1.5 rounded-md px-2.5 py-1 text-[11px] text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
            @click="loadMore"
          >
            <ChevronDown class="size-3.5" />
            继续滚动加载其他 Prompt
            <span class="mx-1 text-border">|</span>
            已显示 {{ visibleItems.length }} / {{ items.length }}
          </button>
          <span v-else class="text-[11px] text-muted-foreground">
            已显示全部 {{ items.length }} 条
          </span>
        </div>
      </div>
    </ScrollArea>
  </div>
</template>
