<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import AppHeader from '@/components/layout/AppHeader.vue'
import AppStatusBar from '@/components/layout/AppStatusBar.vue'
import AppTitleBar from '@/components/layout/AppTitleBar.vue'
import CategorySidebar from '@/components/category/CategorySidebar.vue'
import type { CategoryWithCount } from '@/components/category/types'
import PromptToolbar from '@/components/prompt/PromptToolbar.vue'
import PromptList from '@/components/prompt/PromptList.vue'
import PromptEditorDialog from '@/components/prompt/PromptEditorDialog.vue'
import type { PromptDraft } from '@/components/prompt/types'
import { Button } from '@/components/ui/button'
import {
  Dialog,
  DialogClose,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import type { Category } from '@/data/category'
import type { Prompt, PromptListItem } from '@/data/prompt'
import type { Tag, TagColor, TagPatch } from '@/data/tag'
import { useCategoryStore } from '@/stores/category'
import { usePromptStore } from '@/stores/prompt'
import { useTagStore } from '@/stores/tag'
import { copyTextAsync } from '@/util/clipboard'

const categoryStore = useCategoryStore()
const promptStore = usePromptStore()
const tagStore = useTagStore()

const selectedCategoryId = ref('all')
const searchQuery = ref('')
const showFullText = ref(true)
const sidebarCollapsed = ref(false)
const initializing = ref(true)

/* 卡片 active：单击卡片选中（再次点击保持），Ctrl+C 复制选中卡片正文；同一时间只有一张卡片处于 active */
const activePromptId = ref<string | null>(null)

/* 「全部」与「未分类」是前端合成项，真实分类来自后端 */
const categoryList = computed<Category[]>(() => [
  { id: 'all', name: '全部' },
  { id: 'uncategorized', name: '未分类', isSystem: true },
  ...categoryStore.items,
])

const promptList = computed<Prompt[]>(() => promptStore.items)
const tagList = computed<Tag[]>(() => tagStore.items)

const categoryNameById = computed(
  () => new Map(categoryList.value.map((category) => [category.id, category.name])),
)
const tagById = computed(() => new Map(tagList.value.map((tag) => [tag.id, tag])))

/* 分类下拉不含「全部」筛选视图 */
const editorCategories = computed(() =>
  categoryList.value.filter((category) => category.id !== 'all'),
)

const countByCategory = computed(() => {
  const counts = new Map<string, number>()
  for (const prompt of promptList.value) {
    counts.set(prompt.categoryId, (counts.get(prompt.categoryId) ?? 0) + 1)
  }
  return counts
})

const categoriesWithCount = computed<CategoryWithCount[]>(() =>
  categoryList.value.map((category) => ({
    ...category,
    count:
      category.id === 'all'
        ? promptList.value.length
        : (countByCategory.value.get(category.id) ?? 0),
  })),
)

/* 后端已按 updateTime 倒序返回，这里只做筛选，保持列表顺序 */
const filteredPrompts = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()

  return promptList.value.filter((prompt) => {
    if (selectedCategoryId.value !== 'all' && prompt.categoryId !== selectedCategoryId.value) {
      return false
    }
    if (!query) return true

    const tagNames = prompt.tagIds.map((id) => tagById.value.get(id)?.name.toLowerCase() ?? '')
    return [prompt.title.toLowerCase(), prompt.content.toLowerCase(), ...tagNames].some((value) =>
      value.includes(query),
    )
  })
})

function resolvePrompt(prompt: Prompt): PromptListItem {
  return {
    ...prompt,
    categoryName: categoryNameById.value.get(prompt.categoryId) ?? '未分类',
    tags: prompt.tagIds
      .map((id) => tagById.value.get(id))
      .filter((tag): tag is Tag => tag !== undefined),
  }
}

const listItems = computed<PromptListItem[]>(() => filteredPrompts.value.map(resolvePrompt))

/* 筛选或删除导致 active 卡片不再出现在列表中时，自动取消选中 */
watch(listItems, (items) => {
  if (!activePromptId.value) return
  if (!items.some((item) => item.id === activePromptId.value)) activePromptId.value = null
})

const currentCategoryName = computed(
  () => categoryNameById.value.get(selectedCategoryId.value) ?? '全部',
)

const searchPlaceholder = computed(() => {
  if (selectedCategoryId.value === 'all') return '搜索Prompt'
  if (selectedCategoryId.value === 'uncategorized') return '在未分类中搜索Prompt'
  return `在${currentCategoryName.value}分类中搜索Prompt`
})

