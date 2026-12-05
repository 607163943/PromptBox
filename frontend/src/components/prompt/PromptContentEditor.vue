<script setup lang="ts">
import {
  computed,
  nextTick,
  onBeforeUnmount,
  onMounted,
  shallowRef,
  useTemplateRef,
  watch,
} from 'vue'
import { Crepe } from '@milkdown/crepe'
import { editorViewCtx } from '@milkdown/kit/core'
import { Plugin, TextSelection } from '@milkdown/kit/prose/state'
import { $prose, replaceAll } from '@milkdown/kit/utils'
import { Textarea } from '@/components/ui/textarea'
import { milkdownCodeTheme } from '@/lib/codemirror-theme'
import '@milkdown/crepe/theme/common/style.css'
import '@milkdown/crepe/theme/frame.css'
import '@/styles/milkdown-typora.css'

const props = defineProps<{
  id?: string
  placeholder?: string
  markdownPlaceholder?: string
}>()

const model = defineModel<string>({ required: true })

/* Markdown 图片只显示文本占位，避免加载远程图片，也符合“不提供图像”的设计约束 */
const imageTextOnly = $prose(
  () =>
    new Plugin({
      props: {
        nodeViews: {
          image: (node) => {
            const dom = document.createElement('span')
            const alt = typeof node.attrs.alt === 'string' ? node.attrs.alt.trim() : ''
            dom.className = 'pm-image-placeholder'
            dom.contentEditable = 'false'
            dom.title = 'Markdown 图片以文本占位显示'
            dom.textContent = alt ? `[图像：${alt}]` : '[图像]'
            return { dom }
          },
        },
      },
    }),
)

const modes = [
  { value: 'txt', label: 'TXT', title: '纯文本模式' },
  { value: 'md', label: 'Markdown', title: 'Markdown 渲染模式' },
] as const

type EditorMode = (typeof modes)[number]['value']

const mode = shallowRef<EditorMode>('txt')
const editorError = shallowRef<string | null>(null)

const txtPane = useTemplateRef<HTMLDivElement>('txtPane')
const mdPane = useTemplateRef<HTMLDivElement>('mdPane')

const crepe = shallowRef<Crepe | null>(null)

let creating: Promise<void> | null = null
let disposed = false
let switching = false
let syncing = false
let editorDirty = false
/** 最后一次写入编辑器的原文（用于判断纯文本模式下是否改过内容） */
let lastRawSynced = ''
/** 编辑器当前序列化出的 Markdown（用于忽略 replaceAll 造成的规范化回写） */
let lastEditorMarkdown = ''
let focusAtEndOnShow = false
let hasFocusedEditor = false

const contentHint = computed(() => (mode.value === 'txt' ? '(Markdown 原文)' : '(Markdown 渲染)'))

function getTextarea(): HTMLTextAreaElement | null {
  return txtPane.value?.querySelector('textarea') ?? null
}

function getScrollElement(target: EditorMode): HTMLElement | null {
  return target === 'txt' ? getTextarea() : mdPane.value
}

function getScrollRatio(target: EditorMode) {
  const element = getScrollElement(target)
  if (!element) return 0

  const max = element.scrollHeight - element.clientHeight
  return max > 0 ? element.scrollTop / max : 0
}

function applyScrollRatio(target: EditorMode, ratio: number) {
  const element = getScrollElement(target)
  if (!element) return

  const max = element.scrollHeight - element.clientHeight
  element.scrollTop = max > 0 ? ratio * max : 0
}

function focusTextarea(atEnd: boolean) {
  const textarea = getTextarea()
  if (!textarea) return

  textarea.focus()
  if (atEnd) {
    const end = textarea.value.length
    textarea.setSelectionRange(end, end)
  }
}

function focusMilkdown(atEnd = false) {
  const editor = crepe.value
  if (!editor) return

  editor.editor.action((ctx) => {
    const view = ctx.get(editorViewCtx)
    view.focus()
    hasFocusedEditor = true
    if (!atEnd) return

    const selection = TextSelection.atEnd(view.state.doc)
    view.dispatch(view.state.tr.setSelection(selection))
  })
}

