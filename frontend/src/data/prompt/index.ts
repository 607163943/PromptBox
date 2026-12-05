import type { Tag } from '@/data/tag'

export interface Prompt {
  id: string
  title: string
  categoryId: string
  tagIds: string[]
  updatedAt: string
  content: string
}

/** 列表渲染使用的 Prompt 视图模型：分类名与标签已解析好 */
export interface PromptListItem extends Prompt {
  categoryName: string
  tags: Tag[]
}

export const prompts: Prompt[] = [
  {
    id: 'jwt-auth-migration',
    title: 'JWT 认证迁移',
    categoryId: 'backend',
    tagIds: ['dev', 'spring-security', 'jwt', 'security'],
    updatedAt: '11-28 14:02',
    content: `根据下面要求实现 JWT 认证：
1. 将后端注释掉的 Session 认证改成 JWT 认证，使用 jjwt 依赖，创建 JWT 工具类。
2. 后台前端提供独立的 user.ts 仓库文件，借助 Pinia 持久化插件实现令牌和用户信息存储。
3. 有不确定的操作先向我询问，数据库已启动，前后端可自行启动并调试。`,
  },
  {
    id: 'password-hash-migration',
    title: '密码哈希迁移',
    categoryId: 'backend',
    tagIds: ['dev', 'bcrypt', 'security'],
    updatedAt: '11-28 11:20',
    content: `根据下面要求将后端密码加密从 MD5 迁移到 HuTool 哈希加密：
1. 调用 BCrypt 类进行哈希加密，采用随机盐。
2. 编写临时测试方法将用户密码更新，调试完成后删除该测试方法。`,
  },
  {
    id: 'api-exception-handling',
    title: '接口异常处理',
    categoryId: 'backend',
    tagIds: ['spring', 'java'],
    updatedAt: '11-26 09:15',
    content: `统一后端异常响应结构，将现有异常枚举按模块拆分，业务异常返回业务码/消息/HTTP 状态码。
1. 拆分通用异常枚举与各模块异常枚举。
2. 全局异常处理器捕获业务异常，直接读取枚举并设置响应内容。`,
  },
  {
    id: 'request-validation',
    title: '接口参数校验',
    categoryId: 'backend',
    tagIds: ['dev', 'java', 'spring'],
    updatedAt: '11-25 16:40',
    content: `为后端所有 Controller 增加统一的参数校验：
1. 请求 DTO 使用 Jakarta Validation 注解，标注 @NotBlank / @Size / @Pattern。
2. 在全局异常处理器中捕获 MethodArgumentNotValidException，返回字段级错误信息。
3. 补充校验失败的接口测试，确认错误码与提示文案一致。`,
  },
  {
    id: 'pagination-optimization',
    title: '分页查询优化',
    categoryId: 'backend',
    tagIds: ['database', 'performance'],
    updatedAt: '11-24 10:05',
    content: `用户列表分页在数据量超过 10 万后明显变慢，请完成以下优化：
1. 检查当前 count 查询是否可以改成延迟关联，避免全表扫描。
2. 为常用筛选字段补充联合索引，并给出执行计划对比。
3. 将分页返回结构统一为 records / total / page / size。`,
  },
  {
    id: 'user-table-design',
    title: '用户表结构设计',
    categoryId: 'backend',
    tagIds: ['database', 'java'],
    updatedAt: '11-21 15:30',
    content: `设计用户表 sys_user，要求：
1. 主键使用雪花 ID，用户名与邮箱建立唯一索引。
2. 密码字段只存哈希值，预留 status、last_login_at、created_at、updated_at。
3. 输出建表 SQL 与对应的 SQLModel 实体类。`,
  },
  {
    id: 'unified-response',
    title: '统一响应体',
    categoryId: 'backend',
    tagIds: ['dev', 'spring'],
    updatedAt: '11-20 09:50',
    content: `统一后端接口响应结构：
1. 定义 ApiResponse<T>，包含 code、message、data、timestamp 字段。
2. 成功响应提供静态工厂方法 ok()，失败响应统一走业务异常。
3. 前端 axios 响应拦截器直接解包 data，并处理 401 自动跳转登录。`,
  },
  {
    id: 'logging-convention',
    title: '日志记录规范',
    categoryId: 'backend',
    tagIds: ['dev', 'docs'],
    updatedAt: '11-18 17:12',
    content: `为后端补充统一日志规范：
1. Controller 进入与离开打印 debug 日志，禁止输出密码、令牌等敏感字段。
2. 业务异常打印 warn，系统异常打印 error 并携带堆栈。
3. 日志格式统一为「时间 级别 线程 类名 traceId 消息」。`,
  },
  {
    id: 'vue-component-split',
    title: 'Vue 组件拆分',
    categoryId: 'frontend',
    tagIds: ['vue', 'dev'],
    updatedAt: '11-27 10:30',
    content: `将主页面拆分为可复用组件：
1. 按 header / sidebar / list / card 拆分，数据和展示分离。
2. 列表组件只接收 props，不直接访问 store。
3. 抽离分类与标签的类型定义，放到独立的 types 文件。`,
  },
  {
    id: 'search-debounce',
    title: '搜索防抖优化',
    categoryId: 'frontend',
    tagIds: ['vue', 'performance'],
    updatedAt: '11-23 14:12',
    content: `搜索输入框在连续输入时会频繁触发过滤：
1. 使用 useDebounceFn 将过滤延迟 200ms。
2. 空搜索时立即恢复完整列表，不做防抖。
3. 搜索关键词同步到 URL query，刷新后仍能恢复。`,
  },
  {
    id: 'theme-color-adjustment',
    title: '主题色调整',
    categoryId: 'frontend',
    tagIds: ['style', 'palette'],
    updatedAt: '11-22 09:40',
    content: `调整应用的浅色主题：
1. 主色改为蓝色，选中态使用主色的 10% 透明背景。
2. 卡片保持白色，页面底色使用浅灰，边框降低对比度。
3. 所有颜色收敛到 CSS 变量，禁止在组件里写死十六进制色值。`,
  },
  {
    id: 'form-validation-rules',
    title: '表单校验规则',
    categoryId: 'frontend',
    tagIds: ['vue', 'dev'],
    updatedAt: '11-19 16:05',
    content: `完善 Prompt 编辑表单的前端校验：
1. 标题必填，长度 1–100；正文必填，允许 Markdown 原文。
2. 标签最多选择 8 个，分类必选，默认「未分类」。
3. 校验失败时在字段下方展示错误信息，不改变弹窗高度。`,
  },
  {
    id: 'list-scroll-performance',
    title: '列表滚动性能',
    categoryId: 'frontend',
    tagIds: ['vue', 'performance', 'dev'],
    updatedAt: '11-17 11:25',
    content: `Prompt 列表在全量数据下滚动卡顿：
1. 只渲染可视区域内的卡片，避免一次性挂载全部 DOM。
2. 卡片正文默认只显示摘要，展开后再渲染完整 Markdown。
3. 滚动时关闭卡片阴影与过渡动画，停止后恢复。`,
  },
  {
    id: 'main-layout-design',
    title: '主界面布局设计',
    categoryId: 'design',
    tagIds: ['design', 'interaction'],
    updatedAt: '11-26 18:20',
    content: `按桌面端窗口设计主界面：
1. 顶部固定工具栏，左侧分类栏可收起，右侧为 Prompt 列表。
2. 搜索、标签过滤与显示全文开关放在列表上方，状态栏固定在底部。
3. 所有常用操作保留键盘快捷键提示。`,
  },
  {
    id: 'tag-palette',
    title: '标签配色方案',
    categoryId: 'design',
    tagIds: ['design', 'palette'],
    updatedAt: '11-24 15:45',
    content: `为标签定义十种颜色：默认、灰、棕、橙、黄、绿、蓝、紫、粉、红。
1. 浅色主题下使用低饱和背景 + 深色文字 + 同色圆点。
2. 颜色只用于识别，不承担状态语义。
3. 标签名过长时截断，hover 显示完整名称。`,
  },
  {
    id: 'project-readme',
    title: '项目 README 编写',
    categoryId: 'global',
    tagIds: ['docs'],
    updatedAt: '11-23 09:10',
    content: `为 PromptBox 编写 README：
1. 说明这是本地离线的 Prompt 管理工具，数据保存在本机 SQLite。
2. 给出开发环境要求与启动命令，区分前端、后端与桌面壳。
3. 附上目录结构与常见问题。`,
  },
  {
    id: 'git-commit-convention',
    title: 'Git 提交信息规范',
    categoryId: 'global',
    tagIds: ['docs', 'dev'],
    updatedAt: '11-20 17:35',
    content: `统一仓库提交信息：
1. 使用 type(scope): subject 格式，type 取 feat / fix / refactor / docs / chore。
2. subject 使用中文，不超过 50 字，句尾不加句号。
3. 一个提交只做一件事，跨模块修改需要拆分。`,
  },
  {
    id: 'keyboard-shortcuts',
    title: '快捷键方案',
    categoryId: 'uncategorized',
    tagIds: ['interaction', 'dev'],
    updatedAt: '11-27 16:50',
    content: `整理主界面快捷键：
1. Ctrl+K 聚焦搜索，N 新建 Prompt。
2. Enter 编辑当前条目，Esc 关闭弹窗与浮层。
3. Ctrl+Enter 复制并关闭编辑弹窗。`,
  },
  {
    id: 'context-menu-plan',
    title: '右键菜单交互',
    categoryId: 'uncategorized',
    tagIds: ['interaction'],
    updatedAt: '11-22 14:30',
    content: `为 Prompt 卡片增加右键菜单，预留以下操作：
1. 复制正文、编辑、另存为副本。
2. 移动分类、批量选择标签。
3. 删除需要二次确认，并说明不可恢复。`,
  },
  {
    id: 'dark-theme-research',
    title: '深色主题调研',
    categoryId: 'uncategorized',
    tagIds: ['style', 'docs'],
    updatedAt: '11-19 10:15',
    content: `调研深色主题的落地方式：
1. 优先使用 shadcn-vue 的 .dark 变量覆盖，不新增一套组件。
2. 检查标签的十种颜色在深色背景下的对比度。
3. 记录 WebView2 下深色模式与系统主题同步的表现。`,
  },
]
