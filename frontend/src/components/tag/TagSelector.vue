<script setup lang="ts">
import type { AcceptableValue, FocusOutsideEvent, PointerDownOutsideEvent } from 'reka-ui'
import type { Tag, TagColor, TagPatch } from '@/data/tag'
import { Check, Ellipsis, GripVertical, Trash2 } from '@lucide/vue'
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { VueDraggable } from 'vue-draggable-plus'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Popover, PopoverAnchor, PopoverContent, PopoverTrigger } from '@/components/ui/popover'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import { Separator } from '@/components/ui/separator'
import { TAG_COLORS, TAG_COLOR_ORDER } from './colors'
import TagBadge from './TagBadge.vue'

const props = defineProps<{
  /** 已选标签 id，与 PromptDraft.tagIds 对应 */
  modelValue: string[]
  tags: Tag[]
  /** 异步创建标签：等待后端返回真实 id 后再选中 */
  createTag: (name: string, color: TagColor) => Promise<Tag | null>
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: string[]): void
  (e: 'update-tag', tagId: string, patch: TagPatch): void
  (e: 'delete-tag', tagId: string): void
  (e: 'reorder-tags', tagIds: string[]): void
}>()

/* 选择器面板：搜索 / 创建输入、浮层开合与标签菜单状态 */
const selectorOpen = ref(false)
const query = ref('')
/** 待创建标签的随机颜色，与「创建」预览同步 */
const createColor = ref<TagColor>('default')
const menuTagId = ref<string | null>(null)
const renameDraft = ref('')
const listRef = ref<HTMLElement | null>(null)
const fieldRef = ref<HTMLElement | null>(null)
const queryInputRef = ref<HTMLInputElement | null>(null)

const selectedTags = computed(() =>
  props.modelValue
    .map((id) => props.tags.find((tag) => tag.id === id))
    .filter((tag): tag is Tag => tag !== undefined),
)

const keyword = computed(() => query.value.trim().toLowerCase())

const filteredTags = computed(() =>
  keyword.value
    ? props.tags.filter((tag) => tag.name.toLowerCase().includes(keyword.value))
    : props.tags,
)

const menuTag = computed(() => props.tags.find((tag) => tag.id === menuTagId.value) ?? null)

/* 输入文字没有同名标签时，列表底部出现「创建」项 */
const canCreate = computed(
  () =>
    keyword.value.length > 0 && !props.tags.some((tag) => tag.name.toLowerCase() === keyword.value),
)

/* 拖拽排序：无筛选时直接重排全局顺序；筛选时把可见项的先后写回它们占用的原位置 */
const draggableTags = computed<Tag[]>({
  get: () => filteredTags.value,
  set: (value) => {
    if (!keyword.value) {
      emit(
        'reorder-tags',
        value.map((tag) => tag.id),
      )
      return
    }

    const visibleIds = new Set(filteredTags.value.map((tag) => tag.id))
    let visibleIndex = 0
    const next = props.tags.map((tag) =>
      visibleIds.has(tag.id) ? (value[visibleIndex++] ?? tag) : tag,
    )
    emit(
      'reorder-tags',
      next.map((tag) => tag.id),
    )
  },
})

/*
 * 拖拽悬浮层限制在标签列表可视区域内：
 * 按「指针按下点 + 位移」实时计算悬浮项位置并夹取到列表范围，鼠标可以离开列表，
 * 悬浮项贴边停靠；回到列表后重新按抓取偏移跟手（不累积偏移）。
 * 悬浮项被夹取后，项内抓取点会与真实指针分离：此时把抓取点位置作为一次额外
 * pointermove 派发出去，让 Sortable 的落点计算跟随悬浮项在区域内的位置，继续触发换位。
 */
let ghostOrigin = { top: 0, left: 0 }
let pointerOrigin = { x: 0, y: 0 }
let dispatchingMappedMove = false

function handleDragPointerDown(event: PointerEvent) {
  pointerOrigin = { x: event.clientX, y: event.clientY }
}