function handleMdPaneClick(event: MouseEvent) {
  const target = event.target
  if (target instanceof Element && target.closest('.ProseMirror')) return
  focusMilkdown()
}

function commitEditorMarkdown() {
  const editor = crepe.value
  if (!editor || !editorDirty) return

  const markdown = editor.getMarkdown()
  lastEditorMarkdown = markdown
  lastRawSynced = markdown
  editorDirty = false
  if (markdown !== model.value) model.value = markdown
}

function syncEditorFromModel() {
  const editor = crepe.value
  if (!editor || model.value === lastRawSynced) return

  syncing = true
  try {
    editor.editor.action(replaceAll(model.value))
  } finally {
    syncing = false
  }

  lastRawSynced = model.value
  lastEditorMarkdown = editor.getMarkdown()
  editorDirty = false
  focusAtEndOnShow = true
}

async function switchMode(next: EditorMode) {
  if (next === mode.value || switching) return
  switching = true

  try {
    const previous = mode.value
    const scrollRatio = getScrollRatio(previous)
    let caretToEnd = false

    if (next === 'md') {
      if (creating) await creating
      syncEditorFromModel()
      caretToEnd = focusAtEndOnShow || !hasFocusedEditor
      focusAtEndOnShow = false
    } else {
      caretToEnd = editorDirty
      commitEditorMarkdown()
    }

    mode.value = next
    await nextTick()

    /* 先聚焦（textarea 会滚到光标），再恢复切换前的滚动位置 */
    if (next === 'md') focusMilkdown(caretToEnd)
    else focusTextarea(caretToEnd)
    requestAnimationFrame(() => applyScrollRatio(next, scrollRatio))
  } finally {
    switching = false
  }
}

async function createMilkdown() {
  await nextTick()

  const root = mdPane.value
  if (!root || disposed) return

  const initialValue = model.value
  const editor = new Crepe({
    root,
    defaultValue: initialValue,
    features: {
      [Crepe.Feature.Toolbar]: false,
      [Crepe.Feature.BlockEdit]: false,
      [Crepe.Feature.LinkTooltip]: false,
      [Crepe.Feature.ImageBlock]: false,
      [Crepe.Feature.Latex]: false,
      [Crepe.Feature.TopBar]: false,
      [Crepe.Feature.AI]: false,
    },
    featureConfigs: {
      [Crepe.Feature.CodeMirror]: {
        theme: milkdownCodeTheme,
      },
      [Crepe.Feature.Placeholder]: {
        text: props.markdownPlaceholder ?? props.placeholder ?? '',
        mode: 'doc',
      },
    },
  })

  editor.editor.use(imageTextOnly)

  try {
    await editor.create()

    if (disposed) {
      await editor.destroy()
      return
    }

    const viewDom = root.querySelector('.ProseMirror')
    viewDom?.setAttribute('aria-label', 'Prompt 正文，Markdown 渲染模式')
    viewDom?.setAttribute('spellcheck', 'false')

    editor.on((listener) => {
      listener.markdownUpdated((_ctx, markdown) => {
        /* 编辑器初始化与 replaceAll 都会触发规范化事件；只接受 Markdown 模式下真正的内容变化 */
        if (syncing || mode.value !== 'md') return
        if (markdown === lastEditorMarkdown) return

        lastEditorMarkdown = markdown
        lastRawSynced = markdown
        editorDirty = true
        if (markdown !== model.value) model.value = markdown
      })
    })

    crepe.value = editor
    lastRawSynced = initialValue
    lastEditorMarkdown = editor.getMarkdown()

    /* 初始化期间外部若重置了 content，需要把最新原文灌回编辑器 */
    if (model.value !== initialValue) syncEditorFromModel()
  } catch (error) {
    console.error('Failed to initialize the Milkdown editor', error)
    editorError.value = 'Markdown 编辑器加载失败'
    await editor.destroy().catch(() => undefined)
  }
}

