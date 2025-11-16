@echo off
REM 启动Strix Monitor - 实时监控系统 (Windows)

echo 🦉 Starting Strix Monitor...

REM 检查Node.js
where node >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Node.js is not installed. Please install Node.js 16+.
    exit /b 1
)

REM 检查Python
where python >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo ❌ Python is not installed. Please install Python 3.8+.
    exit /b 1
)

REM 安装前端依赖
if not exist "node_modules" (
    echo 📦 Installing frontend dependencies...
    call npm install
)

REM 安装后端依赖
python -c "import fastapi" >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo 📦 Installing backend dependencies...
    pip install -r backend\requirements.txt
)

REM 构建前端
echo 🔨 Building frontend...
call npm run build

REM 启动后端
echo 🚀 Starting backend server on port 8000...
python backend\main.py
