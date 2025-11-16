#!/bin/bash
# 启动Strix Monitor - 实时监控系统

set -e

echo "🦉 Starting Strix Monitor..."

# 检查Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed. Please install Node.js 16+."
    exit 1
fi

# 检查Python
if ! command -v python &> /dev/null; then
    echo "❌ Python is not installed. Please install Python 3.8+."
    exit 1
fi

# 安装前端依赖
if [ ! -d "node_modules" ]; then
    echo "📦 Installing frontend dependencies..."
    npm install
fi

# 安装后端依赖
if ! python -c "import fastapi" &> /dev/null; then
    echo "📦 Installing backend dependencies..."
    pip install -r backend/requirements.txt
fi

# 构建前端
echo "🔨 Building frontend..."
npm run build

# 启动后端
echo "🚀 Starting backend server on port 8000..."
python backend/main.py
