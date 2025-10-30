#!/bin/bash

echo "========================================"
echo "文档问答系统启动脚本"
echo "========================================"
echo ""

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "[错误] 未找到虚拟环境"
    echo "请先运行: python -m venv venv"
    exit 1
fi

# 激活虚拟环境
echo "[1/4] 激活虚拟环境..."
source venv/bin/activate

# 检查 Ollama 服务
echo "[2/4] 检查 Ollama 服务..."
if ! ollama list &> /dev/null; then
    echo "[警告] Ollama 服务未运行"
    echo "请手动启动: ollama serve"
    exit 1
fi

# 启动后端
echo "[3/4] 启动后端服务 (端口 8001)..."
uvicorn app.main:app --host 127.0.0.1 --port 8001 &
BACKEND_PID=$!
sleep 3

# 启动前端
echo "[4/4] 启动前端界面 (端口 8502)..."
streamlit run app/frontend.py --server.port 8502 &
FRONTEND_PID=$!

echo ""
echo "========================================"
echo "系统启动完成!"
echo "========================================"
echo "后端服务: http://localhost:8001"
echo "API 文档: http://localhost:8001/docs"
echo "前端界面: http://localhost:8502"
echo "========================================"
echo ""
echo "后端进程 PID: $BACKEND_PID"
echo "前端进程 PID: $FRONTEND_PID"
echo ""
echo "停止服务:"
echo "  kill $BACKEND_PID $FRONTEND_PID"
echo "或按 Ctrl+C"
echo ""

# 等待用户中断
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo '服务已停止'; exit" INT TERM

wait
