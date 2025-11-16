@echo off
REM Strix + Monitor 统一启动脚本 (Windows)

setlocal enabledelayedexpansion

set SCRIPT_DIR=%~dp0
set MONITOR_DIR=%SCRIPT_DIR%strix-monitor

if "%1"=="" (
    set CMD=start
) else (
    set CMD=%1
)

echo.
echo.
echo 🦉 Strix + Monitor 启动脚本
echo.

REM 检查Docker
where docker >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Docker 未安装
    exit /b 1
)

if "%CMD%"=="start" (
    echo 🚀 启动 Strix Monitor (开发模式)
    cd /d "%SCRIPT_DIR%"
    docker-compose up -d strix-monitor-backend strix-monitor-frontend
    echo ✅ 启动完成
    echo.
    echo 📍 访问地址:
    echo   前端: http://localhost:5173
    echo   API: http://localhost:8000
) else if "%CMD%"=="production" (
    echo 🚀 启动完整系统 (生产模式)
    cd /d "%SCRIPT_DIR%"
    docker-compose --profile production up -d
    echo ✅ 启动完成
    echo.
    echo 📍 访问地址:
    echo   主页: http://localhost
) else if "%CMD%"=="full" (
    echo 🚀 启动完整系统 (包含Strix主程序)
    cd /d "%SCRIPT_DIR%"
    docker-compose --profile strix-main up -d
    echo ✅ 启动完成
) else if "%CMD%"=="stop" (
    echo 🛑 停止所有服务
    cd /d "%SCRIPT_DIR%"
    docker-compose down
    echo ✅ 已停止
) else if "%CMD%"=="logs" (
    echo 📝 查看实时日志
    cd /d "%SCRIPT_DIR%"
    docker-compose logs -f %2
) else if "%CMD%"=="status" (
    echo 📊 服务状态
    cd /d "%SCRIPT_DIR%"
    docker-compose ps
) else if "%CMD%"=="build" (
    echo 🔨 构建镜像
    cd /d "%SCRIPT_DIR%"
    docker-compose build %2
    echo ✅ 构建完成
) else if "%CMD%"=="clean" (
    echo 🧹 清理所有容器、镜像和数据
    set /p confirm="确认清理？(y/N): "
    if /i "%confirm%"=="y" (
        cd /d "%SCRIPT_DIR%"
        docker-compose down -v
        if exist "%MONITOR_DIR%\strix_monitor.db" del "%MONITOR_DIR%\strix_monitor.db"
        if exist "%MONITOR_DIR%\logs" rmdir /s /q "%MONITOR_DIR%\logs"
        echo ✅ 清理完成
    ) else (
        echo 已取消
    )
) else if "%CMD%"=="install" (
    echo 📦 安装依赖
    echo   前端依赖...
    cd /d "%MONITOR_DIR%"
    call npm install
    cd /d "%SCRIPT_DIR%"
    echo   后端依赖...
    pip install -r "%MONITOR_DIR%\backend\requirements.txt"
    echo ✅ 安装完成
) else if "%CMD%"=="dev" (
    echo 🚀 启动开发环境
    echo.
    echo ⚠️  需要在两个终端中分别运行:
    echo.
    echo 终端1 - 后端:
    echo   cd %MONITOR_DIR%\backend
    echo   python main.py
    echo.
    echo 终端2 - 前端:
    echo   cd %MONITOR_DIR%
    echo   npm run dev
) else (
    echo 用法:
    echo   %0 start          - 启动 Monitor (开发模式)
    echo   %0 production     - 启动完整系统 (生产模式)
    echo   %0 full           - 启动所有服务 (包含主程序)
    echo   %0 stop           - 停止所有服务
    echo   %0 logs [service] - 查看日志
    echo   %0 status         - 服务状态
    echo   %0 build [service]- 构建镜像
    echo   %0 clean          - 清理所有数据
    echo   %0 install        - 安装依赖
    echo   %0 dev            - 启动开发环境
    exit /b 1
)

echo.
