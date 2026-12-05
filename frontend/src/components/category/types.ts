import type { Category } from '@/data/category'

export interface CategoryWithCount extends Category {
  count: number
}
