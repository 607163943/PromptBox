/**
 * 浏览器开发环境的内存 mock。
 *
 * 只在 `import.meta.env.DEV` 且没有 pywebview 桥接时启用，用于纯 Chrome 调 UI；
 * 正式数据始终来自桌面窗口内的 Python 后端。
 */

import { categories as seedCategories } from '@/data/category'
import { prompts as seedPrompts } from '@/data/prompt'
import { tags as seedTags } from '@/data/tag'
import type { TagColor } from '@/data/tag'
import type {
  CategoryVO,
  PromptSavePayload,
  PromptVO,
  PywebviewApi,
  TagUpdatePayload,
  TagVO,
} from './types'

const TAG_COLORS: TagColor[] = [
  'default',
  'gray',
  'brown',
  'orange',
  'yellow',
  'green',
  'blue',
  'purple',
  'pink',
  'red',
]

function toIso(display: string): string {
  const match = /^(\d{2})-(\d{2}) (\d{2}):(\d{2})$/.exec(display)
  if (!match) return new Date().toISOString()

  const month = Number(match[1])
  const day = Number(match[2])
  const hour = Number(match[3])
  const minute = Number(match[4])

  const now = new Date()
  const thisYear = now.getFullYear()
  const isPastThisYear =
    now.getMonth() + 1 > month || (now.getMonth() + 1 === month && now.getDate() >= day)

  return new Date(isPastThisYear ? thisYear : thisYear - 1, month - 1, day, hour, minute).toISOString()
}

function normalizeName(value: string, label: string, maxLength: number): string {
  const name = value.trim()
  if (!name) throw new Error(`${label}不能为空`)
  if (name.length > maxLength) throw new Error(`${label}不能超过 ${maxLength} 个字符`)
  return name
}

