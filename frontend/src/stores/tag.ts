import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as tagApi from '@/api/tag'
import type { Tag, TagColor, TagPatch } from '@/data/tag'

export const useTagStore = defineStore('tag', () => {
  const items = ref<Tag[]>([])

  async function load(): Promise<void> {
    items.value = await tagApi.fetchTags()
  }

  async function create(name: string, color: TagColor): Promise<Tag> {
    const normalized = name.trim()
    const existing = items.value.find(
      (tag) => tag.name.toLowerCase() === normalized.toLowerCase(),
    )
    if (existing) return existing

    const created = await tagApi.createTag(normalized, color)
    await load()
    return created
  }

  async function update(id: string, patch: TagPatch): Promise<void> {
    if (patch.name !== undefined) {
      const normalized = patch.name.trim()
      const duplicated = items.value.some(
        (tag) => tag.id !== id && tag.name.toLowerCase() === normalized.toLowerCase(),
      )
      if (!normalized || duplicated) return

      await tagApi.updateTag(id, { ...patch, name: normalized })
      await load()
      return
    }

    await tagApi.updateTag(id, patch)
    await load()
  }

  async function remove(id: string): Promise<void> {
    await tagApi.deleteTag(id)
    await load()
  }

  /** 拖拽排序仅在本次会话生效，不落库。 */
  function reorder(ids: string[]): void {
    const byId = new Map(items.value.map((tag) => [tag.id, tag]))
    const next = ids
      .map((id) => byId.get(id))
      .filter((tag): tag is Tag => tag !== undefined)

    if (next.length === items.value.length) items.value = next
  }

  return { items, load, create, update, remove, reorder }
})