function selectCategory(id: string) {
  if (id !== selectedCategoryId.value) activePromptId.value = null
  selectedCategoryId.value = id
}

function resetFilters() {
  activePromptId.value = null
  selectedCategoryId.value = 'all'
  searchQuery.value = ''
}

/* 分类重命名：侧栏行内提交后静默更新，重名（忽略大小写）时不改动 */
async function handleRenameCategory(id: string, name: string) {
  const normalized = name.trim()
  if (!normalized) return

  const target = categoryList.value.find((category) => category.id === id)
  if (!target || normalized === target.name) return

  const duplicated = categoryList.value.some(
    (category) => category.id !== id && category.name.toLowerCase() === normalized.toLowerCase(),
  )
  if (duplicated) return

  try {
    await categoryStore.rename(id, normalized)
  } catch (error) {
    console.error('重命名分类失败：', error)
  }
}

/* 新建分类：重名时直接选中已有分类，否则创建并选中新分类 */
async function handleCreateCategory(name: string) {
  const normalized = name.trim()
  if (!normalized) return

  const existing = categoryList.value.find(
    (category) => category.name.toLowerCase() === normalized.toLowerCase(),
  )
  if (existing) {
    selectedCategoryId.value = existing.id
    return
  }

  try {
    const category = await categoryStore.create(normalized)
    selectedCategoryId.value = category.id
  } catch (error) {
    console.error('新建分类失败：', error)
  }
}

/* 分类删除：删除分类并级联删除其下全部 Prompt；选中被删分类时回到「全部」 */
const deleteDialogOpen = ref(false)
const deleteTarget = ref<CategoryWithCount | null>(null)

async function deleteCategory(category: CategoryWithCount) {
  try {
    await categoryStore.remove(category.id)
    await promptStore.load()
    if (selectedCategoryId.value === category.id) selectedCategoryId.value = 'all'
  } catch (error) {
    console.error('删除分类失败：', error)
  }
}

/* 分类下没有 Prompt 时直接删除，有 Prompt 才弹二次确认 */
function requestDeleteCategory(category: CategoryWithCount) {
  if (category.count === 0) {
    void deleteCategory(category)
    return
  }

  deleteTarget.value = category
  deleteDialogOpen.value = true
}

function confirmDeleteCategory() {
  const target = deleteTarget.value
  deleteDialogOpen.value = false
  deleteTarget.value = null
  if (target) void deleteCategory(target)
}

/* Prompt 删除：二次确认后删除；分类计数与状态栏随之更新 */
const promptDeleteDialogOpen = ref(false)
const promptDeleteTarget = ref<PromptListItem | null>(null)

function openPromptDeleteDialog(prompt: PromptListItem) {
  promptDeleteTarget.value = prompt
  promptDeleteDialogOpen.value = true
}

async function confirmDeletePrompt() {
  const target = promptDeleteTarget.value
  promptDeleteDialogOpen.value = false
  promptDeleteTarget.value = null
  if (!target) return

  try {
    await promptStore.remove(target.id)
    if (activePromptId.value === target.id) activePromptId.value = null
  } catch (error) {
    console.error('删除 Prompt 失败：', error)
  }
}

/* 单击卡片进入 active；再次点击同一卡片保持现有状态 */
function handleActivatePrompt(prompt: PromptListItem) {
  activePromptId.value = prompt.id
}

/* 卡片复制：写入系统剪贴板成功后，复制按钮短暂显示「已复制」 */
const copiedPromptId = ref<string | null>(null)
let copyTimer: number | undefined

async function handleCopyPrompt(prompt: PromptListItem) {
  const copied = await copyTextAsync(prompt.content)
  if (!copied) return // 复制失败不显示成功反馈

  copiedPromptId.value = prompt.id
  window.clearTimeout(copyTimer)
  copyTimer = window.setTimeout(() => {
    copiedPromptId.value = null
    copyTimer = undefined
  }, 1600)
}

/* Prompt 编辑弹窗：null 表示新建，非空表示编辑对应条目 */
const editorOpen = ref(false)
const editorPromptId = ref<string | null>(null)

const editorPrompt = computed<PromptListItem | null>(() => {
  if (!editorPromptId.value) return null
  const prompt = promptList.value.find((item) => item.id === editorPromptId.value)
  return prompt ? resolvePrompt(prompt) : null
})

