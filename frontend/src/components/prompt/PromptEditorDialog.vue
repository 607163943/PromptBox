<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { Check, Copy, X } from '@lucide/vue'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Kbd } from '@/components/ui/kbd'
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '@/components/ui/select'
import PromptContentEditor from '@/components/prompt/PromptContentEditor.vue'
import TagSelector from '@/components/tag/TagSelector.vue'
import type { Category } from '@/data/category'
import type { PromptListItem } from '@/data/prompt'
import type { Tag, TagColor, TagPatch } from '@/data/tag'
import { copyTextAsync } from '@/util/clipboard'
import type { PromptDraft } from './types'

const props = defineProps<{
  open: boolean
  /** 编辑目标；null 表示新建 */
  prompt: PromptListItem | null
  categories: Category[]
  tags: Tag[]
  /** 异步创建标签：后端返回真实 id 后才能选中 */
  createTag: (name: string, color: TagColor) => Promise<Tag | null>
}>()

const emit = defineEmits<{
  (e: 'update:open', value: boolean): void
  (e: 'save', draft: PromptDraft): void
  (e: 'save-as', draft: PromptDraft): void
  (e: 'update-tag', tagId: string, patch: TagPatch): void
  (e: 'delete-tag', tagId: string): void
  (e: 'reorder-tags', tagIds: string[]): void
}>()

const title = ref('')
const categoryId = ref('')
const content = ref('')
const tagIds = ref<string[]>([])
const baseline = ref<PromptDraft>({
  title: '',
  categoryId: '',
  tagIds: [],
  content: '',
})

/* 复制反馈与关闭拦截状态 */
const copied = ref(false)
const copiedContent = ref(false)
const confirmOpen = ref(false)
let copiedTimer: number | undefined

const isEditing = computed(() => props.prompt !== null)

const defaultCategoryId = computed(() => {
  const uncategorized = props.categories.find((category) => category.id === 'uncategorized')
  return uncategorized?.id ?? props.categories[0]?.id ?? ''
})

const contentChanged = computed(() => content.value !== baseline.value.content)
const isDirty = computed(
  () =>
    title.value !== baseline.value.title ||
    categoryId.value !== baseline.value.categoryId ||
    content.value !== baseline.value.content ||
    tagIds.value.join('|') !== baseline.value.tagIds.join('|'),
)

/* 与 frontend 规则一致：只有正文有改动且未复制过时，关闭才拦截保存 */
const needsCloseConfirm = computed(
  () => contentChanged.value && !copiedContent.value && content.value.trim().length > 0,
)

const canSave = computed(() => title.value.trim().length > 0 && content.value.trim().length > 0)
const canSaveAs = computed(() => isEditing.value && canSave.value)
const lineCount = computed(() => (content.value ? content.value.split('\n').length : 0))
const charCount = computed(() => content.value.length)

function resetDraft() {
  const source: PromptDraft = props.prompt
    ? {
        title: props.prompt.title,
        categoryId: props.prompt.categoryId,
        tagIds: [...props.prompt.tagIds],
        content: props.prompt.content,
      }
    : { title: '', categoryId: defaultCategoryId.value, tagIds: [], content: '' }

  title.value = source.title
  categoryId.value = source.categoryId
  content.value = source.content
  tagIds.value = [...source.tagIds]
  baseline.value = { ...source, tagIds: [...source.tagIds] }
  copied.value = false
  copiedContent.value = false
  confirmOpen.value = false
  window.clearTimeout(copiedTimer)
  copiedTimer = undefined
}

watch(
  () => props.open,
  (open) => {
    if (open) resetDraft()
    else confirmOpen.value = false
  },
  { immediate: true },
)

/* 保存 / 另存为关闭弹窗后父级会切换编辑目标；若打开期间目标变化，按新条目重置草稿 */
watch(
  () => props.prompt?.id,
  () => {
    if (props.open) resetDraft()
  },
)

/* 正文再次改动后，之前的复制不再算作「已复制当前正文」 */
watch(content, () => {
  copied.value = false
  copiedContent.value = false
})

function buildDraft(): PromptDraft {
  return {
    title: title.value.trim(),
    categoryId: categoryId.value,
    tagIds: [...tagIds.value],
    content: content.value,
  }
}

/* 删除标签是全局操作：除了通知父级，还要把草稿与基线中的关联一并移除 */
function handleDeleteTag(tagId: string) {
  tagIds.value = tagIds.value.filter((id) => id !== tagId)
  baseline.value = {
    ...baseline.value,
    tagIds: baseline.value.tagIds.filter((id) => id !== tagId),
  }
  emit('delete-tag', tagId)
}

/* 保存 / 另存为按钮自动复制正文后关闭；Ctrl+Shift+C / Ctrl+Alt+S 分别复用这两条流程 */
function save() {
  if (!canSave.value) return
  copyContent()
  emit('save', buildDraft())
  closeEditor()
}

