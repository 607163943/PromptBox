import type { TagColor } from '@/data/tag'

/* pywebview 桥上的原始数据形态：整型 id + camelCase，由 mappers 转为设计稿领域模型。 */

export interface CategoryVO {
  id: number
  name: string
}

export interface TagVO {
  id: number
  name: string
  color: TagColor
}

export interface PromptVO {
  id: number
  title: string
  content: string
  categoryId: number
  tagIds: number[]
  createTime: string
  updateTime: string
}

export interface PromptSavePayload {
  title: string
  categoryId: number
  tagIds: number[]
  content: string
}

export interface TagUpdatePayload {
  name?: string
  color?: TagColor
}

export interface PywebviewApi {
  category: {
    list(): Promise<CategoryVO[]>
    create(name: string): Promise<CategoryVO>
    rename(categoryId: number, name: string): Promise<CategoryVO>
    remove(categoryId: number): Promise<null>
  }
  prompt: {
    list(): Promise<PromptVO[]>
    create(payload: PromptSavePayload): Promise<PromptVO>
    update(promptId: number, payload: PromptSavePayload): Promise<PromptVO>
    save_as(payload: PromptSavePayload): Promise<PromptVO>
    remove(promptId: number): Promise<null>
  }
  tag: {
    list(): Promise<TagVO[]>
    create(name: string, color: TagColor): Promise<TagVO>
    update(tagId: number, patch: TagUpdatePayload): Promise<TagVO>
    remove(tagId: number): Promise<null>
  }
}