function openCreatePrompt() {
  editorPromptId.value = null
  editorOpen.value = true
}

function openEditPrompt(prompt: PromptListItem) {
  editorPromptId.value = prompt.id
  editorOpen.value = true
}

/* 全局快捷键 N 新建：输入状态、弹窗或浮层打开时不触发 */
function isTypingTarget(target: EventTarget | null) {
  if (!(target instanceof HTMLElement)) return false
  if (target.isContentEditable) return true
  return target.tagName === 'INPUT' || target.tagName === 'TEXTAREA' || target.tagName === 'SELECT'
}

function handleGlobalShortcut(event: KeyboardEvent) {
  if (event.defaultPrevented || event.isComposing) return
  if (event.ctrlKey || event.metaKey || event.altKey) return
  if (event.key.toLowerCase() !== 'n') return
  if (isTypingTarget(event.target)) return
  if (editorOpen.value || deleteDialogOpen.value || promptDeleteDialogOpen.value) return
  if (
    event.target instanceof Element &&
    event.target.closest('[role="menu"], [role="listbox"]') !== null
  ) {
    return
  }

  event.preventDefault()
  openCreatePrompt()
}

/* 全局快捷键 Ctrl+C：复制 active 卡片正文；输入态、有文字选区、弹窗或菜单打开时放行浏览器原生复制 */
function handleCopyShortcut(event: KeyboardEvent) {
  if (event.defaultPrevented || event.isComposing) return
  if (!(event.ctrlKey || event.metaKey) || event.altKey || event.shiftKey) return
  if (event.key.toLowerCase() !== 'c') return
  if (isTypingTarget(event.target)) return
  if (editorOpen.value || deleteDialogOpen.value || promptDeleteDialogOpen.value) return
  if (
    event.target instanceof Element &&
    event.target.closest('[role="menu"], [role="listbox"]') !== null
  ) {
    return
  }

  const selection = window.getSelection()
  if (selection && !selection.isCollapsed && selection.toString().length > 0) return

  const activePrompt = listItems.value.find((item) => item.id === activePromptId.value)
  if (!activePrompt) return

  event.preventDefault()
  void handleCopyPrompt(activePrompt)
}

onMounted(async () => {
  window.addEventListener('keydown', handleGlobalShortcut)
  window.addEventListener('keydown', handleCopyShortcut)

  try {
    await Promise.all([categoryStore.load(), tagStore.load(), promptStore.load()])
    const backendCategory = categoryStore.items.find((category) => category.name === '后端')
    selectedCategoryId.value = backendCategory?.id ?? 'all'
  } catch (error) {
    console.error('加载 PromptBox 数据失败：', error)
  } finally {
    initializing.value = false
  }
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', handleGlobalShortcut)
  window.removeEventListener('keydown', handleCopyShortcut)
})

/* 保存更新当前条目；新建则创建条目并记为编辑目标（保存后弹窗关闭由编辑器组件负责） */
async function handlePromptSave(draft: PromptDraft) {
  const targetId = editorPromptId.value

  try {
    if (targetId) {
      await promptStore.update(targetId, draft)
      return
    }

    const created = await promptStore.create(draft)
    editorPromptId.value = created.id
  } catch (error) {
    console.error('保存 Prompt 失败：', error)
  }
}

/* 另存为：复制分类与标签，标题追加「副本」，新条目记为编辑目标 */
async function handlePromptSaveAs(draft: PromptDraft) {
  try {
    const created = await promptStore.saveAs(draft)
    editorPromptId.value = created.id
  } catch (error) {
    console.error('另存为 Prompt 失败：', error)
  }
}

/* 标签创建 / 改名 / 改色 / 删除：与后端同步后更新卡片与搜索 */
async function handleCreateTag(name: string, color: TagColor): Promise<Tag | null> {
  try {
    return await tagStore.create(name, color)
  } catch (error) {
    console.error('新建标签失败：', error)
    return null
  }
}

async function handleUpdateTag(tagId: string, patch: TagPatch) {
  try {
    await tagStore.update(tagId, patch)
  } catch (error) {
    console.error('更新标签失败：', error)
  }
}

async function handleDeleteTag(tagId: string) {
  try {
    await tagStore.remove(tagId)
    await promptStore.load()
  } catch (error) {
    console.error('删除标签失败：', error)
  }
}

