"""
RAG 文档问答系统
基于向量检索和大语言模型的智能问答服务
"""
import os
os.environ['HF_HUB_ENABLE_HF_TRANSFER'] = '0'
os.environ['SAFETENSORS_FAST_GPU'] = '1'

from fastapi import FastAPI
from pydantic import BaseModel
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnablePassthrough, RunnableParallel
from langchain_core.output_parsers import StrOutputParser

# 配置参数
DB_PATH = "chroma_db/"
EMBEDDING_MODEL = "BAAI/bge-base-zh-v1.5"
LLM_MODEL = "qwen:4b"

# 启动加载
print("="*60)
print("系统正在启动...")
print("="*60)

print("[1/4] 加载 Embedding 模型...")
embedding_function = HuggingFaceEmbeddings(
    model_name=EMBEDDING_MODEL,
    model_kwargs={'device': 'cpu'},
    encode_kwargs={'normalize_embeddings': True}
)
print("Embedding 模型加载完成")

print("[2/4] 加载向量知识库...")
vector_db = Chroma(
    persist_directory=DB_PATH,
    embedding_function=embedding_function
)
print("知识库加载完成")

print("[3/4] 连接 LLM...")
llm = Ollama(
    model=LLM_MODEL,
    temperature=0.7,
    num_predict=2048,
    top_k=40,
    top_p=0.9,
    repeat_penalty=1.1,
    stop=None,
)
print("LLM 连接成功")

print("[4/4] 构建 RAG 检索链...")
retriever = vector_db.as_retriever(search_kwargs={"k": 5})

# RAG 提示词模板
template = """你是一个专业的知识助手,擅长详细解释和深入分析。

请根据以下知识库内容详细回答用户的问题。

要求:
1. 回答详细全面,至少300字
2. 使用分点分段形式
3. 适当举例说明
4. 基于知识库内容作答
5. 如无相关内容则明确说明

知识库内容:
{context}

用户提问:
{question}

详细回答:
"""

prompt = PromptTemplate.from_template(template)

def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

# 构建 RAG 链
retrieval_chain = RunnableParallel(
    {
        "context": retriever | format_docs,
        "question": RunnablePassthrough(),
        "context_docs": retriever
    }
)

generation_chain = (
    retrieval_chain
    | prompt
    | llm
    | StrOutputParser()
)

rag_chain = RunnableParallel(
    {
        "answer": generation_chain,
        "context_docs": retrieval_chain | (lambda x: x['context_docs'])
    }
)

print("RAG 链构建完成")
print("="*60)
print("文档问答系统后端启动成功")
print(f"向量库路径: {DB_PATH}")
print(f"LLM 模型: {LLM_MODEL}")
print("="*60)

# 创建 FastAPI 应用
app = FastAPI(
    title="文档问答系统",
    description="基于RAG技术的智能问答API",
    version="1.0.0"
)

# 数据模型
class QueryRequest(BaseModel):
    question: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "这是一个示例问题"
            }
        }

class AddToKBRequest(BaseModel):
    question: str
    answer: str
    category: str = "用户问答"
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "什么是机器学习?",
                "answer": "机器学习是人工智能的一个分支...",
                "category": "用户问答"
            }
        }

class SourceDoc(BaseModel):
    content: str
    source_file: str
    page_num: int

class QueryResponse(BaseModel):
    question: str
    answer: str
    sources: list[SourceDoc]
    
@app.post("/ask", response_model=QueryResponse, summary="智能问答")
def ask_question(request: QueryRequest):
    """
    基于知识库回答问题并返回来源文档
    """
    print(f"收到提问: {request.question}")
    
    result = rag_chain.invoke(request.question)
    
    answer = result.get("answer", "未能生成答案")
    context_docs = result.get("context_docs", [])
    
    sources = []
    for doc in context_docs:
        sources.append(SourceDoc(
            content=doc.page_content[:500],
            source_file=doc.metadata.get('source', '未知来源'),
            page_num=doc.metadata.get('page', -1) + 1
        ))
    
    print(f"回答生成完成,返回 {len(sources)} 个来源")
    
    return QueryResponse(
        question=request.question,
        answer=answer,
        sources=sources
    )

@app.get("/", summary="服务状态")
def read_root():
    return {
        "service": "文档问答系统",
        "status": "running",
        "version": "1.0.0",
        "description": "基于 RAG 技术的智能问答",
        "endpoints": {
            "ask": "POST /ask - 提问接口",
            "docs": "GET /docs - API 文档",
            "health": "GET /health - 健康检查"
        }
    }

@app.get("/health", summary="健康检查")
def health_check():
    return {
        "status": "healthy",
        "knowledge_base": DB_PATH,
        "embedding_model": EMBEDDING_MODEL,
        "llm_model": LLM_MODEL
    }

@app.post("/add_to_kb", summary="加入知识库")
def add_to_knowledge_base(request: AddToKBRequest):
    """
    将问答对加入向量知识库供后续检索
    """
    try:
        from langchain_core.documents import Document
        
        qa_content = f"""问题: {request.question}

回答: {request.answer}

分类: {request.category}
"""
        
        doc = Document(
            page_content=qa_content,
            metadata={
                "source": f"用户问答/{request.category}",
                "type": "qa_pair",
                "question": request.question,
                "category": request.category,
                "page": 0
            }
        )
        
        vector_db.add_documents([doc])
        
        print(f"已将问答对加入知识库: {request.question[:50]}...")
        
        return {
            "status": "success",
            "message": "问答对已成功加入知识库",
            "question": request.question,
            "category": request.category
        }
        
    except Exception as e:
        print(f"加入知识库失败: {str(e)}")
        return {
            "status": "error",
            "message": f"加入知识库失败: {str(e)}"
        }