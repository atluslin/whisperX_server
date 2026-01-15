@echo off
chcp 65001 >nul
echo ========================================
echo WhisperX API 开发模式启动脚本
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

echo [1/2] 激活虚拟环境...
call venv\Scripts\activate.bat

echo [2/2] 启动开发服务器...
echo.
echo ----------------------------------------
echo 开发模式特性:
echo   - 自动重载 (修改代码自动重启)
echo   - 监听地址: 0.0.0.0:8000
echo   - Web界面: http://localhost:8000
echo   - API文档: http://localhost:8000/docs
echo ----------------------------------------
echo.
echo 按 Ctrl+C 停止服务
echo.

REM 启动开发服务器，监听 0.0.0.0，启用自动重载
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

echo.
echo 服务已停止
pause
