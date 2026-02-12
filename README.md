# AI Writing Assistant

基于大模型与 RAG 的论文写作助手：上传 PDF 论文作为参考文献，按多级章节结构交互式撰写内容，支持流式输出与导出 Word。

---

## 功能特性

- **文献管理**：上传 PDF 论文，自动提取文本并存入 Chroma 向量库，支持多数据集（按学科/主题划分）
- **RAG 检索**：选定数据集后，根据提示词检索最相关段落，在参考文献基础上生成内容
- **多级章节**：文档标题 + 多级章节（左子右兄弟树结构），支持增删与层级编辑
- **流式对话**：与 AI 多轮对话，流式打字效果，可原地编辑后再次反馈
- **历史与导出**：对话可保存为历史记录并写入关系库，支持导出为 Word 到本地
- **用户系统**：注册、登录、JWT 认证、个人主页与历史列表

---

## 技术栈

| 层级     | 技术 |
|----------|------|
| 前端     | Vue 3 + TypeScript + Vite + Element Plus + Pinia + Vue Router |
| 业务后端 | FastAPI + SQLAlchemy + MySQL（或 SQLite）+ JWT |
| 算法后端 | FastAPI + OpenAI 兼容 API（如 Kimi/千问等） |
| 向量库   | Chroma（词向量嵌入 + 检索） |
| 文档导出 | docx + file-saver |

---

## 项目结构

```
AI-writing-assistant/
├── frontend/          # Vue 3 前端
│   ├── src/
│   │   ├── components/   # AIHelper、SectionItem、AsideNavBar 等
│   │   ├── pages/       # Index、Login、Register、Test
│   │   ├── request/     # API、axios 封装
│   │   ├── router/
│   │   └── store/
│   └── package.json
├── backend/           # 业务层：用户、上传、历史、反馈转发
│   ├── routers/       # upload, history, apply_collection, feedback
│   ├── utils/         # chroma_utils, embedding_utils, pdf_utils
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── crud.py
│   └── requirements.txt
├── backend_algo/      # 算法层：大模型 chat / chat/stream
│   ├── main.py
│   ├── extract.py
│   └── requirements.txt
├── pdfs/              # 示例 PDF（可选）
├── Algorithm.md       # 算法/实验说明
└── README.md
```

---

## 环境要求

- **系统**：Windows 10/11（或 Linux/macOS）
- **Python**：3.12（推荐使用 Conda 管理）
- **Node.js**：用于前端构建与开发
- **数据库**：MySQL（或使用 backend 自带的 SQLite）
- **Chroma**：向量数据库（随算法层一起启动）

---

## 快速开始

### 1. 数据库配置

若使用 MySQL，请先创建数据库，并修改 `backend/database.py` 中的连接信息（`user`、`password`、`your_database_name`）。若使用 SQLite，无需额外配置。

### 2. 安装依赖

**Python（业务层 + 算法层）：**

```bash
conda create -n fastapi python=3.12
conda activate fastapi

# 业务层
cd backend
pip install -r requirements.txt

# 算法层（与 Chroma、OpenAI 等）
cd ../backend_algo
pip install -r requirements.txt
```

**前端：**

```bash
cd frontend
npm install
```

### 3. 启动服务（需 4 个终端）

**终端 1 - 业务层后端（端口 8080）：**

```bash
conda activate fastapi
cd backend
uvicorn main:app --port 8080
```

**终端 2 - 算法层后端（端口 8001）：**

```bash
conda activate fastapi
cd backend_algo
uvicorn main:app --port 8001
```

**终端 3 - Chroma 向量库（端口 8002）：**

```bash
conda activate fastapi
cd backend_algo
chroma run --path ./data_vector_db --port 8002
```

`data_vector_db` 为向量数据目录名，可改；**端口 8080 / 8001 / 8002 需与前端/后端配置一致，请勿随意修改。**

**终端 4 - 前端：**

```bash
cd frontend
npm run dev
```

控制台会输出本地访问地址（如 `http://localhost:5173`），在浏览器中打开即可。注册、登录后即可使用。

---

## 使用流程简述

1. **选定数据集**：在「指定数据集」中选择文献集合，作为后续检索与写作的参考文献范围。
2. **上传论文**：从本地上传 PDF，填写文档标题；系统会提取文本、做向量嵌入并写入 Chroma。
3. **编辑结构**：输入文档标题与章节标题，可构造多级章节（树形结构）。
4. **撰写与对话**：输入提示词，点击「反馈」，等待 AI 流式回复；可原地编辑内容后再次反馈，实现多轮对话。
5. **保存与导出**：点击「新对话」将当前对话与论文信息写入关系数据库；在历史中可「导出」为 Word 到本地。

---

## 开发说明

- **关系库表**：用户表、论文表、历史记录表（论文与历史均通过用户 ID 关联）。后续可扩展模板表等。
- **主要接口**（业务层）  
  - 用户：登录、注册、认证、个人信息  
  - 上传：PDF 解析、Chroma 嵌入与入库  
  - 历史与论文：生成、列表、导出  
  - 对话：`feedback/stream` 转发算法层流式输出  
  - 文献范围：选择/应用 Chroma collection
- **前端**：`AsideNavBar` 侧边栏；`AIHelper` 管理论文树与对话；`SectionItem` 为树节点组件；多轮对话用 `messages` 数组 + 后端滑动窗口截断控制长度；打字效果与光标由 `typewrittereffect` 等函数处理。

更多细节见各子目录内 `README.md`（如 `backend/README.md`、`backend_algo/README.md`）。

---

## 测试与已知问题

- **测试**：上传《复旦大学保研白皮书》等 PDF，按「保研注意事项」「保研关键时间节点」等子章节写作，输出能正确引用文献；删除子章节（含递归删除）、导出 Word、历史与论文入库均验证通过。
- **已知问题**  
  1. 刷新页面后需重新登录（认证状态未持久化到 localStorage/sessionStorage 等）。  
  2. 上传论文耗时较长，后续可考虑异步任务与进度提示。

---

## 许可证

见项目根目录 [LICENSE](LICENSE) 文件。
