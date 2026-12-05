<script setup lang="ts">
import type { ComponentPublicInstance } from 'vue'
import { Ellipsis, Keyboard, Plus } from '@lucide/vue'
import { computed, nextTick, ref, watch } from 'vue'
import { Button } from '@/components/ui/button'
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu'
import { Kbd } from '@/components/ui/kbd'
import { Separator } from '@/components/ui/separator'
import type { CategoryWithCount } from './types'

const props = defineProps<{
  categories: CategoryWithCount[]
  selectedId: string
}>()

const emit = defineEmits<{
  (e: 'select', id: string): void
  (e: 'create-category', name: string): void
  (e: 'rename-category', id: string, name: string): void
  (e: 'delete-category', category: CategoryWithCount): void
  (e: 'menu-open-change', open: boolean): void
  (e: 'editing-change', editing: boolean): void
}>()

const shortcuts = [
  { key: 'Ctrl+K', label: '搜索' },
  { key: 'N', label: '新建 Prompt' },
  { key: 'Ctrl+C', label: '复制选中卡片' },
]

function hasMenu(category: CategoryWithCount) {
  return category.id !== 'all' && !category.isSystem
}

/* 新建分类：按钮原地切换为输入框，回车或失焦提交，Esc 取消 */
const creatingCategory = ref(false)
const newCategoryName = ref('')
const newCategoryInputRef = ref<HTMLInputElement | null>(null)

async function startCreateCategory() {
  if (creatingCategory.value) return
  newCategoryName.value = ''
  creatingCategory.value = true
  await nextTick()
  newCategoryInputRef.value?.focus()
}

function cancelCreateCategory() {
  creatingCategory.value = false
  newCategoryName.value = ''
}

function commitCreateCategory() {
  if (!creatingCategory.value) return

  const name = newCategoryName.value.trim()
  creatingCategory.value = false
  newCategoryName.value = ''
  if (!name) return
  emit('create-category', name)
}

/* 中文输入法组合输入中的回车只用于上屏，不提交 */
function handleNewCategoryEnter(event: KeyboardEvent) {
  if (event.isComposing) return
  event.preventDefault()
  commitCreateCategory()
}

function handleNewCategoryEscape(event: KeyboardEvent) {
  if (event.isComposing) return
  event.preventDefault()
  cancelCreateCategory()
}

/* 回车 / Esc 已关闭编辑后输入框卸载，失焦提交只在点击别处时发生 */
function handleNewCategoryBlur() {
  commitCreateCategory()
}

/* 重命名分类：分类行原地切换为输入框，回车或失焦提交，Esc 取消 */
const renamingId = ref<string | null>(null)
const renameDraft = ref('')
const renameInputRef = ref<HTMLInputElement | null>(null)

/* 输入框位于 v-for 内，使用函数 ref 避免被收集成数组 */
function setRenameInput(el: Element | ComponentPublicInstance | null) {
  renameInputRef.value = el instanceof HTMLInputElement ? el : null
}

async function startRename(category: CategoryWithCount) {
  renamingId.value = category.id
  renameDraft.value = category.name
  await nextTick()
  renameInputRef.value?.focus()
  renameInputRef.value?.select()
}

function cancelRename() {
  renamingId.value = null
  renameDraft.value = ''
}

function commitRename() {
  if (!renamingId.value) return

  const category = props.categories.find((item) => item.id === renamingId.value)
  const name = renameDraft.value.trim()
  const id = renamingId.value
  renamingId.value = null
  renameDraft.value = ''
  if (!category || !name || name === category.name) return
  emit('rename-category', id, name)
}

function handleRenameEnter(event: KeyboardEvent) {
  if (event.isComposing) return
  event.preventDefault()
  commitRename()
}

function handleRenameEscape(event: KeyboardEvent) {
  if (event.isComposing) return
  event.preventDefault()
  cancelRename()
}

function handleRenameBlur() {
  commitRename()
}

/* 行内编辑期间通知外部保持悬浮侧栏展开 */
const editingCategory = computed(() => creatingCategory.value || renamingId.value !== null)
watch(editingCategory, (editing) => emit('editing-change', editing), { flush: 'sync' })
</script>

