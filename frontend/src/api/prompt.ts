import type { Prompt } from '@/data/prompt'
import type { PromptDraft } from '@/components/prompt/types'
import getPywebviewApi from '@/util/pywebview'
import { toPrompt, toPromptPayload } from './mappers'

export async function fetchPrompts(): Promise<Prompt[]> {
  const api = await getPywebviewApi()
  return (await api.prompt.list()).map(toPrompt)
}

export async function createPrompt(draft: PromptDraft): Promise<Prompt> {
  const api = await getPywebviewApi()
  return toPrompt(await api.prompt.create(toPromptPayload(draft)))
}

export async function updatePrompt(id: string, draft: PromptDraft): Promise<Prompt> {
  const api = await getPywebviewApi()
  return toPrompt(await api.prompt.update(Number(id), toPromptPayload(draft)))
}

export async function saveAsPrompt(draft: PromptDraft): Promise<Prompt> {
  const api = await getPywebviewApi()
  return toPrompt(await api.prompt.save_as(toPromptPayload(draft)))
}

export async function deletePrompt(id: string): Promise<void> {
  const api = await getPywebviewApi()
  await api.prompt.remove(Number(id))
}
