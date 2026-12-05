import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as promptApi from '@/api/prompt'
import type { Prompt } from '@/data/prompt'
import type { PromptDraft } from '@/components/prompt/types'

export const usePromptStore = defineStore('prompt', () => {
  const items = ref<Prompt[]>([])

  async function load(): Promise<void> {
    items.value = await promptApi.fetchPrompts()
  }

  async function create(draft: PromptDraft): Promise<Prompt> {
    const created = await promptApi.createPrompt(draft)
    await load()
    return created
  }

  async function update(id: string, draft: PromptDraft): Promise<Prompt> {
    const updated = await promptApi.updatePrompt(id, draft)
    await load()
    return updated
  }

  async function saveAs(draft: PromptDraft): Promise<Prompt> {
    const created = await promptApi.saveAsPrompt(draft)
    await load()
    return created
  }

  async function remove(id: string): Promise<void> {
    await promptApi.deletePrompt(id)
    await load()
  }

  return { items, load, create, update, saveAs, remove }
})
