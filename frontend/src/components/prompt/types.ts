/** Prompt 编辑弹窗提交的草稿 */
export interface PromptDraft {
  title: string
  categoryId: string
  tagIds: string[]
  content: string
}