<template>
  <aside class="flex h-full w-full flex-col overflow-hidden bg-sidebar">
    <div class="flex-1 overflow-y-auto px-3 py-3">
      <div class="flex h-7 items-center pl-2">
        <span class="text-[11px] font-semibold tracking-wider text-muted-foreground">分类</span>
      </div>

      <nav class="mt-1 flex flex-col gap-0.5" aria-label="分类">
        <div
          v-for="category in categories"
          :key="category.id"
          class="group flex h-8 cursor-pointer items-center rounded-md pr-0.5 transition-colors"
          :class="
            selectedId === category.id
              ? 'bg-accent text-foreground'
              : 'text-subtle-foreground hover:bg-accent'
          "
        >
          <input
            v-if="renamingId === category.id"
            :ref="setRenameInput"
            v-model="renameDraft"
            type="text"
            name="category-rename-input"
            aria-label="分类名称"
            class="ml-1.5 h-6.5 min-w-0 flex-1 rounded-md border border-input bg-background px-1.5 text-[13px] font-medium text-foreground shadow-none transition-[color,box-shadow,border-color] outline-none focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20 dark:bg-input/30"
            @keydown.enter="handleRenameEnter"
            @keydown.esc="handleRenameEscape"
            @blur="handleRenameBlur"
          />

          <button
            v-else
            type="button"
            class="flex h-full min-w-0 flex-1 items-center gap-1.5 pl-2.5 text-left"
            :aria-current="selectedId === category.id ? 'page' : undefined"
            @click="emit('select', category.id)"
          >
            <span class="truncate text-[13px] font-medium">{{ category.name }}</span>
            <span v-if="category.isSystem" class="shrink-0 text-[10px] font-normal opacity-60">
              (系统)
            </span>
          </button>

          <DropdownMenu
            v-if="hasMenu(category) && renamingId !== category.id"
            @update:open="emit('menu-open-change', $event)"
          >
            <DropdownMenuTrigger as-child>
              <Button
                variant="ghost"
                size="icon-xs"
                class="h-7 w-9 shrink-0 opacity-0 pointer-events-none hover:bg-foreground/5 group-hover:pointer-events-auto group-hover:opacity-100 focus-visible:pointer-events-auto focus-visible:opacity-100 data-[state=open]:pointer-events-auto data-[state=open]:opacity-100"
                :title="`${category.name} 分类菜单`"
                :aria-label="`${category.name} 分类菜单`"
              >
                <Ellipsis class="size-4" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="start">
              <DropdownMenuItem @select="startRename(category)">重命名</DropdownMenuItem>
              <DropdownMenuItem variant="destructive" @select="emit('delete-category', category)">
                删除分类
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
          <span v-else class="h-7 w-9 shrink-0" aria-hidden="true" />
        </div>
      </nav>

      <input
        v-if="creatingCategory"
        ref="newCategoryInputRef"
        v-model="newCategoryName"
        type="text"
        name="new-category-name"
        aria-label="新分类名称"
        placeholder="分类名称"
        class="mt-1.5 h-8 w-full min-w-0 rounded-md border border-input bg-background px-2.5 text-[13px] text-foreground shadow-none transition-[color,box-shadow,border-color] outline-none placeholder:text-muted-foreground focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20 dark:bg-input/30"
        @keydown.enter="handleNewCategoryEnter"
        @keydown.esc="handleNewCategoryEscape"
        @blur="handleNewCategoryBlur"
      />

      <Button
        v-else
        variant="ghost"
        class="mt-1.5 h-8 w-full justify-start gap-1.5 border border-dashed border-border/80 px-2.5 text-xs font-normal text-muted-foreground hover:border-primary/40 hover:bg-primary/5 hover:text-foreground"
        @click="startCreateCategory"
      >
        <Plus />
        新建分类
      </Button>

      <Separator class="my-4" />

      <div class="flex h-7 items-center gap-1.5 px-2">
        <Keyboard class="size-3.5 text-muted-foreground" />
        <span class="text-[11px] font-semibold tracking-wider text-muted-foreground">快捷键</span>
      </div>
      <dl class="mt-1 flex flex-col gap-0.5 px-2">
        <div v-for="item in shortcuts" :key="item.label" class="flex h-7 items-center">
          <dt>
            <Kbd class="min-w-6 justify-center">{{ item.key }}</Kbd>
          </dt>
          <dd class="ml-2.5 text-xs text-muted-foreground">{{ item.label }}</dd>
        </div>
      </dl>
    </div>
  </aside>
</template>
