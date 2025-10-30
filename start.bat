@echo off
chcp 65001 >nul
echo ========================================
echo 文档问答系统启动脚本
echo ========================================
echo.

REM 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo [错误] 未找到虚拟环境
    echo 请先运行: python -m venv venv
    pause
    exit /b 1
)

REM 激活虚拟环境
echo [1/4] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查 Ollama 服务
echo [2/4] 检查 Ollama 服务...
ollama list >nul 2>&1
if %errorlevel% neq 0 (
    echo [警告] Ollama 服务未运行
    echo 正在启动 Ollama...
    start /B ollama serve
    timeout /t 3 >nul
)

REM 启动后端
echo [3/4] 启动后端服务 (端口 8001)...
start "文档问答系统-后端" cmd /k "call venv\Scripts\activate.bat && uvicorn app.main:app --host 127.0.0.1 --port 8001"
timeout /t 3 >nul

REM 启动前端
echo [4/4] 启动前端界面 (端口 8502)...
timeout /t 2 >nul
start "文档问答系统-前端" cmd /k "call venv\Scripts\activate.bat && streamlit run app/frontend.py --server.port 8502"

echo.
echo ========================================
echo 系统启动完成!
echo ========================================
echo 后端服务: http://localhost:8001
echo API 文档: http://localhost:8001/docs
echo 前端界面: http://localhost:8502
echo ========================================
echo.
echo 提示: 前端界面会在浏览器自动打开
echo      关闭此窗口不会停止服务
echo      若需停止服务,请关闭对应的终端窗口
echo.
pause