/* 弹窗内切换编辑目标（另存为 / 重新打开）时，外部会重置 content；
   Markdown 模式需要把新的 Markdown 灌回编辑器。编辑器自身的回写通过
   lastEditorMarkdown 识别并跳过。 */
watch(model, (value) => {
  const editor = crepe.value
  if (mode.value !== 'md' || !editor) return
  if (value === lastEditorMarkdown || value === lastRawSynced) return

  syncing = true
  try {
    editor.editor.action(replaceAll(value))
  } finally {
    syncing = false
  }

  lastRawSynced = value
  lastEditorMarkdown = editor.getMarkdown()
  editorDirty = false
  focusAtEndOnShow = true
})

onMounted(() => {
  creating = createMilkdown()
})

onBeforeUnmount(() => {
  disposed = true
  const editor = crepe.value
  crepe.value = null
  if (editor) void editor.destroy()
})
</script>

<template>
  <div class="flex min-h-0 flex-1 flex-col">
    <div class="flex h-5 shrink-0 items-center justify-between gap-3 text-[11px]">
      <div class="flex min-w-0 items-baseline gap-1.5">
        <span class="font-medium text-foreground/75">内容</span>
        <span class="truncate text-muted-foreground">{{ contentHint }}</span>
      </div>

      <div
        role="group"
        aria-label="编辑模式"
        class="flex shrink-0 items-center rounded-[5px] border border-border/70 bg-secondary/70 p-px"
      >
        <button
          v-for="option in modes"
          :key="option.value"
          type="button"
          :title="option.title"
          :aria-pressed="mode === option.value"
          class="flex h-4 items-center justify-center rounded-[3px] px-1.5 text-[10px] leading-none font-medium transition-colors duration-150 outline-none select-none hover:text-foreground focus-visible:ring-2 focus-visible:ring-ring/40 motion-reduce:transition-none"
          :class="
            mode === option.value
              ? 'bg-card text-foreground shadow-sm ring-1 ring-border/70'
              : 'text-muted-foreground'
          "
          @click="switchMode(option.value)"
        >
          {{ option.label }}
        </button>
      </div>
    </div>

    <div
      class="mt-1.5 flex min-h-0 flex-1 flex-col overflow-hidden rounded-lg border border-input bg-background shadow-none dark:bg-input/30"
    >
      <div class="relative min-h-0 flex-1">
        <div
          ref="txtPane"
          class="absolute inset-0 transition-opacity duration-150 ease-out motion-reduce:transition-none"
          :class="mode === 'txt' ? 'opacity-100' : 'pointer-events-none opacity-0'"
          :inert="mode !== 'txt'"
          :aria-hidden="mode !== 'txt' ? 'true' : undefined"
        >
          <Textarea
            :id="id"
            v-model="model"
            spellcheck="false"
            :placeholder="placeholder"
            aria-label="Prompt 正文，纯文本模式"
            class="h-full min-h-0 w-full resize-none field-sizing-fixed scrollbar-gutter-stable rounded-none border-0 bg-transparent px-3 py-2.5 text-[13px] leading-6 shadow-none focus-visible:border-0 focus-visible:ring-0 focus-visible:outline-none md:text-[13px] dark:bg-transparent"
          />
        </div>

        <div
          ref="mdPane"
          class="prompt-milkdown absolute inset-0 overflow-y-auto px-3 py-2.5 transition-opacity duration-150 ease-out motion-reduce:transition-none"
          :class="mode === 'md' ? 'opacity-100' : 'pointer-events-none opacity-0'"
          :inert="mode !== 'md'"
          :aria-hidden="mode !== 'md' ? 'true' : undefined"
          @click="handleMdPaneClick"
        />

        <div
          v-if="editorError && mode === 'md'"
          class="pointer-events-none absolute inset-0 flex items-center justify-center px-4 text-center text-[12px] text-muted-foreground"
        >
          {{ editorError }}
        </div>
      </div>
    </div>
  </div>
</template>
