-- PromptBox Mock 数据
-- 生成器：SQLGenerator（独立工具，不参与应用运行）
-- 数据来源：PromptBox/backend/src/backend/seed.py（已迁移到 SQLGenerator）
-- 数量：4 分类 / 15 标签 / 20 Prompt / 43 关联
-- 基准时间：2026-12-05 10:00:00.000000
-- 可重复导入：先清空四张表，再写入显式主键

BEGIN TRANSACTION;

DELETE FROM tb_prompt_tag;
DELETE FROM tb_prompt;
DELETE FROM tb_tag;
DELETE FROM tb_category;

-- 分类
INSERT INTO tb_category (id, name, create_time, update_time) VALUES (1, '后端', '2026-12-05 10:00:00.000000', '2026-12-05 10:00:00.000000');
INSERT INTO tb_category (id, name, create_time, update_time) VALUES (2, '前端', '2026-12-05 10:00:00.000001', '2026-12-05 10:00:00.000001');
INSERT INTO tb_category (id, name, create_time, update_time) VALUES (3, '设计稿', '2026-12-05 10:00:00.000002', '2026-12-05 10:00:00.000002');
INSERT INTO tb_category (id, name, create_time, update_time) VALUES (4, '全局', '2026-12-05 10:00:00.000003', '2026-12-05 10:00:00.000003');

-- 标签
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (1, '开发实现', 'gray', '2026-12-05 10:00:00.000000', '2026-12-05 10:00:00.000000');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (2, 'Spring Security', 'blue', '2026-12-05 10:00:00.000001', '2026-12-05 10:00:00.000001');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (3, 'BCrypt', 'green', '2026-12-05 10:00:00.000002', '2026-12-05 10:00:00.000002');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (4, 'Java', 'yellow', '2026-12-05 10:00:00.000003', '2026-12-05 10:00:00.000003');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (5, 'Spring', 'orange', '2026-12-05 10:00:00.000004', '2026-12-05 10:00:00.000004');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (6, 'JWT', 'purple', '2026-12-05 10:00:00.000005', '2026-12-05 10:00:00.000005');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (7, 'Vue', 'green', '2026-12-05 10:00:00.000006', '2026-12-05 10:00:00.000006');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (8, '数据库', 'brown', '2026-12-05 10:00:00.000007', '2026-12-05 10:00:00.000007');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (9, '性能', 'blue', '2026-12-05 10:00:00.000008', '2026-12-05 10:00:00.000008');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (10, '文档', 'default', '2026-12-05 10:00:00.000009', '2026-12-05 10:00:00.000009');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (11, '样式', 'pink', '2026-12-05 10:00:00.000010', '2026-12-05 10:00:00.000010');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (12, '配色', 'red', '2026-12-05 10:00:00.000011', '2026-12-05 10:00:00.000011');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (13, '设计', 'pink', '2026-12-05 10:00:00.000012', '2026-12-05 10:00:00.000012');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (14, '交互', 'purple', '2026-12-05 10:00:00.000013', '2026-12-05 10:00:00.000013');
INSERT INTO tb_tag (id, name, color, create_time, update_time) VALUES (15, '安全', 'red', '2026-12-05 10:00:00.000014', '2026-12-05 10:00:00.000014');

