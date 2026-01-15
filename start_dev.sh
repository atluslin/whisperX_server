#!/bin/bash

# 颜色定义
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "========================================"
echo "WhisperX API 开发模式启动脚本"
echo "========================================"
echo ""

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo -e "${RED}[错误] 未找到虚拟环境！${NC}"
    echo "请先运行: python -m venv venv"
    echo ""
    exit 1
fi

echo -e "${GREEN}[1/2] 激活虚拟环境...${NC}"
source venv/bin/activate

echo -e "${GREEN}[2/2] 启动开发服务器...${NC}"
echo ""
echo "----------------------------------------"
echo -e "${BLUE}开发模式特性:${NC}"
echo "  - 自动重载 (修改代码自动重启)"
echo "  - 监听地址: 0.0.0.0:8000"
echo "  - Web界面: http://localhost:8000"
echo "  - API文档: http://localhost:8000/docs"
echo "----------------------------------------"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

# 启动开发服务器，监听 0.0.0.0，启用自动重载
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

echo ""
echo "服务已停止"