/* Ctrl+S：只保存并关闭，不复制正文 */
function saveOnly() {
  if (!canSave.value) return
  emit('save', buildDraft())
  closeEditor()
}

function saveAs() {
  if (!canSaveAs.value) return
  copyContent()
  emit('save-as', buildDraft())
  closeEditor()
}

/* Ctrl+Shift+S：只另存为并关闭，不复制正文 */
function saveAsOnly() {
  if (!canSaveAs.value) return
  emit('save-as', buildDraft())
  closeEditor()
}

function copyContent() {
  if (!content.value) return
  /* 临时节点挂在弹窗内，避免焦点陷阱把焦点抢回；失败时工具函数会回退 Clipboard API */
  void copyTextAsync(content.value, document.querySelector('[data-slot="dialog-content"]'))
  copied.value = true
  copiedContent.value = true
  window.clearTimeout(copiedTimer)
  copiedTimer = window.setTimeout(() => {
    copied.value = false
  }, 1600)
}

function copyAndClose() {
  if (!content.value) return
  copyContent()
  copiedContent.value = true
  emit('update:open', false)
}

function closeEditor() {
  confirmOpen.value = false
  emit('update:open', false)
}

function requestClose() {
  if (confirmOpen.value) return
  if (needsCloseConfirm.value) {
    confirmOpen.value = true
    return
  }
  emit('update:open', false)
}

function discardAndClose() {
  confirmOpen.value = false
  emit('update:open', false)
}

function handleDialogOpenChange(value: boolean) {
  if (!value) requestClose()
}

function handleEditorKeydown(event: KeyboardEvent) {
  if (!props.open || confirmOpen.value) return
  if (!(event.ctrlKey || event.metaKey)) return

  const key = event.key.toLowerCase()

  if (key === 's') {
    if (event.altKey) {
      if (event.shiftKey) return
      event.preventDefault()
      saveAs()
      return
    }
    event.preventDefault()
    if (event.shiftKey) saveAsOnly()
    else saveOnly()
    return
  }

  if (key === 'c' && event.shiftKey && !event.altKey) {
    event.preventDefault()
    save()
  }
}

watch(
  () => props.open,
  (open) => {
    window.removeEventListener('keydown', handleEditorKeydown)
    if (open) window.addEventListener('keydown', handleEditorKeydown)
  },
  { immediate: true },
)

/* 打开时编辑态聚焦正文、新建态聚焦标题，而不是弹窗右上角的关闭按钮 */
function handleOpenAutoFocus(event: Event) {
  event.preventDefault()
  nextTick(() => {
    const target = isEditing.value
      ? document.getElementById('prompt-editor-content')
      : document.getElementById('prompt-editor-title')

    if (target instanceof HTMLTextAreaElement) {
      target.focus()
      const end = target.value.length
      target.setSelectionRange(end, end)
      return
    }
    if (target instanceof HTMLElement) target.focus()
  })
}

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleEditorKeydown)
  window.clearTimeout(copiedTimer)
})
</script>

