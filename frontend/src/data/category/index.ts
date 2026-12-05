export interface Category {
  id: string
  name: string
  /** 系统分类不可改名、不可删除，也不显示行内菜单 */
  isSystem?: boolean
}

export const categories: Category[] = [
  { id: 'all', name: '全部' },
  { id: 'uncategorized', name: '未分类', isSystem: true },
  { id: 'backend', name: '后端' },
  { id: 'frontend', name: '前端' },
  { id: 'design', name: '设计稿' },
  { id: 'global', name: '全局' },
]