-- Prompt
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (1, 'JWT 认证迁移', '根据下面要求实现 JWT 认证：
1. 将后端注释掉的 Session 认证改成 JWT 认证，使用 jjwt 依赖，创建 JWT 工具类。
2. 后台前端提供独立的 user.ts 仓库文件，借助 Pinia 持久化插件实现令牌和用户信息存储。
3. 有不确定的操作先向我询问，数据库已启动，前后端可自行启动并调试。', 1, '2026-11-28 14:02:00.000000', '2026-11-28 14:02:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (2, '密码哈希迁移', '根据下面要求将后端密码加密从 MD5 迁移到 HuTool 哈希加密：
1. 调用 BCrypt 类进行哈希加密，采用随机盐。
2. 编写临时测试方法将用户密码更新，调试完成后删除该测试方法。', 1, '2026-11-28 11:20:00.000000', '2026-11-28 11:20:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (3, '接口异常处理', '统一后端异常响应结构，将现有异常枚举按模块拆分，业务异常返回业务码/消息/HTTP 状态码。
1. 拆分通用异常枚举与各模块异常枚举。
2. 全局异常处理器捕获业务异常，直接读取枚举并设置响应内容。', 1, '2026-11-26 09:15:00.000000', '2026-11-26 09:15:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (4, '接口参数校验', '为后端所有 Controller 增加统一的参数校验：
1. 请求 DTO 使用 Jakarta Validation 注解，标注 @NotBlank / @Size / @Pattern。
2. 在全局异常处理器中捕获 MethodArgumentNotValidException，返回字段级错误信息。
3. 补充校验失败的接口测试，确认错误码与提示文案一致。', 1, '2026-11-25 16:40:00.000000', '2026-11-25 16:40:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (5, '分页查询优化', '用户列表分页在数据量超过 10 万后明显变慢，请完成以下优化：
1. 检查当前 count 查询是否可以改成延迟关联，避免全表扫描。
2. 为常用筛选字段补充联合索引，并给出执行计划对比。
3. 将分页返回结构统一为 records / total / page / size。', 1, '2026-11-24 10:05:00.000000', '2026-11-24 10:05:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (6, '用户表结构设计', '设计用户表 sys_user，要求：
1. 主键使用雪花 ID，用户名与邮箱建立唯一索引。
2. 密码字段只存哈希值，预留 status、last_login_at、created_at、updated_at。
3. 输出建表 SQL 与对应的 SQLModel 实体类。', 1, '2026-11-21 15:30:00.000000', '2026-11-21 15:30:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (7, '统一响应体', '统一后端接口响应结构：
1. 定义 ApiResponse<T>，包含 code、message、data、timestamp 字段。
2. 成功响应提供静态工厂方法 ok()，失败响应统一走业务异常。
3. 前端 axios 响应拦截器直接解包 data，并处理 401 自动跳转登录。', 1, '2026-11-20 09:50:00.000000', '2026-11-20 09:50:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (8, '日志记录规范', '为后端补充统一日志规范：
1. Controller 进入与离开打印 debug 日志，禁止输出密码、令牌等敏感字段。
2. 业务异常打印 warn，系统异常打印 error 并携带堆栈。
3. 日志格式统一为「时间 级别 线程 类名 traceId 消息」。', 1, '2026-11-18 17:12:00.000000', '2026-11-18 17:12:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (9, 'Vue 组件拆分', '将主页面拆分为可复用组件：
1. 按 header / sidebar / list / card 拆分，数据和展示分离。
2. 列表组件只接收 props，不直接访问 store。
3. 抽离分类与标签的类型定义，放到独立的 types 文件。', 2, '2026-11-27 10:30:00.000000', '2026-11-27 10:30:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (10, '搜索防抖优化', '搜索输入框在连续输入时会频繁触发过滤：
1. 使用 useDebounceFn 将过滤延迟 200ms。
2. 空搜索时立即恢复完整列表，不做防抖。
3. 搜索关键词同步到 URL query，刷新后仍能恢复。', 2, '2026-11-23 14:12:00.000000', '2026-11-23 14:12:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (11, '主题色调整', '调整应用的浅色主题：
1. 主色改为蓝色，选中态使用主色的 10% 透明背景。
2. 卡片保持白色，页面底色使用浅灰，边框降低对比度。
3. 所有颜色收敛到 CSS 变量，禁止在组件里写死十六进制色值。', 2, '2026-11-22 09:40:00.000000', '2026-11-22 09:40:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (12, '表单校验规则', '完善 Prompt 编辑表单的前端校验：
1. 标题必填，长度 1–100；正文必填，允许 Markdown 原文。
2. 标签最多选择 8 个，分类必选，默认「未分类」。
3. 校验失败时在字段下方展示错误信息，不改变弹窗高度。', 2, '2026-11-19 16:05:00.000000', '2026-11-19 16:05:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (13, '列表滚动性能', 'Prompt 列表在全量数据下滚动卡顿：
1. 只渲染可视区域内的卡片，避免一次性挂载全部 DOM。
2. 卡片正文默认只显示摘要，展开后再渲染完整 Markdown。
3. 滚动时关闭卡片阴影与过渡动画，停止后恢复。', 2, '2026-11-17 11:25:00.000000', '2026-11-17 11:25:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (14, '主界面布局设计', '按桌面端窗口设计主界面：
1. 顶部固定工具栏，左侧分类栏可收起，右侧为 Prompt 列表。
2. 搜索、标签过滤与显示全文开关放在列表上方，状态栏固定在底部。
3. 所有常用操作保留键盘快捷键提示。', 3, '2026-11-26 18:20:00.000000', '2026-11-26 18:20:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (15, '标签配色方案', '为标签定义十种颜色：默认、灰、棕、橙、黄、绿、蓝、紫、粉、红。
1. 浅色主题下使用低饱和背景 + 深色文字 + 同色圆点。
2. 颜色只用于识别，不承担状态语义。
3. 标签名过长时截断，hover 显示完整名称。', 3, '2026-11-24 15:45:00.000000', '2026-11-24 15:45:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (16, '项目 README 编写', '为 PromptBox 编写 README：
1. 说明这是本地离线的 Prompt 管理工具，数据保存在本机 SQLite。
2. 给出开发环境要求与启动命令，区分前端、后端与桌面壳。
3. 附上目录结构与常见问题。', 4, '2026-11-23 09:10:00.000000', '2026-11-23 09:10:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (17, 'Git 提交信息规范', '统一仓库提交信息：
1. 使用 type(scope): subject 格式，type 取 feat / fix / refactor / docs / chore。
2. subject 使用中文，不超过 50 字，句尾不加句号。
3. 一个提交只做一件事，跨模块修改需要拆分。', 4, '2026-11-20 17:35:00.000000', '2026-11-20 17:35:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (18, '快捷键方案', '整理主界面快捷键：
1. Ctrl+K 聚焦搜索，N 新建 Prompt。
2. Enter 编辑当前条目，Esc 关闭弹窗与浮层。
3. Ctrl+Enter 复制并关闭编辑弹窗。', 0, '2026-11-27 16:50:00.000000', '2026-11-27 16:50:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (19, '右键菜单交互', '为 Prompt 卡片增加右键菜单，预留以下操作：
1. 复制正文、编辑、另存为副本。
2. 移动分类、批量选择标签。
3. 删除需要二次确认，并说明不可恢复。', 0, '2026-11-22 14:30:00.000000', '2026-11-22 14:30:00.000000');
INSERT INTO tb_prompt (id, title, content, category_id, create_time, update_time) VALUES (20, '深色主题调研', '调研深色主题的落地方式：
1. 优先使用 shadcn-vue 的 .dark 变量覆盖，不新增一套组件。
2. 检查标签的十种颜色在深色背景下的对比度。
3. 记录 WebView2 下深色模式与系统主题同步的表现。', 0, '2026-11-19 10:15:00.000000', '2026-11-19 10:15:00.000000');

-- Prompt 与标签关联
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (1, 1, 1, '2026-11-28 14:02:00.000000', '2026-11-28 14:02:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (2, 1, 2, '2026-11-28 14:02:00.000000', '2026-11-28 14:02:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (3, 1, 6, '2026-11-28 14:02:00.000000', '2026-11-28 14:02:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (4, 1, 15, '2026-11-28 14:02:00.000000', '2026-11-28 14:02:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (5, 2, 1, '2026-11-28 11:20:00.000000', '2026-11-28 11:20:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (6, 2, 3, '2026-11-28 11:20:00.000000', '2026-11-28 11:20:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (7, 2, 15, '2026-11-28 11:20:00.000000', '2026-11-28 11:20:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (8, 3, 5, '2026-11-26 09:15:00.000000', '2026-11-26 09:15:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (9, 3, 4, '2026-11-26 09:15:00.000000', '2026-11-26 09:15:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (10, 4, 1, '2026-11-25 16:40:00.000000', '2026-11-25 16:40:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (11, 4, 4, '2026-11-25 16:40:00.000000', '2026-11-25 16:40:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (12, 4, 5, '2026-11-25 16:40:00.000000', '2026-11-25 16:40:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (13, 5, 8, '2026-11-24 10:05:00.000000', '2026-11-24 10:05:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (14, 5, 9, '2026-11-24 10:05:00.000000', '2026-11-24 10:05:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (15, 6, 8, '2026-11-21 15:30:00.000000', '2026-11-21 15:30:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (16, 6, 4, '2026-11-21 15:30:00.000000', '2026-11-21 15:30:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (17, 7, 1, '2026-11-20 09:50:00.000000', '2026-11-20 09:50:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (18, 7, 5, '2026-11-20 09:50:00.000000', '2026-11-20 09:50:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (19, 8, 1, '2026-11-18 17:12:00.000000', '2026-11-18 17:12:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (20, 8, 10, '2026-11-18 17:12:00.000000', '2026-11-18 17:12:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (21, 9, 7, '2026-11-27 10:30:00.000000', '2026-11-27 10:30:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (22, 9, 1, '2026-11-27 10:30:00.000000', '2026-11-27 10:30:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (23, 10, 7, '2026-11-23 14:12:00.000000', '2026-11-23 14:12:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (24, 10, 9, '2026-11-23 14:12:00.000000', '2026-11-23 14:12:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (25, 11, 11, '2026-11-22 09:40:00.000000', '2026-11-22 09:40:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (26, 11, 12, '2026-11-22 09:40:00.000000', '2026-11-22 09:40:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (27, 12, 7, '2026-11-19 16:05:00.000000', '2026-11-19 16:05:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (28, 12, 1, '2026-11-19 16:05:00.000000', '2026-11-19 16:05:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (29, 13, 7, '2026-11-17 11:25:00.000000', '2026-11-17 11:25:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (30, 13, 9, '2026-11-17 11:25:00.000000', '2026-11-17 11:25:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (31, 13, 1, '2026-11-17 11:25:00.000000', '2026-11-17 11:25:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (32, 14, 13, '2026-11-26 18:20:00.000000', '2026-11-26 18:20:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (33, 14, 14, '2026-11-26 18:20:00.000000', '2026-11-26 18:20:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (34, 15, 13, '2026-11-24 15:45:00.000000', '2026-11-24 15:45:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (35, 15, 12, '2026-11-24 15:45:00.000000', '2026-11-24 15:45:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (36, 16, 10, '2026-11-23 09:10:00.000000', '2026-11-23 09:10:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (37, 17, 10, '2026-11-20 17:35:00.000000', '2026-11-20 17:35:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (38, 17, 1, '2026-11-20 17:35:00.000000', '2026-11-20 17:35:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (39, 18, 14, '2026-11-27 16:50:00.000000', '2026-11-27 16:50:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (40, 18, 1, '2026-11-27 16:50:00.000000', '2026-11-27 16:50:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (41, 19, 14, '2026-11-22 14:30:00.000000', '2026-11-22 14:30:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (42, 20, 11, '2026-11-19 10:15:00.000000', '2026-11-19 10:15:00.000000');
INSERT INTO tb_prompt_tag (id, prompt_id, tag_id, create_time, update_time) VALUES (43, 20, 10, '2026-11-19 10:15:00.000000', '2026-11-19 10:15:00.000000');

COMMIT;