<template>
  <Dialog :open="open" @update:open="handleDialogOpenChange">
    <DialogContent
      :show-close-button="false"
      class="grid h-[min(680px,calc(100vh-5rem))] w-[calc(100%-4rem)] grid-rows-[auto_minmax(0,1fr)_auto] gap-0 overflow-hidden rounded-xl p-0 shadow-xl sm:max-w-[920px]"
      @open-auto-focus="handleOpenAutoFocus"
      @close-auto-focus.prevent
      @escape-key-down.prevent="requestClose"
      @pointer-down-outside.prevent="requestClose"
    >
      <div class="border-b px-6 pt-4 pb-4">
        <div class="flex items-center justify-between gap-4">
          <DialogTitle class="text-[15px] leading-none font-semibold">
            {{ isEditing ? '编辑 Prompt' : '新建 Prompt' }}
          </DialogTitle>
          <Button
            variant="ghost"
            size="icon-sm"
            class="size-7 text-muted-foreground hover:text-foreground"
            title="关闭"
            aria-label="关闭"
            @click="requestClose"
          >
            <X class="size-4" />
          </Button>
        </div>
        <DialogDescription class="sr-only">
          填写 Prompt 的标题、分类、标签与 Markdown 正文。
        </DialogDescription>

        <div class="mt-3.5 flex items-center gap-3">
          <label for="prompt-editor-title" class="w-8 shrink-0 text-xs text-muted-foreground">
            标题
          </label>
          <Input
            id="prompt-editor-title"
            v-model="title"
            name="prompt-title"
            maxlength="100"
            placeholder="输入 Prompt 标题"
            class="h-8 flex-1 text-[13px] shadow-none focus-visible:border-input focus-visible:ring-0 focus-visible:outline-none md:text-[13px]"
          />
        </div>

        <div class="mt-2.5 flex items-start gap-3">
          <div class="flex min-w-0 flex-1 items-center gap-3">
            <span class="w-8 shrink-0 text-xs text-muted-foreground">分类</span>
            <Select v-model="categoryId">
              <SelectTrigger
                size="sm"
                class="h-8 min-w-0 flex-1 text-[13px] shadow-none focus-visible:border-ring focus-visible:ring-2 focus-visible:ring-ring/20"
                aria-label="分类"
              >
                <SelectValue placeholder="选择分类" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem
                  v-for="category in categories"
                  :key="category.id"
                  :value="category.id"
                  class="text-[13px]"
                >
                  {{ category.name }}
                </SelectItem>
              </SelectContent>
            </Select>
          </div>

          <!-- 标签区固定最大宽度，多标签在框内换行；分类选择框吃掉剩余宽度 -->
          <div class="flex min-w-0 basis-[32rem] items-start gap-3">
            <span class="w-8 shrink-0 text-xs leading-8 text-muted-foreground">标签</span>
            <TagSelector
              v-model="tagIds"
              :tags="tags"
              :create-tag="createTag"
              @update-tag="(tagId, patch) => emit('update-tag', tagId, patch)"
              @delete-tag="handleDeleteTag"
              @reorder-tags="emit('reorder-tags', $event)"
            />
          </div>
        </div>
      </div>

      <div class="flex min-h-0 flex-col px-6 pt-3 pb-2">
        <PromptContentEditor
          id="prompt-editor-content"
          v-model="content"
          placeholder="输入 Prompt 正文，支持 Markdown 原文"
          markdown-placeholder="输入 Prompt 正文，支持 Markdown 渲染"
        />
        <div class="mt-2 flex items-center justify-between text-[11px] text-muted-foreground">
          <span class="tabular-nums">{{ lineCount }} 行, {{ charCount }} 字</span>
          <span v-if="isDirty" class="flex items-center gap-1 text-warning">
            <span aria-hidden="true">*</span>
            未保存修改
          </span>
        </div>
      </div>

      <div class="border-t px-6 pt-3 pb-3">
        <div class="flex items-center gap-2">
          <Button size="sm" class="h-8 px-3 text-xs" :disabled="!canSave" @click="save">
            保存
          </Button>
          <Button
            variant="outline"
            size="sm"
            class="h-8 px-3 text-xs"
            :disabled="!canSaveAs"
            @click="saveAs"
          >
            另存为
          </Button>
          <Button
            variant="outline"
            size="sm"
            class="h-8 px-3 text-xs"
            :disabled="!content"
            @click="copyContent"
          >
            <Check v-if="copied" class="size-3.5" />
            <Copy v-else class="size-3.5" />
            {{ copied ? '已复制' : '复制' }}
          </Button>
          <Button
            variant="outline"
            size="sm"
            class="h-8 px-3 text-xs"
            :disabled="!content"
            @click="copyAndClose"
          >
            复制并关闭
          </Button>

          <Button
            variant="ghost"
            size="sm"
            class="ml-auto h-8 gap-1.5 px-2.5 text-xs font-normal text-muted-foreground hover:text-foreground"
            @click="requestClose"
          >
            关闭
            <Kbd
              class="h-4.5 min-w-0 border border-border/70 bg-transparent px-1 text-[10px] text-muted-foreground"
            >
              Esc
            </Kbd>
          </Button>
        </div>

        <div
          class="mt-2 flex flex-wrap items-center gap-x-5 gap-y-1 text-[11px] text-muted-foreground"
        >
          <span>Ctrl+S 保存</span>
          <span>Ctrl+Shift+S 另存为</span>
          <span>Ctrl+Shift+C 保存并复制</span>
          <span>Ctrl+Alt+S 另存为并复制</span>
        </div>
      </div>
    </DialogContent>
  </Dialog>

  <Dialog v-model:open="confirmOpen">
    <DialogContent class="sm:max-w-sm" :show-close-button="false">
      <DialogHeader>
        <DialogTitle class="text-base">
          保存对「{{ title.trim() || '未命名 Prompt' }}」的修改？
        </DialogTitle>
        <DialogDescription class="text-[13px]">
          正文有未保存的修改，关闭后将会丢失。
        </DialogDescription>
      </DialogHeader>

      <DialogFooter>
        <Button variant="outline" size="sm" @click="confirmOpen = false">取消</Button>
        <Button variant="outline" size="sm" @click="discardAndClose">不保存</Button>
        <Button size="sm" :disabled="!canSave" @click="save">保存</Button>
      </DialogFooter>
    </DialogContent>
  </Dialog>
</template>
