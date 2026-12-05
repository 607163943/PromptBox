export type TagColor =
  'default' | 'gray' | 'brown' | 'orange' | 'yellow' | 'green' | 'blue' | 'purple' | 'pink' | 'red'

export interface Tag {
  id: string
  name: string
  color: TagColor
}

/** 标签改名 / 改色的增量修改 */
export type TagPatch = Partial<Pick<Tag, 'name' | 'color'>>

export const tags: Tag[] = [
  { id: 'dev', name: '开发实现', color: 'gray' },
  { id: 'spring-security', name: 'Spring Security', color: 'blue' },
  { id: 'bcrypt', name: 'BCrypt', color: 'green' },
  { id: 'java', name: 'Java', color: 'yellow' },
  { id: 'spring', name: 'Spring', color: 'orange' },
  { id: 'jwt', name: 'JWT', color: 'purple' },
  { id: 'vue', name: 'Vue', color: 'green' },
  { id: 'database', name: '数据库', color: 'brown' },
  { id: 'performance', name: '性能', color: 'blue' },
  { id: 'docs', name: '文档', color: 'default' },
  { id: 'style', name: '样式', color: 'pink' },
  { id: 'palette', name: '配色', color: 'red' },
  { id: 'design', name: '设计', color: 'pink' },
  { id: 'interaction', name: '交互', color: 'purple' },
  { id: 'security', name: '安全', color: 'red' },
]
