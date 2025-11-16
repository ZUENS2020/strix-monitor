#!/bin/bash
# Strix + Monitor 统一启动脚本
# 支持开发和生产环境

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MONITOR_DIR="$SCRIPT_DIR/strix-monitor"

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}🦉 Strix + Monitor 启动脚本${NC}\n"

# 检查Docker
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker 未安装${NC}"
    exit 1
fi

# 处理命令
case "${1:-start}" in
    start)
        echo -e "${BLUE}🚀 启动 Strix Monitor (开发模式)${NC}"
        docker-compose up -d strix-monitor-backend strix-monitor-frontend
        echo -e "${GREEN}✅ 启动完成${NC}"
        echo -e "${BLUE}📍 访问地址:${NC}"
        echo -e "  前端: ${GREEN}http://localhost:5173${NC}"
        echo -e "  API: ${GREEN}http://localhost:8000${NC}"
        ;;
    
    production)
        echo -e "${BLUE}🚀 启动完整系统 (生产模式)${NC}"
        docker-compose --profile production up -d
        echo -e "${GREEN}✅ 启动完成${NC}"
        echo -e "${BLUE}📍 访问地址:${NC}"
        echo -e "  主页: ${GREEN}http://localhost${NC}"
        ;;
    
    full)
        echo -e "${BLUE}🚀 启动完整系统 (包含Strix主程序)${NC}"
        docker-compose --profile strix-main up -d
        echo -e "${GREEN}✅ 启动完成${NC}"
        ;;
    
    stop)
        echo -e "${YELLOW}🛑 停止所有服务${NC}"
        docker-compose down
        echo -e "${GREEN}✅ 已停止${NC}"
        ;;
    
    logs)
        echo -e "${BLUE}📝 查看实时日志${NC}"
        docker-compose logs -f ${2:-}
        ;;
    
    status)
        echo -e "${BLUE}📊 服务状态${NC}"
        docker-compose ps
        ;;
    
    build)
        echo -e "${BLUE}🔨 构建镜像${NC}"
        docker-compose build ${2:-}
        echo -e "${GREEN}✅ 构建完成${NC}"
        ;;
    
    clean)
        echo -e "${YELLOW}🧹 清理所有容器、镜像和数据${NC}"
        read -p "确认清理？(y/N) " -n 1 -r
        echo
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            docker-compose down -v
            rm -rf "$MONITOR_DIR/strix_monitor.db"
            rm -rf "$MONITOR_DIR/logs"
            echo -e "${GREEN}✅ 清理完成${NC}"
        else
            echo -e "${YELLOW}已取消${NC}"
        fi
        ;;
    
    install)
        echo -e "${BLUE}📦 安装依赖${NC}"
        echo -e "${BLUE}  前端依赖...${NC}"
        cd "$MONITOR_DIR"
        npm install
        cd "$SCRIPT_DIR"
        echo -e "${BLUE}  后端依赖...${NC}"
        pip install -r "$MONITOR_DIR/backend/requirements.txt"
        echo -e "${GREEN}✅ 安装完成${NC}"
        ;;
    
    dev)
        echo -e "${BLUE}🚀 启动开发环境${NC}"
        echo -e "${YELLOW}⚠️  需要在两个终端中分别运行:${NC}"
        echo -e ""
        echo -e "${BLUE}终端1 - 后端:${NC}"
        echo -e "  cd $MONITOR_DIR/backend"
        echo -e "  python main.py"
        echo -e ""
        echo -e "${BLUE}终端2 - 前端:${NC}"
        echo -e "  cd $MONITOR_DIR"
        echo -e "  npm run dev"
        ;;
    
    *)
        echo -e "${BLUE}用法:${NC}"
        echo -e "  $0 ${GREEN}start${NC}          - 启动 Monitor (开发模式)"
        echo -e "  $0 ${GREEN}production${NC}     - 启动完整系统 (生产模式)"
        echo -e "  $0 ${GREEN}full${NC}           - 启动所有服务 (包含主程序)"
        echo -e "  $0 ${GREEN}stop${NC}           - 停止所有服务"
        echo -e "  $0 ${GREEN}logs${NC} [service] - 查看日志"
        echo -e "  $0 ${GREEN}status${NC}         - 服务状态"
        echo -e "  $0 ${GREEN}build${NC} [service]- 构建镜像"
        echo -e "  $0 ${GREEN}clean${NC}          - 清理所有数据"
        echo -e "  $0 ${GREEN}install${NC}        - 安装依赖"
        echo -e "  $0 ${GREEN}dev${NC}            - 启动开发环境"
        exit 1
        ;;
esac
