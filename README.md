# PromptBox

> 基于 pywebview + Vue 3 的本地桌面 Prompt 管理工具

## 项目介绍

PromptBox 是一个单用户、完全离线的桌面提示词管理工具。使用 pywebview 原生窗口承载 Vue 3 前端，Python 本地后端负责窗口生命周期与 SQLite 持久化，前后端通过 pywebview JS API 通信。

- **提示词管理**：按分类与标签组织 Prompt，支持 Markdown 正文、全文展示、搜索、复制与另存为。
- **桌面体验**：无系统标题栏的自绘窗口，支持双主题切换。

## 项目截图

### 主界面

| 亮色主题 | 暗色主题 |
| --- | --- |
| ![主界面-亮色](img/主界面-light.png) | ![主界面-暗色](img/主界面-dark.png) |

### Prompt 编辑

![Prompt 编辑](img/编辑弹窗-dark.png)

## 功能特性

### Prompt 管理

- 新建 / 编辑 / 删除 Prompt，删除需二次确认
- 卡片展示正文、更新时间与标签，可切换全文 / 摘要模式
- 一键复制正文，或按 `Ctrl+C` 复制当前选中卡片
- 另存为同名标题追加「副本」
- 列表按更新时间倒序，首屏初始加载 8 条，走滚动加载
- 搜索匹配标题、正文与标签名

### 分类与标签

- 分类侧栏支持内联新建、重命名与删除；「全部」仅作筛选，「未分类」为系统分类
- 删除分类会级联删除其下全部 Prompt，空分类直接删除，有数据时二次确认
- 侧栏可收起，收起后鼠标悬停左缘浮出抽屉
- 标签在编辑弹窗内创建、改名、改色与删除，提供 10 种颜色
- 标签与 Prompt 为多对多关系；删除标签只解除关联，不影响 Prompt 本体

### 编辑与主题

- Milkdown（Crepe）Markdown 编辑器，实时渲染，正文采用 Typora 风格排版
- Markdown / TXT 双模式共用同一份正文
- 亮 / 暗主题切换，偏好写入 localStorage，原生窗口边框跟随主题
- 保存 / 另存为按钮会自动复制正文并关闭弹窗
- 快捷键：
  - 主界面：`Ctrl+K` 搜索、`N` 新建、`Ctrl+C` 复制选中卡片
  - 编辑器：`Ctrl+S` 保存、`Ctrl+Shift+S` 另存为、`Ctrl+Shift+C` 保存并复制、`Ctrl+Alt+S` 另存为并复制、`Esc` 关闭

### 桌面窗口

- 无系统标题栏，顶部标题栏由前端自绘，支持拖动、双击最大化与窗口按钮
- 四边四角透明手柄实现原生八向缩放，保留 Windows 窗口过渡动画与贴边行为
- 单实例运行：重复启动只唤起已有窗口，不创建新窗口

### 数据存储

- SQLite 单文件，4 张表：`tb_category` / `tb_prompt` / `tb_tag` / `tb_prompt_tag`
- 开发、测试与正式三种运行模式使用相互独立的数据目录

## 技术栈

| 端 | 主要技术 |
| --- | --- |
| 桌面壳 | Python 3.12、pywebview 6.2、uv |
| 前端 | Vue 3.5、Vite 8、TypeScript 6、Pinia 4、Vue Router 5、shadcn-vue、Tailwind CSS 4、Milkdown Crepe 7、vue-draggable-plus、pnpm |
| 数据存储 | SQLite 3、SQLModel 0.0.50（SQLAlchemy 2.x） |
| 打包发布 | PyInstaller 6（oneDir） |

## 目录结构

### 仓库根目录

```text
PromptBox/
├── backend/                     # Python 本地后端
├── frontend/                    # Vue 3 前端
├── sql/                         # Mock 数据（data.sql）
└── LICENSE
```

### 后端 backend/

