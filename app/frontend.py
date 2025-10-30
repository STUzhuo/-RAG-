"""
文档问答系统 - Web 界面
基于 Streamlit 构建的交互式问答前端
"""
import streamlit as st
import requests
import time
from typing import Optional, Dict, Any

# 配置
BACKEND_URL = "http://127.0.0.1:8001/ask"
HEALTH_URL = "http://127.0.0.1:8001/health"
ADD_TO_KB_URL = "http://127.0.0.1:8001/add_to_kb"
TIMEOUT = 60

st.set_page_config(
    page_title="文档问答系统",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .question-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #667eea;
        margin: 1rem 0;
    }
    .answer-box {
        background-color: #e8f4f8;
        padding: 1.5rem;
        border-radius: 10px;
        border-left: 4px solid #4CAF50;
        margin: 1rem 0;
    }
    .stButton>button {
        width: 100%;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: bold;
        padding: 0.5rem 2rem;
        border-radius: 10px;
        border: none;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
</style>
""", unsafe_allow_html=True)

def check_backend_health() -> bool:
    """检查后端服务状态"""
    try:
        response = requests.get(HEALTH_URL, timeout=5)
        return response.status_code == 200
    except:
        return False

def get_backend_info() -> Optional[Dict[str, Any]]:
    """获取后端配置信息"""
    try:
        response = requests.get(HEALTH_URL, timeout=5)
        if response.status_code == 200:
            return response.json()
    except:
        pass
    return None

def send_question(question: str) -> tuple[bool, dict, str]:
    """发送问题到后端并返回结果"""
    try:
        payload = {"question": question}
        response = requests.post(
            BACKEND_URL, 
            json=payload, 
            timeout=TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            return True, data, ""
        else:
            return False, {}, f"服务器错误 ({response.status_code}): {response.text}"
            
    except requests.exceptions.Timeout:
        return False, {}, "请求超时,请稍后重试"
    except requests.exceptions.ConnectionError:
        return False, {}, "无法连接到后端服务,请确保后端已启动"
    except Exception as e:
        return False, {}, f"发生错误: {str(e)}"

def add_to_knowledge_base(question: str, answer: str, category: str = "用户问答") -> tuple[bool, str]:
    """将问答对加入知识库"""
    try:
        payload = {
            "question": question,
            "answer": answer,
            "category": category
        }
        response = requests.post(
            ADD_TO_KB_URL,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == "success":
                return True, "✅ 已成功加入知识库!"
            else:
                return False, f"❌ {data.get('message', '未知错误')}"
        else:
            return False, f"服务器错误 ({response.status_code})"
            
    except Exception as e:
        return False, f"加入知识库失败: {str(e)}"

with st.sidebar:
    st.markdown("### ⚙️ 系统信息")
    
    if check_backend_health():
        st.success("🟢 后端在线")
        info = get_backend_info()
        if info:
            st.markdown(f"""
            - **状态**: {info.get('status', 'unknown')}
            - **知识库**: {info.get('knowledge_base', 'N/A')}
            - **LLM**: {info.get('llm_model', 'N/A')}
            - **Embedding**: {info.get('embedding_model', 'N/A')[:30]}...
            """)
    else:
        st.error("🔴 后端离线")
    
    st.markdown("---")
    
    st.markdown("### 📖 使用说明")
    st.markdown("""
    1. 输入框输入问题
    2. 点击提交按钮
    3. 系统检索并生成回答
    4. 查看历史问答记录
    """)
    
    st.markdown("---")
    
    if st.button("🗑️ 清空历史记录", use_container_width=True):
        st.session_state.messages = []
        st.session_state.question_count = 0
        st.success("历史记录已清空")
        st.rerun()

st.markdown("""
<div class="main-header">
    <h1>📚 文档问答系统</h1>
    <p>基于 RAG 技术的智能检索与问答</p>
</div>
""", unsafe_allow_html=True)

backend_status = check_backend_health()
backend_info = get_backend_info()

if backend_status:
    st.success("✅ 后端服务在线")
    if backend_info:
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("服务状态", backend_info.get("status", "unknown"))
        with col2:
            st.metric("知识库", backend_info.get("knowledge_base", "N/A"))
        with col3:
            st.metric("LLM 模型", backend_info.get("llm_model", "N/A"))
else:
    st.error("❌ 后端服务离线")
    st.warning("请先启动后端服务: `uvicorn app.main:app --port 8001`")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "question_count" not in st.session_state:
    st.session_state.question_count = 0

st.markdown("### 💬 向知识库提问")

with st.form(key="question_form", clear_on_submit=True):
    question = st.text_area(
        "请输入你的问题:",
        placeholder="请输入您的问题...",
        height=100,
        key="question_input"
    )
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        submit_button = st.form_submit_button("🚀 提交问题", use_container_width=True)

if submit_button and question.strip():
    st.session_state.question_count += 1
    
    st.markdown('<div class="question-box">', unsafe_allow_html=True)
    st.markdown(f"**📝 你的问题 #{st.session_state.question_count}:**")
    st.write(question)
    st.markdown('</div>', unsafe_allow_html=True)
    
    with st.spinner("正在检索知识库..."):
        success, response_data, error_msg = send_question(question)
    
    if success:
        answer = response_data.get("answer", "未能获取答案")
        sources = response_data.get("sources", [])
        
        st.markdown('<div class="answer-box">', unsafe_allow_html=True)
        st.markdown("**💡 回答:**")
        st.write(answer)
        st.markdown('</div>', unsafe_allow_html=True)
        
        if sources:
            st.markdown("---")
            st.markdown(f"**📚 参考来源 ({len(sources)} 个文档):**")
            
            for i, source in enumerate(sources, 1):
                with st.expander(f"📄 来源 {i}: {source['source_file']} (第{source['page_num']}页)"):
                    st.text(source['content'][:300] + "..." if len(source['content']) > 300 else source['content'])
        
        st.session_state.messages.append({
            "question": question,
            "answer": answer,
            "sources": sources,
            "timestamp": time.time()
        })
        
        col1, col2, col3 = st.columns(3)
        with col1:
            if st.button("👍 回答有帮助", key=f"helpful_{st.session_state.question_count}"):
                st.success("感谢反馈!")
        with col2:
            if st.button("💾 加入知识库", key=f"add_kb_{st.session_state.question_count}"):
                with st.spinner("正在加入知识库..."):
                    success_kb, msg_kb = add_to_knowledge_base(question, answer)
                if success_kb:
                    st.success(msg_kb)
                else:
                    st.error(msg_kb)
        with col3:
            if st.button("📋 复制答案", key=f"copy_{st.session_state.question_count}"):
                st.info("请手动选择文本复制")
    else:
        st.error(f"❌ {error_msg}")

elif submit_button and not question.strip():
    st.warning("⚠️ 请输入问题后再提交")

if st.session_state.messages:
    st.markdown("---")
    st.markdown("### 📚 历史问答记录")
    
    with st.expander(f"查看全部 {len(st.session_state.messages)} 条历史记录", expanded=False):
        for i, msg in enumerate(reversed(st.session_state.messages)):
            st.markdown(f"**问题 {len(st.session_state.messages) - i}:** {msg['question']}")
            st.info(f"**回答:** {msg['answer']}")
            
            if 'sources' in msg and msg['sources']:
                st.markdown(f"*来源: {len(msg['sources'])} 个文档*")
            
            st.markdown("---")