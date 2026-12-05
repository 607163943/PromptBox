<script setup lang="ts">
import { PanelLeftClose, PanelLeftOpen, Plus, Sparkles } from '@lucide/vue'
import ThemeToggle from '@/components/layout/ThemeToggle.vue'
import { Button } from '@/components/ui/button'
import { Kbd } from '@/components/ui/kbd'

defineProps<{
  sidebarCollapsed: boolean
}>()

const emit = defineEmits<{
  (e: 'new-prompt'): void
  (e: 'toggle-sidebar'): void
}>()
</script>

<template>
  <header class="flex h-14 shrink-0 items-center justify-between border-b bg-background px-4">
    <div class="flex min-w-0 items-center gap-2">
      <div
        class="flex size-8 shrink-0 items-center justify-center rounded-lg bg-primary text-primary-foreground"
      >
        <Sparkles class="size-4" />
      </div>

      <Button
        variant="ghost"
        size="icon"
        class="size-9 text-muted-foreground hover:text-foreground"
        :title="sidebarCollapsed ? '展开分类栏' : '收起分类栏'"
        :aria-label="sidebarCollapsed ? '展开分类栏' : '收起分类栏'"
        :aria-expanded="!sidebarCollapsed"
        aria-controls="category-sidebar"
        @click="emit('toggle-sidebar')"
      >
        <PanelLeftOpen v-if="sidebarCollapsed" class="size-5" />
        <PanelLeftClose v-else class="size-5" />
      </Button>

      <Button size="sm" class="h-8 gap-2 px-3 text-xs" @click="emit('new-prompt')">
        <Plus />
        新建 Prompt
        <Kbd class="h-5 bg-primary-foreground/15 px-1.5 text-[10px] text-primary-foreground/80">
          N
        </Kbd>
      </Button>
    </div>

    <div class="flex items-center">
      <ThemeToggle />
    </div>
  </header>
</template>
