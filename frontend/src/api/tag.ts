import type { Tag, TagColor, TagPatch } from '@/data/tag'
import getPywebviewApi from '@/util/pywebview'
import { toTag } from './mappers'
import type { TagUpdatePayload } from './types'

export async function fetchTags(): Promise<Tag[]> {
  const api = await getPywebviewApi()
  return (await api.tag.list()).map(toTag)
}

export async function createTag(name: string, color: TagColor): Promise<Tag> {
  const api = await getPywebviewApi()
  return toTag(await api.tag.create(name, color))
}

export async function updateTag(id: string, patch: TagPatch): Promise<Tag> {
  const payload: TagUpdatePayload = {}
  if (patch.name !== undefined) payload.name = patch.name
  if (patch.color !== undefined) payload.color = patch.color

  const api = await getPywebviewApi()
  return toTag(await api.tag.update(Number(id), payload))
}

export async function deleteTag(id: string): Promise<void> {
  const api = await getPywebviewApi()
  await api.tag.remove(Number(id))
}