/* 拖拽排序只调整本次会话的标签列表顺序；数量不一致时不覆盖，避免数据丢失 */
function handleReorderTags(tagIds: string[]) {
  tagStore.reorder(tagIds)
}

/* 侧栏收起后，鼠标在最左侧悬停时浮出侧栏 */
const HOVER_OPEN_DELAY = 120
const HOVER_CLOSE_DELAY = 200
const hoverSidebarOpen = ref(false)
const hoverMenuOpen = ref(false)
const hoverDrawerHovered = ref(false)
const sidebarEditing = ref(false)
let hoverOpenTimer: number | undefined
let hoverCloseTimer: number | undefined

function clearHoverTimers() {
  window.clearTimeout(hoverOpenTimer)
  window.clearTimeout(hoverCloseTimer)
  hoverOpenTimer = undefined
  hoverCloseTimer = undefined
}

function scheduleHoverSidebarOpen() {
  window.clearTimeout(hoverCloseTimer)
  window.clearTimeout(hoverOpenTimer)
  hoverOpenTimer = window.setTimeout(() => {
    hoverOpenTimer = undefined
    if (sidebarCollapsed.value) hoverSidebarOpen.value = true
  }, HOVER_OPEN_DELAY)
}

function cancelHoverSidebarOpen() {
  window.clearTimeout(hoverOpenTimer)
  hoverOpenTimer = undefined
}

function scheduleHoverSidebarClose() {
  window.clearTimeout(hoverCloseTimer)
  hoverCloseTimer = window.setTimeout(() => {
    hoverCloseTimer = undefined
    hoverSidebarOpen.value = false
  }, HOVER_CLOSE_DELAY)
}

function cancelHoverSidebarClose() {
  window.clearTimeout(hoverCloseTimer)
  hoverCloseTimer = undefined
}

function closeHoverSidebar() {
  clearHoverTimers()
  hoverSidebarOpen.value = false
  hoverMenuOpen.value = false
  hoverDrawerHovered.value = false
}

/* 悬浮侧栏中的分类菜单会传送到 body，菜单打开期间不能按鼠标离开收起侧栏 */
function handleSidebarMenuOpenChange(open: boolean) {
  hoverMenuOpen.value = open
  if (open) {
    cancelHoverSidebarClose()
    return
  }
  if (sidebarEditing.value) return
  if (sidebarCollapsed.value && hoverSidebarOpen.value && !hoverDrawerHovered.value) {
    scheduleHoverSidebarClose()
  }
}

/* 行内编辑（新建 / 重命名）期间保持悬浮侧栏展开，结束后恢复悬停收起 */
function handleSidebarEditingChange(editing: boolean) {
  sidebarEditing.value = editing
  if (editing) {
    cancelHoverSidebarClose()
    return
  }
  if (sidebarCollapsed.value && hoverSidebarOpen.value && !hoverDrawerHovered.value) {
    scheduleHoverSidebarClose()
  }
}

function handleHoverSidebarEnter() {
  hoverDrawerHovered.value = true
  cancelHoverSidebarClose()
}

function handleHoverSidebarLeave() {
  hoverDrawerHovered.value = false
  if (hoverMenuOpen.value || sidebarEditing.value) return
  scheduleHoverSidebarClose()
}

watch(sidebarCollapsed, (collapsed) => {
  if (!collapsed) closeHoverSidebar()
})

onBeforeUnmount(clearHoverTimers)
onBeforeUnmount(() => window.clearTimeout(copyTimer))
</script>

