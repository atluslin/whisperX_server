#!/bin/bash

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo "========================================"
echo "WhisperX API 服务启动脚本"
echo "========================================"
echo ""

# 检查虚拟环境
if [ ! -d "venv" ]; then
    echo -e "${RED}[错误] 未找到虚拟环境！${NC}"
    echo "请先运行: python -m venv venv"
    echo ""
    exit 1
fi

# 检查是否已下载模型
if [ ! -d "models/large-v3" ] && [ ! -d "models/medium" ] && [ ! -d "models/small" ]; then
    echo -e "${YELLOW}[警告] 未检测到模型文件！${NC}"
    echo "请先运行: python download_models.py"
    echo ""
    read -p "是否继续启动？(y/N): " continue
    if [ "$continue" != "y" ] && [ "$continue" != "Y" ]; then
        exit 1
    fi
fi

echo -e "${GREEN}[1/3] 激活虚拟环境...${NC}"
source venv/bin/activate

echo -e "${GREEN}[2/3] 检查环境配置...${NC}"
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}[警告] 未找到 .env 文件，使用默认配置${NC}"
    echo "建议复制 .env.example 为 .env 并修改配置"
    echo ""
fi

echo -e "${GREEN}[3/3] 启动服务...${NC}"
echo ""
echo "----------------------------------------"
echo -e "${BLUE}服务信息:${NC}"
echo "  - 监听地址: 0.0.0.0:8000"
echo "  - Web界面: http://localhost:8000"
echo "  - API文档: http://localhost:8000/docs"
echo "  - 健康检查: http://localhost:8000/health"
echo "----------------------------------------"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

# 启动服务，监听 0.0.0.0
uvicorn backend.main:app --host 0.0.0.0 --port 8000

echo ""
echo "服务已停止"
