<script setup lang="ts">
import type { HTMLAttributes } from 'vue'
import type { TagColor } from '@/data/tag'
import { X } from '@lucide/vue'
import { computed } from 'vue'
import { cn } from 'cn'
import { TAG_COLORS } from './colors'

interface Props {
  name: string
  color?: TagColor
  active?: boolean
  interactive?: boolean
  /** 在 chip 内显示移除按钮（编辑器中的已选标签） */
  removable?: boolean
  class?: HTMLAttributes['class']
}

const props = withDefaults(defineProps<Props>(), {
  color: 'default',
  active: false,
  interactive: false,
  removable: false,
})

const emit = defineEmits<{
  (e: 'click', event: MouseEvent): void
  (e: 'remove'): void
}>()

const chipClass = computed(() =>
  cn(
    'inline-flex h-5.5 shrink-0 items-center rounded-sm border px-2 text-[11px] font-medium leading-none transition-[filter,box-shadow]',
    TAG_COLORS[props.color].chipClass,
    props.removable && 'gap-0.5 pr-1',
    props.interactive &&
      'cursor-pointer hover:brightness-95 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring/40 focus-visible:ring-offset-1 focus-visible:ring-offset-background',
    props.active && 'ring-2 ring-primary/30 ring-offset-1 ring-offset-background',
    props.class,
  ),
)
</script>

<template>
  <component
    :is="interactive ? 'button' : 'span'"
    :type="interactive ? 'button' : undefined"
    :aria-pressed="interactive ? active : undefined"
    :class="chipClass"
    :title="name"
    @click="interactive && emit('click', $event)"
  >
    <span class="max-w-40 truncate px-0.5 leading-4">{{ name }}</span>
    <button
      v-if="removable"
      type="button"
      class="-mr-0.5 inline-flex size-3.5 shrink-0 items-center justify-center rounded-full opacity-60 transition-[opacity,background-color] hover:bg-foreground/10 hover:opacity-100 focus-visible:opacity-100 focus-visible:outline-none"
      :aria-label="`移除标签 ${name}`"
      :title="`移除标签 ${name}`"
      @click.stop="emit('remove')"
    >
      <X class="size-3" />
    </button>
  </component>
</template>