<template>
  <div class="flex h-screen flex-col overflow-hidden bg-background text-foreground">
    <AppTitleBar />

    <AppHeader
      :sidebar-collapsed="sidebarCollapsed"
      @toggle-sidebar="sidebarCollapsed = !sidebarCollapsed"
      @new-prompt="openCreatePrompt"
    />

    <div class="relative flex min-h-0 flex-1">
      <div
        id="category-sidebar"
        class="h-full shrink-0 overflow-hidden transition-[width] duration-300 ease-in-out motion-reduce:transition-none"
        :class="sidebarCollapsed ? 'w-0' : 'w-64 border-r'"
        :inert="sidebarCollapsed"
        :aria-hidden="sidebarCollapsed ? 'true' : undefined"
      >
        <CategorySidebar
          class="h-full transition-transform duration-300 ease-in-out motion-reduce:transition-none"
          :class="sidebarCollapsed ? '-translate-x-full' : 'translate-x-0'"
          :categories="categoriesWithCount"
          :selected-id="selectedCategoryId"
          @select="selectCategory"
          @create-category="handleCreateCategory"
          @rename-category="handleRenameCategory"
          @delete-category="requestDeleteCategory"
          @menu-open-change="handleSidebarMenuOpenChange"
          @editing-change="handleSidebarEditingChange"
        />
      </div>

      <div
        v-if="sidebarCollapsed"
        class="absolute inset-y-0 left-0 z-30 w-2.5"
        aria-hidden="true"
        @mouseenter="scheduleHoverSidebarOpen"
        @mouseleave="cancelHoverSidebarOpen"
      />

      <main class="flex min-w-0 flex-1 flex-col">
        <PromptToolbar
          v-model:search-query="searchQuery"
          v-model:show-full-text="showFullText"
          :search-placeholder="searchPlaceholder"
          :category-name="currentCategoryName"
          :result-count="filteredPrompts.length"
        />

        <PromptList
          v-if="!initializing"
          :items="listItems"
          :show-full-text="showFullText"
          :copied-id="copiedPromptId"
          :active-id="activePromptId"
          @reset-filters="resetFilters"
          @activate="handleActivatePrompt"
          @copy="handleCopyPrompt"
          @edit="openEditPrompt"
          @delete="openPromptDeleteDialog"
        />
      </main>

      <Transition
        enter-active-class="transition-transform duration-200 ease-out motion-reduce:transition-none"
        enter-from-class="-translate-x-full"
        enter-to-class="translate-x-0"
        leave-active-class="transition-transform duration-200 ease-in motion-reduce:transition-none"
        leave-from-class="translate-x-0"
        leave-to-class="-translate-x-full"
      >
        <div
          v-if="sidebarCollapsed && hoverSidebarOpen"
          class="absolute inset-y-0 left-0 z-40 w-64"
          @mouseenter="handleHoverSidebarEnter"
          @mouseleave="handleHoverSidebarLeave"
        >
          <div
            class="h-full w-full overflow-hidden border-r bg-sidebar shadow-[var(--drawer-shadow)]"
          >
            <CategorySidebar
              class="h-full"
              :categories="categoriesWithCount"
              :selected-id="selectedCategoryId"
              @select="selectCategory"
              @create-category="handleCreateCategory"
              @rename-category="handleRenameCategory"
              @delete-category="requestDeleteCategory"
              @menu-open-change="handleSidebarMenuOpenChange"
              @editing-change="handleSidebarEditingChange"
            />
          </div>
        </div>
      </Transition>
    </div>

    <AppStatusBar
      :total="filteredPrompts.length"
      :category-name="currentCategoryName"
      :show-full-text="showFullText"
    />

    <Dialog v-model:open="deleteDialogOpen">
      <DialogContent class="sm:max-w-sm" :show-close-button="false">
        <DialogHeader>
          <DialogTitle class="text-base">删除分类「{{ deleteTarget?.name }}」？</DialogTitle>
          <DialogDescription class="text-[13px]">
            该分类下的 {{ deleteTarget?.count ?? 0 }} 条 Prompt 将一并删除，不可恢复。
          </DialogDescription>
        </DialogHeader>

        <DialogFooter>
          <DialogClose as-child>
            <Button variant="outline" size="sm">取消</Button>
          </DialogClose>
          <Button variant="destructive" size="sm" @click="confirmDeleteCategory">删除</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>

    <Dialog v-model:open="promptDeleteDialogOpen">
      <DialogContent class="sm:max-w-sm" :show-close-button="false">
        <DialogHeader>
          <DialogTitle class="text-base">
            删除 Prompt「{{ promptDeleteTarget?.title }}」？
          </DialogTitle>
          <DialogDescription class="text-[13px]">删除后不可恢复。</DialogDescription>
        </DialogHeader>

        <DialogFooter>
          <DialogClose as-child>
            <Button variant="outline" size="sm">取消</Button>
          </DialogClose>
          <Button variant="destructive" size="sm" @click="confirmDeletePrompt">删除</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>

    <PromptEditorDialog
      v-model:open="editorOpen"
      :prompt="editorPrompt"
      :categories="editorCategories"
      :tags="tagList"
      :create-tag="handleCreateTag"
      @save="handlePromptSave"
      @save-as="handlePromptSaveAs"
      @update-tag="handleUpdateTag"
      @delete-tag="handleDeleteTag"
      @reorder-tags="handleReorderTags"
    />
  </div>
</template>
