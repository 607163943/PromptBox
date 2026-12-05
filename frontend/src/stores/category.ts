import { defineStore } from 'pinia'
import { ref } from 'vue'
import * as categoryApi from '@/api/category'
import type { Category } from '@/data/category'

export const useCategoryStore = defineStore('category', () => {
  const items = ref<Category[]>([])

  async function load(): Promise<void> {
    items.value = await categoryApi.fetchCategories()
  }

  async function create(name: string): Promise<Category> {
    const created = await categoryApi.createCategory(name)
    await load()
    return created
  }

  async function rename(id: string, name: string): Promise<void> {
    await categoryApi.renameCategory(id, name)
    await load()
  }

  async function remove(id: string): Promise<void> {
    await categoryApi.deleteCategory(id)
    await load()
  }

  return { items, load, create, rename, remove }
})