```text
backend/
├── src/backend/
│   ├── api/                     # pywebview JS API（category / prompt / tag / window）
│   ├── core/                    # 配置、数据库、日志、单实例
│   ├── dao/                     # 数据库读写
│   ├── entity/
│   │   ├── model/               # SQLModel 表模型
│   │   ├── dto/                 # 前端入参
│   │   └── vo/                  # 返回前端的数据
│   ├── service/                 # 业务规则与事务边界
│   ├── __init__.py
│   └── main.py                  # 应用入口：初始化数据库、创建窗口
├── assets/                      # 应用图标
├── launcher.py                  # PyInstaller 入口
├── PromptBox.spec               # PyInstaller 配置
├── build.ps1                    # 打包脚本
├── pyproject.toml               # uv 项目配置
└── uv.lock
```

### 前端 frontend/

```text
frontend/
├── src/
│   ├── api/                     # JS API 调用封装与字段映射
│   ├── components/
│   │   ├── category/            # 分类侧栏
│   │   ├── layout/              # 自绘标题栏、顶栏、状态栏、缩放手柄
│   │   ├── prompt/              # 列表、卡片、工具栏、编辑弹窗
│   │   ├── tag/                 # 标签选择器与标签徽章
│   │   └── ui/                  # shadcn-vue 组件
│   ├── composables/             # 主题等组合式函数
│   ├── data/                    # 领域类型与浏览器 mock 种子
│   ├── lib/                     # 窗口控制、代码高亮主题
│   ├── router/                  # hash 路由
│   ├── stores/                  # Pinia 状态（分类 / 标签 / Prompt）
│   ├── styles/                  # Tailwind、主题变量、Milkdown 主题
│   ├── types/                   # pywebview 类型扩展
│   ├── util/                    # 桥接适配、时间、剪贴板
│   ├── views/MainView.vue       # 主界面
│   ├── App.vue
│   └── main.ts
├── public/                      # 静态资源
├── index.html                   # SPA 入口
├── components.json              # shadcn-vue 配置
├── package.json                 # 依赖与脚本
└── vite.config.ts               # Vite 配置
```

## 快速开始

### 环境要求

- Windows 10 / 11（需要 WebView2 运行时，Windows 11 已自带）
- Python 3.12
- uv
- Node.js `^22.18.0 || >=24.12.0`
- pnpm

### 1. 安装依赖

```bash
# 后端
cd backend
uv sync

# 前端
cd ../frontend
pnpm install
```

### 2. 启动开发环境

先启动前端 Vite，再启动后端桌面窗口，分别在两个终端中执行：

#### 前端

```bash
cd frontend
pnpm dev
```

#### 后端

```bash
cd backend
uv run backend
```

- 前端开发服务：`http://127.0.0.1:8000`（固定端口）
- 后端以 dev 模式加载该地址并打开桌面窗口，同时开启 WebView2 远程调试端口 `9222`
- 修改前端走 Vite HMR，无需重启应用；修改后端需重启 `uv run backend`
- 纯浏览器打开前端时没有 pywebview 桥接，开发环境会回退到内存 Mock 数据，仅用于 UI 调试
- 后端配置集中在 `backend/src/backend/core/config.py`，运行时不读取环境变量；窗口尺寸、CDP 端口、Vite 地址与数据目录都在这里调整

### 3. 初始化数据

- 首次启动自动建表，源码运行的数据库位于 `backend/data.db`
- 删除该文件后重启即可重置数据库（只会重新建表）
- 导入仓库的 `sql/data.sql` 提供示例数据，可重复导入：脚本会先清空四张表，再写入显式主键

- 重新启动应用即可看到示例数据。

### 4. 生产构建与打包

#### 预览生产构建

```bash
cd frontend
pnpm build
```

随后临时将 `backend/src/backend/core/config.py` 的 `DEBUG` 改为 `False`，再启动后端。此时 pywebview 内置服务会加载 `frontend/dist/index.html`，不依赖 Vite。

#### 打包应用

```powershell
cd backend
.\build.ps1          # 正式版：dist\PromptBox\
.\build.ps1 -Test    # 测试版：dist\PromptBoxTest\
```

- 脚本会自动先执行 `pnpm build`，再调用 PyInstaller
- 正式版运行数据写入当前用户的 `%LOCALAPPDATA%\PromptBox\`
- 测试版的数据、日志与 WebView2 目录位于 exe 同级，便于直接验证打包效果

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。Copyright (c) 2026 607163943.