/* 注册在 Sortable 的 pointermove 监听之后，每次都在其更新 transform 后按指针位置重新定位 */
function clampDragGhost(event: PointerEvent) {
  const ghost = document.querySelector<HTMLElement>('.tag-drag-overlay')
  const list = listRef.value
  if (!ghost || !list) return
  const bounds = list.getBoundingClientRect()
  const top = Math.min(
    Math.max(ghostOrigin.top + (event.clientY - pointerOrigin.y), bounds.top),
    bounds.bottom - ghost.offsetHeight,
  )
  const left = Math.min(
    Math.max(ghostOrigin.left + (event.clientX - pointerOrigin.x), bounds.left),
    bounds.right - ghost.offsetWidth,
  )
  ghost.style.transform = `translate(${left - ghostOrigin.left}px, ${top - ghostOrigin.top}px)`

  /* 派发中的合成事件不再二次映射，避免递归 */
  if (dispatchingMappedMove) return
  /* 悬浮项未被夹取时，抓取点就等于真实指针位置，无需补充事件 */
  const hotX = left + (pointerOrigin.x - ghostOrigin.left)
  const hotY = top + (pointerOrigin.y - ghostOrigin.top)
  if (Math.abs(hotX - event.clientX) < 0.1 && Math.abs(hotY - event.clientY) < 0.1) return

  dispatchingMappedMove = true
  try {
    document.dispatchEvent(
      new PointerEvent('pointermove', {
        bubbles: true,
        cancelable: true,
        view: window,
        button: 0,
        buttons: 1,
        clientX: hotX,
        clientY: hotY,
        pointerId: 1,
        pointerType: 'mouse',
        isPrimary: true,
      }),
    )
  } finally {
    dispatchingMappedMove = false
  }
}

function handleDragStart() {
  menuTagId.value = null
  const ghost = document.querySelector<HTMLElement>('.tag-drag-overlay')
  const top = ghost ? parseFloat(ghost.style.top) : Number.NaN
  const left = ghost ? parseFloat(ghost.style.left) : Number.NaN
  /* 读不到悬浮层基准位置时不做限制，保持 Sortable 默认行为 */
  if (!Number.isFinite(top) || !Number.isFinite(left)) return
  ghostOrigin = { top, left }
  document.addEventListener('pointermove', clampDragGhost)
}

function handleDragEnd() {
  document.removeEventListener('pointermove', clampDragGhost)
}

onBeforeUnmount(() => document.removeEventListener('pointermove', clampDragGhost))

watch(selectorOpen, (open) => {
  if (open) return
  menuTagId.value = null
  query.value = ''
})

/* 搜索词变化后，原本展开的标签菜单可能已不可见，直接收起 */
watch(query, () => {
  menuTagId.value = null
})

/* 改名 / 删除导致菜单对应的标签离开筛选结果时，一并收起菜单 */
watch(filteredTags, (tags) => {
  if (menuTagId.value && !tags.some((tag) => tag.id === menuTagId.value)) {
    menuTagId.value = null
  }
})

/* 「创建」项出现时先定下随机颜色，同一段输入过程中保持不变 */
watch(canCreate, (can) => {
  if (can) createColor.value = randomTagColor()
})

function isSelected(tagId: string) {
  return props.modelValue.includes(tagId)
}

function toggleTag(tagId: string) {
  emit(
    'update:modelValue',
    isSelected(tagId)
      ? props.modelValue.filter((id) => id !== tagId)
      : [...props.modelValue, tagId],
  )
}

/* 从匹配列表中选取后清空输入并回到输入框，便于连续选择 */
function selectTagFromList(tagId: string) {
  toggleTag(tagId)
  query.value = ''
  void focusQueryInput()
}

/* 新建或选中的标签可能位于列表可视区之外，滚动到该行 */
async function scrollToTag(tagId: string) {
  await nextTick()
  const row = listRef.value?.querySelector<HTMLElement>(`[data-tag-id="${tagId}"]`)
  row?.scrollIntoView({ block: 'nearest' })
}

