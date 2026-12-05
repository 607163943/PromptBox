import type { Category } from '@/data/category'
import type { Prompt } from '@/data/prompt'
import type { Tag } from '@/data/tag'
import { formatPromptTime } from '@/util/time'
import type { PromptVO, PromptSavePayload, CategoryVO, TagVO } from './types'

export const UNCATEGORIZED_ID = 'uncategorized'

export function toCategory(vo: CategoryVO): Category {
  return { id: String(vo.id), name: vo.name }
}

export function toTag(vo: TagVO): Tag {
  return { id: String(vo.id), name: vo.name, color: vo.color }
}

export function toPrompt(vo: PromptVO): Prompt {
  return {
    id: String(vo.id),
    title: vo.title,
    content: vo.content,
    categoryId: vo.categoryId === 0 ? UNCATEGORIZED_ID : String(vo.categoryId),
    tagIds: vo.tagIds.map((id) => String(id)),
    updatedAt: formatPromptTime(vo.updateTime),
  }
}

export function toCategoryId(id: string): number {
  if (id === UNCATEGORIZED_ID) return 0
  return Number(id)
}

export function toTagIds(ids: string[]): number[] {
  return ids.map((id) => Number(id)).filter((id) => Number.isFinite(id))
}

export function toPromptPayload(draft: {
  title: string
  categoryId: string
  tagIds: string[]
  content: string
}): PromptSavePayload {
  return {
    title: draft.title,
    categoryId: toCategoryId(draft.categoryId),
    tagIds: toTagIds(draft.tagIds),
    content: draft.content,
  }
}
