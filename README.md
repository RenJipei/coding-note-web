# CodingNote - 技术笔记网站

基于 Python + Vue2 + MySQL 开发的个人技术笔记管理平台，支持多级目录、富文本编辑、代码块复制等功能。

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python (Flask) + Flask-SQLAlchemy + PyMySQL |
| 前端 | Vue 2 + Element UI + vue2-editor (Quill.js) |
| 数据库 | MySQL 5.7+ |
| 构建 | Vue CLI |

## 功能特性

- 📁 **多级目录** — 无限层级目录树，支持创建、重命名、删除
- 📝 **笔记管理** — 增删改查，支持搜索
- ✍️ **富文本编辑** — 标题/加粗/列表/颜色/代码块等
- 💻 **代码块复制** — 预览模式下代码块右上角显示复制按钮
- 🔍 **全文搜索** — 按标题和内容关键词搜索
- 👁️ **预览/编辑双模式** — 打开笔记默认预览，点击编辑进入富文本编辑

## 快速启动

### 前置条件

- Python 3.12+
- Node.js 14+
- MySQL 5.7+（默认连接: localhost:3306, root/abc123456）

### 1. 后端启动

```bash
# 进入后端目录
cd backend

# 安装依赖
pip install -r requirements.txt

# 初始化数据库（自动创建 coding_note 库和表）
python init_db.py

# 启动服务（默认 http://localhost:5000）
set PYTHONIOENCODING=utf-8
python app.py
```

> Windows 下需要设置 `PYTHONIOENCODING=utf-8` 避免控制台输出乱码。

### 2. 前端构建

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 开发模式（带热更新）
npm run serve

# 生产构建
npm run build
```

> 构建后的 `dist/` 目录会自动被 Flask 后端识别并作为静态文件提供。
> 如果修改了前端代码，需要重新 `npm run build` 然后重启后端。

### 一键启动（Windows）

直接双击运行 `start.bat` 即可同时完成构建和启动。

## 数据库配置

默认数据库连接在 `backend/config.py` 中配置：

```python
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'abc123456',
    'database': 'coding_note',
    'charset': 'utf8mb4'
}
```

## 项目结构

```
CodingNoteWeb/
├── backend/
│   ├── app.py              # Flask 主程序（API + 静态文件服务）
│   ├── models.py           # 数据库模型
│   ├── config.py           # 数据库配置
│   ├── init_db.py          # 数据库初始化脚本
│   └── requirements.txt    # Python 依赖
├── frontend/
│   ├── src/
│   │   ├── App.vue         # 主组件（目录树 + 编辑器 + 搜索）
│   │   ├── main.js         # 入口
│   │   └── api/index.js    # Axios API 封装
│   ├── package.json
│   └── vue.config.js       # Vue CLI 配置
├── start.bat               # Windows 一键启动脚本
└── README.md
```

## API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/tree | 获取完整目录树（含笔记） |
| GET | /api/directories | 获取目录列表 |
| POST | /api/directories | 创建目录 |
| PUT | /api/directories/:id | 更新目录名 |
| DELETE | /api/directories/:id | 删除目录（级联） |
| GET | /api/notes | 获取笔记列表（支持 ?directory_id= 筛选） |
| GET | /api/notes/:id | 获取单篇笔记 |
| POST | /api/notes | 创建笔记 |
| PUT | /api/notes/:id | 更新笔记 |
| DELETE | /api/notes/:id | 删除笔记 |
| GET | /api/notes/search | 搜索笔记（?keyword=） |
| PUT | /api/notes/:id/move | 移动笔记到其他目录 |
