@echo off
chcp 65001 >nul
echo ========================================
echo 文档处理脚本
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
echo [1/2] 激活虚拟环境...
call venv\Scripts\activate.bat

REM 检查 docs 目录
if not exist "docs\" (
    echo [错误] 未找到 docs 目录
    echo 正在创建...
    mkdir docs
    echo.
    echo 请将 PDF 文档放入 docs\ 目录后重新运行此脚本
    pause
    exit /b 1
)

REM 检查是否有 PDF 文件
dir /s /b docs\*.pdf >nul 2>&1
if %errorlevel% neq 0 (
    echo [错误] docs 目录中未找到 PDF 文件
    echo 请将 PDF 文档放入 docs\ 目录
    pause
    exit /b 1
)

echo [2/2] 开始处理文档...
echo.
python scripts/ingest_data.py

echo.
if %errorlevel% equ 0 (
    echo ========================================
    echo 文档处理完成!
    echo ========================================
    echo 向量数据库已生成: chroma_db\
    echo.
    echo 下一步: 运行 start.bat 启动系统
) else (
    echo ========================================
    echo 处理失败!
    echo ========================================
    echo 请检查错误信息
)
echo.
pause
