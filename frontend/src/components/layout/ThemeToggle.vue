<script setup lang="ts">
import { Moon, Sun } from '@lucide/vue'
import { useTheme } from '@/composables/useTheme'

const { isDark, toggleTheme } = useTheme()
</script>

<template>
  <button
    type="button"
    role="switch"
    :aria-checked="isDark"
    :aria-label="isDark ? '切换到亮色主题' : '切换到暗色主题'"
    :title="isDark ? '切换到亮色主题' : '切换到暗色主题'"
    class="inline-flex h-6 w-12 shrink-0 items-center rounded-full border border-border bg-secondary p-1 shadow-[inset_0_1px_2px_rgba(0,0,0,0.05)] transition-colors duration-200 outline-none select-none hover:bg-accent focus-visible:ring-2 focus-visible:ring-ring/50 focus-visible:ring-offset-2 focus-visible:ring-offset-background motion-reduce:transition-none dark:shadow-[inset_0_1px_2px_rgba(0,0,0,0.4)]"
    @click="toggleTheme"
  >
    <span
      class="flex size-4.5 items-center justify-center rounded-full bg-card text-foreground/80 shadow-sm ring-1 ring-black/5 transition-transform duration-200 ease-out motion-reduce:transition-none dark:bg-background dark:text-foreground dark:ring-white/10"
      :class="isDark ? 'translate-x-5' : 'translate-x-0'"
    >
      <Sun v-if="!isDark" class="size-3 fill-current" aria-hidden="true" />
      <Moon v-else class="size-3.5 fill-current" aria-hidden="true" />
    </span>
  </button>
</template>
