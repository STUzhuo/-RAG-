"""
文档处理脚本
将 PDF 文档转换为向量数据库
"""
import os
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings

DOCS_PATH = "docs/"
DB_PATH = "chroma_db/"
EMBEDDING_MODEL = "BAAI/bge-base-zh-v1.5"

print("文档处理系统")
print(f"正在加载 Embedding 模型: {EMBEDDING_MODEL}...")
embedding_function = HuggingFaceEmbeddings(
    model_name=EMBEDDING_MODEL,
    model_kwargs={'device': 'cpu'},
    encode_kwargs={'normalize_embeddings': True}
)
print("Embedding 模型加载完成")

print(f"正在扫描 {DOCS_PATH} 目录...")
loader = DirectoryLoader(DOCS_PATH, glob="**/*.pdf", loader_cls=PyPDFLoader, show_progress=True)
documents = loader.load()
if not documents:
    print(f"错误: 在 {DOCS_PATH} 未找到 PDF 文件")
    print(f"请将 PDF 文档放入 {DOCS_PATH} 目录")
    exit()
print(f"成功加载 {len(documents)} 个 PDF 页面")

print("正在切分文档...")
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,
    chunk_overlap=200
)
texts = text_splitter.split_documents(documents)
print(f"文档已切分为 {len(texts)} 个片段")

print(f"正在构建向量数据库...")
print(f"存储路径: {DB_PATH}")
db = Chroma.from_documents(
    texts, 
    embedding_function, 
    persist_directory=DB_PATH
)
print("向量数据库构建完成")

print("\n验证数据库...")
db_verify = Chroma(
    persist_directory=DB_PATH, 
    embedding_function=embedding_function
)

query = "测试查询"
try:
    retrieved_docs = db_verify.similarity_search(query, k=2)
    
    if retrieved_docs:
        print(f"验证成功! 检索到 {len(retrieved_docs)} 个相关片段:\n")
        for i, doc in enumerate(retrieved_docs):
            source = doc.metadata.get('source', '未知来源')
            page = doc.metadata.get('page', '未知页码')
            print(f"[{i+1}] 来源: {source} (第{page}页)")
            print(f"    内容: {doc.page_content[:150]}...\n")
    else:
        print("警告: 验证查询未返回结果")
        
except Exception as e:
    print(f"验证出错: {e}")

print("="*60)
print("数据库构建完成")
print(f"- 处理文档: {len(documents)} 页")
print(f"- 知识块数: {len(texts)} 个")
print(f"- 存储位置: {DB_PATH}")
print("\n启动服务: uvicorn app.main:app --reload")
print("="*60)