<script setup lang="ts">
import { Check, Clock, Copy, Ellipsis, Pencil } from '@lucide/vue'
import { Button } from '@/components/ui/button'
import { Card, CardAction, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import TagBadge from '@/components/tag/TagBadge.vue'
import type { PromptListItem } from '@/data/prompt'

defineProps<{
  prompt: PromptListItem
  showFullText: boolean
  copied: boolean
  active: boolean
}>()

const emit = defineEmits<{
  (e: 'activate'): void
  (e: 'copy'): void
  (e: 'edit'): void
  (e: 'delete'): void
}>()
</script>

<template>
  <Card
    class="gap-0 rounded-xl py-0 shadow-none transition-[border-color,box-shadow]"
    :class="
      active
        ? 'border-muted-foreground/60 ring-1 ring-muted-foreground/20'
        : 'border-border/80 hover:border-muted-foreground/25'
    "
    @click="emit('activate')"
  >
    <CardHeader class="grid-cols-[minmax(0,1fr)_auto] items-start gap-1 px-4 pt-3.5 pb-0">
      <div class="flex min-w-0 items-center gap-2">
        <CardTitle class="min-w-0 truncate text-[15px] font-semibold tracking-tight">
          {{ prompt.title }}
        </CardTitle>

        <div class="flex shrink-0 items-center gap-0.5">
          <Button
            variant="ghost"
            size="xs"
            class="h-7 min-w-[4.5rem] gap-1 px-2 text-xs font-normal transition-colors"
            :class="copied ? 'text-foreground' : 'text-muted-foreground hover:text-foreground'"
            @click="emit('copy')"
          >
            <span class="relative size-3.5 shrink-0">
              <Copy
                class="absolute inset-0 size-3.5 transition duration-150"
                :class="copied ? 'scale-75 opacity-0' : 'scale-100 opacity-100'"
              />
              <Check
                class="absolute inset-0 size-3.5 transition duration-150"
                :class="copied ? 'scale-100 opacity-100' : 'scale-75 opacity-0'"
              />
            </span>
            <span aria-live="polite">{{ copied ? '已复制' : '复制' }}</span>
          </Button>
          <Button
            variant="ghost"
            size="xs"
            class="h-7 min-w-[4.5rem] gap-1 px-2 text-xs font-normal text-muted-foreground hover:text-foreground"
            @click="emit('edit')"
          >
            <Pencil class="size-3.5" />
            编辑
          </Button>
        </div>
      </div>

      <CardAction class="row-span-1 mt-0 flex items-center">
        <DropdownMenu>
          <DropdownMenuTrigger as-child>
            <Button
              variant="ghost"
              size="icon-xs"
              class="h-7 w-11 text-muted-foreground hover:text-foreground data-[state=open]:bg-accent data-[state=open]:text-foreground"
              title="更多操作"
              aria-label="更多操作"
            >
              <Ellipsis class="size-4" />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem variant="destructive" @select="emit('delete')">
              删除 Prompt
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </CardAction>
    </CardHeader>

    <CardContent class="px-4 pt-1.5 pb-4">
      <div class="flex flex-wrap items-center gap-x-4 gap-y-2 text-[11px] text-muted-foreground">
        <span class="flex flex-wrap items-center gap-1.5">
          <TagBadge v-for="tag in prompt.tags" :key="tag.id" :name="tag.name" :color="tag.color" />
        </span>

        <span class="ml-auto flex items-center gap-1 tabular-nums">
          <Clock class="size-3" />
          更新: <span class="text-foreground/70">{{ prompt.updatedAt }}</span>
        </span>
      </div>

      <div class="mt-2.5 border-t border-border/60 pt-2.5">
        <p
          class="text-[13px] leading-6 text-foreground/85 whitespace-pre-wrap break-words"
          :class="!showFullText && 'line-clamp-3'"
        >
          {{ prompt.content }}
        </p>
      </div>
    </CardContent>
  </Card>
</template>