/* 新建标签从十色中随机取色，避免全部落到默认灰 */
function randomTagColor(): TagColor {
  const index = Math.floor(Math.random() * TAG_COLOR_ORDER.length)
  return TAG_COLOR_ORDER[index] ?? 'default'
}

const creating = ref(false)

async function createTagFromQuery() {
  const name = query.value.trim()
  if (!name || creating.value) return

  /* 已有同名标签（忽略大小写）时直接选中，避免重复创建 */
  const existing = props.tags.find((tag) => tag.name.toLowerCase() === name.toLowerCase())
  if (existing) {
    if (!isSelected(existing.id)) toggleTag(existing.id)
    query.value = ''
    void scrollToTag(existing.id)
    void focusQueryInput()
    return
  }

  creating.value = true
  try {
    const tag = await props.createTag(name, createColor.value)
    if (!tag) return

    if (!isSelected(tag.id)) {
      emit('update:modelValue', [...props.modelValue, tag.id])
    }
    query.value = ''
    void scrollToTag(tag.id)
    void focusQueryInput()
  } finally {
    creating.value = false
  }
}

function handleQueryEnter(event: KeyboardEvent) {
  /* 中文输入法组合输入中的回车只用于上屏，不创建标签 */
  if (event.isComposing) return
  event.preventDefault()
  void createTagFromQuery()
}

function handleMenuOpenChange(tag: Tag, open: boolean) {
  if (open) {
    menuTagId.value = tag.id
    renameDraft.value = tag.name
    return
  }
  if (menuTagId.value === tag.id) menuTagId.value = null
}

function selectRenameText(event: FocusEvent) {
  const target = event.target
  if (target instanceof HTMLInputElement) target.select()
}

/* 改名在回车或失焦时提交，立即同步到所有 Prompt */
function commitRename() {
  const tag = menuTag.value
  if (!tag) return
  const name = renameDraft.value.trim()
  if (!name || name === tag.name) {
    renameDraft.value = tag.name
    return
  }
  renameDraft.value = name
  emit('update-tag', tag.id, { name })
}

function handleRenameEnter(event: KeyboardEvent) {
  if (event.isComposing) return
  event.preventDefault()
  commitRename()
}

function setTagColor(value: AcceptableValue) {
  const tag = menuTag.value
  if (!tag || typeof value !== 'string' || value === tag.color) return
  emit('update-tag', tag.id, { color: value as TagColor })
}

/* 操作完成后焦点回到行内输入框，并保持下拉列表展开 */
async function focusQueryInput() {
  await nextTick()
  selectorOpen.value = true
  queryInputRef.value?.focus()
}

function handleFieldClick() {
  selectorOpen.value = true
  queryInputRef.value?.focus()
}

/* 输入框位于下拉内容之外：点回输入框或焦点回到输入框时不要关闭下拉 */
function isFieldTarget(event: Event) {
  const target = event.target
  return target instanceof Node && (fieldRef.value?.contains(target) ?? false)
}

function handlePointerDownOutside(event: PointerDownOutsideEvent) {
  if (isFieldTarget(event.detail.originalEvent)) event.preventDefault()
}

function handleFocusOutside(event: FocusOutsideEvent) {
  if (isFieldTarget(event.detail.originalEvent)) event.preventDefault()
}

function deleteTagFromMenu() {
  const tag = menuTag.value
  if (!tag) return
  menuTagId.value = null
  emit('delete-tag', tag.id)
  void focusQueryInput()
}
</script>