export function createMockApi(): PywebviewApi {
  const categoryIdByKey = new Map<string, number>()
  let categories: CategoryVO[] = seedCategories
    .filter((category) => category.id !== 'all' && category.id !== 'uncategorized')
    .map((category, index) => {
      const id = index + 1
      categoryIdByKey.set(category.id, id)
      return { id, name: category.name }
    })

  const tagIdByKey = new Map<string, number>()
  let tags: TagVO[] = seedTags.map((tag, index) => {
    const id = index + 1
    tagIdByKey.set(tag.id, id)
    return { id, name: tag.name, color: tag.color }
  })

  let prompts: PromptVO[] = seedPrompts.map((prompt, index) => ({
    id: index + 1,
    title: prompt.title,
    content: prompt.content,
    categoryId:
      prompt.categoryId === 'uncategorized' ? 0 : (categoryIdByKey.get(prompt.categoryId) ?? 0),
    tagIds: prompt.tagIds
      .map((tagId) => tagIdByKey.get(tagId) ?? 0)
      .filter((tagId) => tagId > 0),
    createTime: toIso(prompt.updatedAt),
    updateTime: toIso(prompt.updatedAt),
  }))

  let nextCategoryId = categories.length + 1
  let nextTagId = tags.length + 1
  let nextPromptId = prompts.length + 1

  function sortedPrompts(): PromptVO[] {
    return [...prompts]
      .sort((a, b) => b.updateTime.localeCompare(a.updateTime) || b.id - a.id)
      .map((prompt) => ({ ...prompt, tagIds: [...prompt.tagIds] }))
  }

  function validatePrompt(payload: PromptSavePayload): { title: string; tagIds: number[] } {
    const title = payload.title.trim()
    if (!title) throw new Error('标题不能为空')
    if (title.length > 200) throw new Error('标题不能超过 200 个字符')

    if (payload.categoryId !== 0 && !categories.some((item) => item.id === payload.categoryId)) {
      throw new Error('分类不存在')
    }

    const tagIds = [...new Set(payload.tagIds)]
    for (const tagId of tagIds) {
      if (!tags.some((tag) => tag.id === tagId)) throw new Error('标签不存在')
    }
    return { title, tagIds }
  }

  function createPrompt(payload: PromptSavePayload): PromptVO {
    const { title, tagIds } = validatePrompt(payload)
    const timestamp = new Date().toISOString()
    const created: PromptVO = {
      id: nextPromptId++,
      title,
      content: payload.content,
      categoryId: payload.categoryId,
      tagIds,
      createTime: timestamp,
      updateTime: timestamp,
    }
    prompts.push(created)
    return { ...created, tagIds: [...tagIds] }
  }

  function updatePrompt(id: number, payload: PromptSavePayload): PromptVO {
    const target = prompts.find((prompt) => prompt.id === id)
    if (!target) throw new Error('Prompt 不存在')

    const { title, tagIds } = validatePrompt(payload)
    target.title = title
    target.content = payload.content
    target.categoryId = payload.categoryId
    target.tagIds = tagIds
    target.updateTime = new Date().toISOString()
    return { ...target, tagIds: [...tagIds] }
  }

  return {
    category: {
      async list() {
        return categories.map((category) => ({ ...category }))
      },
      async create(name) {
        const normalized = normalizeName(name, '分类名称', 50)
        if (normalized === '全部' || normalized === '未分类') {
          throw new Error(`「${normalized}」是系统分类名称，不能使用`)
        }
        if (categories.some((item) => item.name.toLowerCase() === normalized.toLowerCase())) {
          throw new Error('分类名称已存在')
        }
        const created = { id: nextCategoryId++, name: normalized }
        categories.push(created)
        return { ...created }
      },
      async rename(id, name) {
        const normalized = normalizeName(name, '分类名称', 50)
        const target = categories.find((item) => item.id === id)
        if (!target) throw new Error('分类不存在')
        if (
          categories.some(
            (item) => item.id !== id && item.name.toLowerCase() === normalized.toLowerCase(),
          )
        ) {
          throw new Error('分类名称已存在')
        }
        target.name = normalized
        return { ...target }
      },
      async remove(id) {
        if (!categories.some((item) => item.id === id)) throw new Error('分类不存在')
        categories = categories.filter((item) => item.id !== id)
        prompts = prompts.filter((prompt) => prompt.categoryId !== id)
        return null
      },
    },
    prompt: {
      async list() {
        return sortedPrompts()
      },
      async create(payload) {
        return createPrompt(payload)
      },
      async update(id, payload) {
        return updatePrompt(id, payload)
      },
      async save_as(payload) {
        return createPrompt({ ...payload, title: `${payload.title.trim()} 副本` })
      },
      async remove(id) {
        if (!prompts.some((prompt) => prompt.id === id)) throw new Error('Prompt 不存在')
        prompts = prompts.filter((prompt) => prompt.id !== id)
        return null
      },
    },
    tag: {
      async list() {
        return tags.map((tag) => ({ ...tag }))
      },
      async create(name, color) {
        const normalized = normalizeName(name, '标签名称', 50)
        if (!TAG_COLORS.includes(color)) throw new Error('标签颜色不合法')
        if (tags.some((tag) => tag.name.toLowerCase() === normalized.toLowerCase())) {
          throw new Error('标签名称已存在')
        }
        const created = { id: nextTagId++, name: normalized, color }
        tags.push(created)
        return { ...created }
      },
      async update(id, patch: TagUpdatePayload) {
        const target = tags.find((tag) => tag.id === id)
        if (!target) throw new Error('标签不存在')

        if (patch.name !== undefined) {
          const normalized = normalizeName(patch.name, '标签名称', 50)
          if (
            tags.some(
              (tag) => tag.id !== id && tag.name.toLowerCase() === normalized.toLowerCase(),
            )
          ) {
            throw new Error('标签名称已存在')
          }
          target.name = normalized
        }

        if (patch.color !== undefined) {
          if (!TAG_COLORS.includes(patch.color)) throw new Error('标签颜色不合法')
          target.color = patch.color
        }

        return { ...target }
      },
      async remove(id) {
        if (!tags.some((tag) => tag.id === id)) throw new Error('标签不存在')
        tags = tags.filter((tag) => tag.id !== id)
        prompts = prompts.map((prompt) => ({
          ...prompt,
          tagIds: prompt.tagIds.filter((tagId) => tagId !== id),
        }))
        return null
      },
    },
  }
}
