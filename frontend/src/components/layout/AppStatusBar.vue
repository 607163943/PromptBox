<script setup lang="ts">
defineProps<{
  total: number
  categoryName: string
  showFullText: boolean
}>()
</script>

<template>
  <footer
    class="flex h-8 shrink-0 items-center gap-2 overflow-hidden border-t bg-background px-4 text-[11px] whitespace-nowrap text-muted-foreground"
  >
    <span>
      共 <span class="font-medium text-foreground/80 tabular-nums">{{ total }}</span> 条
    </span>
    <span class="text-border">/</span>
    <span>当前分类: <span class="text-foreground/80">{{ categoryName }}</span></span>
    <span class="text-border">/</span>
    <span>{{ showFullText ? '全文模式' : '摘要模式' }}</span>
    <span class="text-border">/</span>
    <span>Ctrl+K 搜索</span>
    <span class="text-border">/</span>
    <span>N 新建 Prompt</span>
    <span class="text-border">/</span>
    <span>Ctrl+C 复制</span>
    <span class="text-border">/</span>
    <span>Esc 关闭</span>
  </footer>
</template>
