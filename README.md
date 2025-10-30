# 文档问答系统

基于 RAG 技术的智能文档检索与问答平台

## 功能特性

- 📚 **文档处理**: 自动解析和向量化 PDF 文档
- 🔍 **智能检索**: 基于语义相似度的精准匹配
- 💡 **智能问答**: 结合检索结果生成准确回答
- 📄 **来源追溯**: 显示答案来源的具体文档和页码
- 🌐 **Web 界面**: 友好的交互式问答界面
- 💾 **知识累积**: 支持将优质问答加入知识库

## 技术栈

- **后端**: FastAPI + LangChain + ChromaDB
- **前端**: Streamlit
- **Embedding**: BAAI/bge-base-zh-v1.5 (中文优化)
- **LLM**: Ollama + qwen:4b
- **向量库**: ChromaDB (本地存储)

## 快速开始

### 环境要求

- Python 3.11+
- 8GB+ RAM
- 10GB 磁盘空间

### 安装步骤

1. **安装 Ollama 并下载模型**

```bash
# 访问 https://ollama.com 下载安装 Ollama
ollama pull qwen:4b
```

2. **安装 Python 依赖**

```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt
```

3. **处理文档**

将 PDF 文档放入 `docs/` 目录,然后运行:

```bash
python scripts/ingest_data.py
```

4. **启动服务**

启动后端:
```bash
uvicorn app.main:app --port 8001
```

启动前端 (新终端):
```bash
streamlit run app/frontend.py --server.port 8502
```

5. **访问系统**

打开浏览器访问: `http://localhost:8502`

## 项目结构

```
.
├── app/
│   ├── main.py          # FastAPI 后端服务
│   └── frontend.py      # Streamlit 前端界面
├── scripts/
│   └── ingest_data.py   # 文档处理脚本
├── docs/                # PDF 文档目录
├── chroma_db/           # 向量数据库
├── requirements.txt     # Python 依赖
└── 部署指南.md          # 详细部署文档
```

## 使用说明

### 1. 添加文档

将 PDF 文件放入 `docs/` 目录,运行处理脚本:

```bash
python scripts/ingest_data.py
```

### 2. 提问

在 Web 界面输入问题,系统会:
1. 检索相关文档片段
2. 将片段作为上下文提供给 LLM
3. 生成基于文档的准确回答
4. 显示答案来源文档

### 3. 加入知识库

对于有价值的问答,点击"加入知识库"按钮,系统会将该问答对加入向量库,提升后续检索效果。

## 配置说明

### 后端配置 (app/main.py)

```python
DB_PATH = "chroma_db/"                    # 向量库路径
EMBEDDING_MODEL = "BAAI/bge-base-zh-v1.5" # Embedding 模型
LLM_MODEL = "qwen:4b"                     # LLM 模型
```

### 前端配置 (app/frontend.py)

```python
BACKEND_URL = "http://127.0.0.1:8001/ask" # 后端地址
TIMEOUT = 60                               # 请求超时
```

### 文档处理配置 (scripts/ingest_data.py)

```python
DOCS_PATH = "docs/"       # 文档目录
chunk_size = 1000         # 文档片段大小
chunk_overlap = 200       # 片段重叠长度
```

## API 接口

### POST /ask

提交问题并获取答案

**请求**:
```json
{
  "question": "你的问题"
}
```

**响应**:
```json
{
  "question": "你的问题",
  "answer": "基于文档生成的答案",
  "sources": [
    {
      "content": "相关文档内容",
      "source_file": "文档路径",
      "page_num": 页码
    }
  ]
}
```

### GET /health

健康检查

**响应**:
```json
{
  "status": "healthy",
  "knowledge_base": "chroma_db/",
  "embedding_model": "BAAI/bge-base-zh-v1.5",
  "llm_model": "qwen:4b"
}
```

### POST /add_to_kb

将问答对加入知识库

**请求**:
```json
{
  "question": "问题",
  "answer": "答案",
  "category": "分类"
}
```

## 性能优化

### GPU 加速

如有 NVIDIA 显卡,可启用 GPU 加速:

```bash
# 安装 GPU 版本 PyTorch
pip install torch --index-url https://download.pytorch.org/whl/cu121

# 修改配置
model_kwargs={'device': 'cuda'}
```

### 调整检索参数

```python
# app/main.py
retriever = vector_db.as_retriever(search_kwargs={"k": 5})  # 调整检索文档数
```

### 调整 LLM 参数

```python
# app/main.py
llm = Ollama(
    model=LLM_MODEL,
    temperature=0.7,      # 控制随机性 (0-1)
    num_predict=2048      # 最大生成长度
)
```

## 常见问题

### Q: 后端启动失败?

A: 检查依赖是否完整安装,端口是否被占用

### Q: Ollama 连接失败?

A: 确保 Ollama 服务已启动 (`ollama serve`),模型已下载 (`ollama list`)

### Q: 文档处理失败?

A: 确认 PDF 文件在 `docs/` 目录,且文件未损坏

### Q: 回答质量不理想?

A: 尝试增加检索文档数 `k`,调整 LLM 参数,或使用更大的模型

## 详细文档

完整部署和配置说明请参考 [部署指南.md](部署指南.md)

## 系统架构

```
用户输入问题
    ↓
前端 (Streamlit)
    ↓
后端 API (FastAPI)
    ↓
向量检索 (ChromaDB + Embedding)
    ↓
上下文构建 (LangChain)
    ↓
LLM 生成 (Ollama)
    ↓
返回答案 + 来源
```

## 许可证

本项目采用 MIT 许可证

---

**版本**: 1.0.0  
**Python**: 3.11+  
**最后更新**: 2024年
