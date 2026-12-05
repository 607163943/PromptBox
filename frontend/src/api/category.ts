import type { Category } from '@/data/category'
import getPywebviewApi from '@/util/pywebview'
import { toCategory } from './mappers'

export async function fetchCategories(): Promise<Category[]> {
  const api = await getPywebviewApi()
  return (await api.category.list()).map(toCategory)
}

export async function createCategory(name: string): Promise<Category> {
  const api = await getPywebviewApi()
  return toCategory(await api.category.create(name))
}

export async function renameCategory(id: string, name: string): Promise<Category> {
  const api = await getPywebviewApi()
  return toCategory(await api.category.rename(Number(id), name))
}

export async function deleteCategory(id: string): Promise<void> {
  const api = await getPywebviewApi()
  await api.category.remove(Number(id))
}
