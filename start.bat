@echo off
chcp 65001 >nul
echo ========================================
echo WhisperX API 服务启动脚本
echo ========================================
echo.

REM 检查虚拟环境
if not exist "venv\Scripts\activate.bat" (
    echo [错误] 未找到虚拟环境！
    echo 请先运行: python -m venv venv
    echo.
    pause
    exit /b 1
)

REM 检查是否已下载模型
if not exist "models\large-v2" (
    if not exist "models\medium" (
        if not exist "models\small" (
            echo [警告] 未检测到模型文件！
            echo 请先运行: python download_models.py
            echo.
            set /p continue="是否继续启动？(y/N): "
            if /i not "%continue%"=="y" (
                exit /b 1
            )
        )
    )
)

echo [1/3] 激活虚拟环境...
call venv\Scripts\activate.bat

echo [2/3] 检查环境配置...
if not exist ".env" (
    echo [警告] 未找到 .env 文件，使用默认配置
    echo 建议复制 .env.example 为 .env 并修改配置
    echo.
)

echo [3/3] 启动服务...
echo.
echo ----------------------------------------
echo 服务信息:
echo   - 监听地址: 0.0.0.0:8000
echo   - Web界面: http://localhost:8000
echo   - API文档: http://localhost:8000/docs
echo   - 健康检查: http://localhost:8000/health
echo ----------------------------------------
echo.
echo 按 Ctrl+C 停止服务
echo.

REM 启动服务，监听 0.0.0.0
uvicorn backend.main:app --host 0.0.0.0 --port 8000

echo.
echo 服务已停止
pause
