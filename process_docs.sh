#!/bin/bash

echo "========================================"
echo "文档处理脚本"
echo "========================================"
echo ""

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo "[错误] 未找到虚拟环境"
    echo "请先运行: python -m venv venv"
    exit 1
fi

# 激活虚拟环境
echo "[1/2] 激活虚拟环境..."
source venv/bin/activate

# 检查 docs 目录
if [ ! -d "docs" ]; then
    echo "[错误] 未找到 docs 目录"
    echo "正在创建..."
    mkdir -p docs
    echo ""
    echo "请将 PDF 文档放入 docs/ 目录后重新运行此脚本"
    exit 1
fi

# 检查是否有 PDF 文件
if [ -z "$(find docs -name '*.pdf')" ]; then
    echo "[错误] docs 目录中未找到 PDF 文件"
    echo "请将 PDF 文档放入 docs/ 目录"
    exit 1
fi

echo "[2/2] 开始处理文档..."
echo ""
python scripts/ingest_data.py

if [ $? -eq 0 ]; then
    echo ""
    echo "========================================"
    echo "文档处理完成!"
    echo "========================================"
    echo "向量数据库已生成: chroma_db/"
    echo ""
    echo "下一步: 运行 ./start.sh 启动系统"
else
    echo ""
    echo "========================================"
    echo "处理失败!"
    echo "========================================"
    echo "请检查错误信息"
fi