<template>
  <Popover v-model:open="selectorOpen">
    <PopoverAnchor as-child>
      <div
        ref="fieldRef"
        class="flex min-h-8 min-w-0 flex-1 flex-wrap items-center gap-1 rounded-md border border-input bg-background px-1.5 py-1 transition-[border-color,box-shadow] focus-within:border-ring focus-within:ring-2 focus-within:ring-ring/20 dark:bg-input/30"
        @click="handleFieldClick"
      >
        <TagBadge
          v-for="tag in selectedTags"
          :key="tag.id"
          :name="tag.name"
          :color="tag.color"
          removable
          @remove="toggleTag(tag.id)"
        />

        <input
          ref="queryInputRef"
          v-model="query"
          type="text"
          role="combobox"
          :aria-expanded="selectorOpen"
          aria-autocomplete="list"
          aria-label="添加或选择标签"
          placeholder="输入标签名或搜索..."
          class="h-6 min-w-24 flex-1 border-0 bg-transparent px-1 text-[13px] text-foreground outline-none placeholder:text-muted-foreground"
          @focus="selectorOpen = true"
          @keydown.enter="handleQueryEnter"
        />
      </div>
    </PopoverAnchor>

    <PopoverContent
      align="start"
      :side-offset="4"
      class="w-(--reka-popper-anchor-width) max-w-(--reka-popper-available-width) overflow-hidden rounded-lg p-0 shadow-lg"
      @open-auto-focus.prevent
      @pointer-down-outside="handlePointerDownOutside"
      @focus-outside="handleFocusOutside"
    >
      <div ref="listRef" class="tag-list max-h-60 overflow-y-auto p-1.5 select-none">
        <VueDraggable
          v-model="draggableTags"
          :animation="150"
          handle=".tag-drag-handle"
          :force-fallback="true"
          :fallback-on-body="true"
          fallback-class="tag-drag-overlay"
          ghost-class="tag-drag-placeholder"
          @start="handleDragStart"
          @end="handleDragEnd"
        >
          <div
            v-for="tag in draggableTags"
            :key="tag.id"
            :data-tag-id="tag.id"
            class="group flex h-8 items-center gap-0.5 rounded-md pr-0.5 pl-1 transition-colors hover:bg-accent/70 dark:hover:bg-list-hover"
          >
            <span
              class="tag-drag-handle -ml-0.5 flex h-full w-5 shrink-0 cursor-grab items-center justify-center text-muted-foreground/45 transition-colors hover:text-muted-foreground active:cursor-grabbing"
              title="拖拽调整标签顺序"
              @pointerdown="handleDragPointerDown"
            >
              <GripVertical class="size-3.5" />
            </span>

            <button
              type="button"
              class="flex h-full min-w-0 flex-1 items-center gap-2 rounded-md pl-0.5 text-left outline-none focus-visible:ring-2 focus-visible:ring-ring/40"
              :aria-pressed="isSelected(tag.id)"
              @click="selectTagFromList(tag.id)"
            >
              <TagBadge :name="tag.name" :color="tag.color" />
              <Check
                v-if="isSelected(tag.id)"
                class="ml-auto size-3.5 shrink-0 text-muted-foreground"
              />
            </button>

            <Popover :open="menuTagId === tag.id" @update:open="handleMenuOpenChange(tag, $event)">
              <PopoverTrigger as-child>
                <Button
                  type="button"
                  variant="ghost"
                  size="icon-xs"
                  class="size-6 shrink-0 text-muted-foreground/70 hover:bg-foreground/5 hover:text-foreground data-[state=open]:bg-foreground/5 data-[state=open]:text-foreground"
                  :title="`${tag.name} 标签菜单`"
                  :aria-label="`${tag.name} 标签菜单`"
                >
                  <Ellipsis class="size-3.5" />
                </Button>
              </PopoverTrigger>

              <PopoverContent
                align="start"
                side="right"
                :side-offset="8"
                class="w-56 overflow-hidden rounded-lg p-0 shadow-lg"
              >
                <div class="p-1.5">
                  <div class="flex items-center gap-2 px-1 pt-1 pb-1.5">
                    <span class="shrink-0 text-[11px] text-muted-foreground">标签名</span>
                    <Input
                      v-model="renameDraft"
                      aria-label="标签名"
                      class="h-6.5 flex-1 border-transparent bg-secondary px-2 text-xs shadow-none focus-visible:border-transparent focus-visible:bg-accent focus-visible:ring-0 focus-visible:outline-none md:text-xs"
                      @focus="selectRenameText"
                      @keydown.enter="handleRenameEnter"
                      @keydown.escape="renameDraft = tag.name"
                      @blur="commitRename"
                    />
                  </div>

                  <button
                    type="button"
                    class="flex h-7 w-full items-center gap-1.5 rounded-md px-2 text-xs font-normal text-destructive transition-colors outline-none hover:bg-destructive/10 focus-visible:ring-2 focus-visible:ring-destructive/30"
                    @click="deleteTagFromMenu"
                  >
                    <Trash2 class="size-3.5" />
                    删除标签
                  </button>
                </div>

                <Separator />

                <div class="p-1.5">
                  <div
                    class="px-2 pt-0.5 pb-1 text-[11px] font-semibold tracking-wider text-muted-foreground"
                  >
                    颜色
                  </div>
                  <RadioGroup
                    :model-value="tag.color"
                    class="gap-0"
                    @update:model-value="setTagColor"
                  >
                    <label
                      v-for="color in TAG_COLOR_ORDER"
                      :key="color"
                      class="flex h-7 cursor-pointer items-center gap-2 rounded-md px-2 transition-colors hover:bg-accent"
                    >
                      <RadioGroupItem
                        :value="color"
                        class="size-5.5 rounded-sm shadow-none focus-visible:ring-2"
                        :class="[
                          TAG_COLORS[color].chipClass,
                          TAG_COLORS[color].swatchBorderClass,
                        ]"
                      >
                        <span class="hidden" />
                      </RadioGroupItem>
                      <span class="text-xs">{{ TAG_COLORS[color].label }}</span>
                      <Check
                        v-if="tag.color === color"
                        class="ml-auto size-3.5 shrink-0 text-muted-foreground"
                      />
                    </label>
                  </RadioGroup>
                </div>
              </PopoverContent>
            </Popover>
          </div>
        </VueDraggable>

        <div v-if="!filteredTags.length" class="px-3 py-3 text-[11px] text-muted-foreground">
          选择或创建一个选项
        </div>
      </div>

      <div v-if="canCreate" class="border-t p-1.5">
        <button
          type="button"
          class="flex h-8 w-full items-center gap-2 rounded-md px-2 text-left text-[13px] text-foreground/85 transition-colors outline-none hover:bg-accent/70 focus-visible:ring-2 focus-visible:ring-ring/40 dark:hover:bg-list-hover"
          @click="createTagFromQuery"
        >
          <span class="shrink-0 text-muted-foreground">创建</span>
          <TagBadge :name="query.trim()" :color="createColor" />
        </button>
      </div>
    </PopoverContent>
  </Popover>
</template>

<style scoped>
/* 拖拽期间（列表内存在占位项）禁用行的 hover 背景：
   换位时从鼠标下方滑过的行不会短暂呈现 hover 灰底 */
.tag-list:has(.tag-drag-placeholder) [data-tag-id]:hover {
  background-color: transparent;
}

/* 拖拽期间锁定为抓取光标：行从鼠标下方滑过时指针不会因子元素（拖拽手柄等）的 cursor 短暂变化 */
.tag-list:has(.tag-drag-placeholder),
.tag-list:has(.tag-drag-placeholder) * {
  cursor: grabbing !important;
}

/* 拖拽占位：隐藏原行内容与背景，只保留行高，视觉上就是一块空位 */
.tag-drag-placeholder {
  background-color: transparent !important;
  /* 禁用行自带的 transition-colors，否则 hover 灰底会渐隐成一次“短暂背景色” */
  transition: none;
}

.tag-drag-placeholder > * {
  visibility: hidden;
}

/* 悬浮克隆：与原项样式一致，不做浅色处理；覆盖 Sortable 内联的 opacity: 0.8 */
.tag-drag-overlay {
  background-color: color-mix(in oklab, var(--accent) 70%, transparent);
  opacity: 1 !important;
}
</style>
