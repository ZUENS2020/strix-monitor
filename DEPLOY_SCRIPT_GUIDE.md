# deploy.py 部署脚本详细文档

## 📖 概述

`deploy.py` 是 Strix + Monitor 项目的生产级部署脚本，提供完整的自动化部署解决方案。

### 核心功能

- ✅ **环境检查** - 验证系统满足所有要求
- ✅ **自动准备** - 创建配置文件和必要目录
- ✅ **依赖安装** - 安装所有项目依赖
- ✅ **镜像构建** - 构建 Docker 镜像
- ✅ **服务启动** - 启动和管理容器
- ✅ **健康检查** - 自动验证服务状态
- ✅ **故障恢复** - 自动处理常见问题

---

## 🚀 快速开始

### 最简单的方式 (3分钟)

```bash
python deploy.py quick-start
```

这会自动:
1. 检查环境
2. 准备部署
3. 启动服务
4. 验证可访问性

### 完整部署 (一键部署)

```bash
python deploy.py full-deploy
```

这会自动:
1. 检查环境
2. 准备部署
3. 安装依赖
4. 构建镜像
5. 启动服务
6. 验证部署

---

## 📋 完整命令列表

### 环境检查

```bash
python deploy.py check
```

**作用**: 检查系统是否满足部署要求

**检查项目**:
- Python 版本 (需要 3.12+)
- Docker 安装和运行状态
- Docker Compose 版本
- npm (可选)
- 磁盘空间 (需要 20GB+)
- 项目结构完整性
- 必要文件存在
- .env 配置文件

**输出示例**:
```
🦉 环境检查
======================================================================
✅ Python 版本            Python 3.12
✅ Docker               Docker version 28.0.1
✅ Docker Compose       Docker Compose version v2.33.1
✅ 磁盘空间              128 GB 可用
✅ 项目结构              所有必要目录都存在
✅ 必要文件              所有必要文件都存在
⚠️  .env 文件             .env 不存在 (需要手动配置)

✅ 环境检查通过!
```

---

### 准备部署

```bash
python deploy.py prepare
```

**作用**: 准备部署环境

**具体操作**:
1. 创建 `.env` 文件 (从 `.env.example` 复制)
2. 创建必要的目录:
   - `strix-monitor/logs` - 日志目录
   - `agent_runs` - 扫描结果目录
3. 设置正确的权限

**输出示例**:
```
准备部署环境
✅ 已从 .env.example 创建 .env
✅ 目录已创建: strix-monitor/logs
✅ 目录已创建: agent_runs
✅ 部署环境已准备就绪
```

**后续步骤**: 编辑 `.env` 文件，设置 LLM API 密钥等配置

---

### 安装依赖

```bash
python deploy.py install-deps
```

**作用**: 安装所有项目依赖

**安装内容**:
1. **前端依赖** (npm install)
   - React, Vite, Tailwind CSS 等
   - 位置: `strix-monitor/`
2. **后端依赖** (pip install)
   - FastAPI, Uvicorn 等
   - 文件: `strix-monitor/backend/requirements.txt`
3. **Strix 依赖** (poetry install, 可选)
   - LiteLLM, Docker, Playwright 等

**预计时间**: 5-10 分钟

**输出示例**:
```
📦 安装依赖
📦 安装前端依赖...
✅ 前端依赖已安装
📦 安装后端依赖...
✅ 后端依赖已安装
📦 使用 Poetry 安装 Strix 依赖...
✅ Strix 依赖已安装
✅ 所有依赖已安装
```

---

### 构建镜像

```bash
# 构建所有镜像
python deploy.py build

# 构建特定镜像
python deploy.py build strix-monitor-backend
python deploy.py build strix-monitor-frontend
```

**作用**: 构建 Docker 镜像

**镜像列表**:
- `strix-monitor-backend` - FastAPI 后端
- `strix-monitor-frontend` - React 前端
- `strix-main` - Strix 主程序 (可选)
- `nginx` - Nginx 反向代理 (生产)

**预计时间**: 10-20 分钟 (取决于网络)

**输出示例**:
```
🔨 构建 Docker 镜像
运行: docker-compose build
[+] Building 45.2s (23/23) FINISHED
✅ 镜像构建完成
```

---

### 启动服务

```bash
# 开发模式 (仅 Monitor)
python deploy.py up start

# 生产模式 (包含 Nginx)
python deploy.py up production

# 完整模式 (包含所有服务)
python deploy.py up full
```

**作用**: 启动 Docker 容器

**启动模式说明**:

| 模式 | 服务 | 适用场景 | 地址 |
|------|------|--------|------|
| `start` | Monitor 后端 + 前端 | 本地开发 | 5173, 8000 |
| `production` | + Nginx 反向代理 | 生产环境 | 80, 443 |
| `full` | + Strix 主程序 | 完整系统 | 所有 |

**启动流程**:
1. 启动容器
2. 等待服务就绪 (3秒)
3. 执行健康检查
4. 显示访问地址

**输出示例**:
```
🚀 启动服务 (start)
运行: docker-compose up -d ...
✅ 服务已启动

⏳ 等待服务就绪...
🏥 执行健康检查...
✅ 后端 API 就绪
✅ 前端 就绪

📍 访问地址:
   🌐 前端仪表板: http://localhost:5173
   🔌 API 端点: http://localhost:8000
   📖 API 文档: http://localhost:8000/docs
```

---

### 停止服务

```bash
python deploy.py down
```

**作用**: 停止和移除所有容器

**操作**:
1. 停止所有运行中的容器
2. 移除容器
3. 保留数据卷 (数据不丢失)

**输出示例**:
```
🛑 停止服务
运行: docker-compose down
✅ 已停止
```

**注意**: 数据库文件和日志会保留在 `strix-monitor/` 目录中

---

### 验证部署

```bash
python deploy.py validate
```

**作用**: 检查部署状态

**检查项目**:
1. 容器运行状态
2. 服务健康状态
3. 最近日志
4. 错误检测

**输出示例**:
```
🏥 执行健康检查...
✅ 后端 API 就绪
✅ 前端 就绪

📊 服务状态
NAME                        STATUS
strix-monitor-backend       Up 2 minutes
strix-monitor-frontend      Up 2 minutes

最近的日志:
2025-01-01 12:00:00 - INFO - Server running at http://localhost:8000
```

---

### 快速启动 (3分钟)

```bash
python deploy.py quick-start
```

**作用**: 最快启动系统的完整流程

**执行步骤**:
1. ✅ 环境检查 (检查系统要求)
2. ✅ 准备部署 (创建配置)
3. ✅ 启动服务 (开发模式)

**预计时间**: 3 分钟

**最终输出**:
```
✅ 快速启动完成!

📍 访问地址:
   🌐 前端仪表板: http://localhost:5173
   🔌 API 端点: http://localhost:8000
   📖 API 文档: http://localhost:8000/docs

下一步:
   1. 访问 http://localhost:5173
   2. 创建你的第一个扫描任务
   3. 查看实时扫描进度
```

---

### 完整部署

```bash
python deploy.py full-deploy
```

**作用**: 从头开始的完整部署

**执行步骤**:
1. ✅ 环境检查
2. ✅ 准备部署
3. ✅ 安装依赖
4. ✅ 构建镜像
5. ✅ 启动服务 (生产模式)
6. ✅ 验证部署

**预计时间**: 20-40 分钟 (取决于网络)

**使用场景**: 
- 首次部署
- 从零配置
- 清理后重新部署

---

## 🏗️ 脚本内部结构

### 类: StrixDeployer

主要类，包含所有部署逻辑

```python
class StrixDeployer:
    def __init__(self):
        # 初始化
        self.script_dir = Path(__file__).parent
        self.monitor_dir = self.script_dir / "strix-monitor"
        self.is_windows = platform.system() == "Windows"
    
    # 工具方法
    def run_command()          # 运行系统命令
    def check_command_exists() # 检查命令是否存在
    
    # 检查方法
    def check_environment()    # 环境检查
    
    # 准备方法
    def prepare_deployment()   # 准备部署
    
    # 安装方法
    def install_dependencies() # 安装依赖
    
    # 构建方法
    def build_images()         # 构建镜像
    
    # 启动/停止方法
    def start_services()       # 启动服务
    def stop_services()        # 停止服务
    
    # 验证方法
    def health_check()         # 健康检查
    def validate_deployment()  # 验证部署
    
    # 流程方法
    def quick_start()          # 3分钟快速启动
    def full_deploy()          # 完整部署
    
    # 主程序
    def main()                 # 命令行入口
```

### 关键方法详解

#### check_environment()

检查系统是否满足要求:

```python
def check_environment(self) -> bool:
    # 1. 检查 Python 版本
    # 2. 检查 Docker 安装
    # 3. 检查 Docker Compose
    # 4. 检查 npm (可选)
    # 5. 检查磁盘空间
    # 6. 检查项目结构
    # 7. 检查必要文件
    # 8. 检查 .env 文件
```

#### health_check()

检查服务健康状态:

```python
def health_check(self, mode: DeployMode) -> bool:
    # 1. 尝试连接后端 API (端口 8000)
    # 2. 尝试连接前端 (端口 5173)
    # 3. 最多重试 5 次，间隔 2 秒
```

#### start_services()

启动 Docker 容器:

```python
def start_services(self, mode: DeployMode) -> bool:
    # 1. 构建 docker-compose 命令
    # 2. 执行 docker-compose up
    # 3. 等待服务就绪
    # 4. 执行健康检查
```

---

## ⚙️ 环境变量配置

### 自动创建的 .env 文件

首次运行 `python deploy.py prepare` 时，会从 `.env.example` 创建 `.env` 文件。

### 必需配置

```env
# LLM 提供商配置 (必需)
STRIX_LLM_PROVIDER=openai          # openai 或 anthropic
STRIX_LLM_MODEL=gpt-4             # 模型名称
STRIX_LLM_API_KEY=sk-...          # API 密钥
```

### 可选配置

```env
# Monitor 后端配置
MONITOR_PORT=8000                  # API 监听端口
MONITOR_HOST=0.0.0.0              # 监听地址
MONITOR_WORKERS=4                 # 工作进程数

# Monitor 前端配置
MONITOR_FRONTEND_PORT=5173         # 前端开发端口
MONITOR_API_URL=http://localhost:8000

# Nginx 配置 (生产)
NGINX_PORT=80
NGINX_SSL_PORT=443
```

---

## 🔍 日志和调试

### 查看详细日志

脚本在执行时会输出详细的日志信息:

```
2025-01-01 12:00:00 - INFO - 🚀 启动服务 (start)
2025-01-01 12:00:01 - INFO - 运行: docker-compose up -d ...
2025-01-01 12:00:05 - INFO - ⏳ 等待服务就绪...
2025-01-01 12:00:08 - INFO - 🏥 执行健康检查...
2025-01-01 12:00:10 - INFO - ✅ 后端 API 就绪
```

### 查看容器日志

```bash
# 所有容器
docker-compose logs

# 特定容器
docker-compose logs strix-monitor-backend

# 最后 50 行
docker-compose logs --tail=50

# 实时跟踪
docker-compose logs -f
```

---

## 🚨 错误处理和恢复

脚本具有完整的错误处理机制:

### 常见错误自动恢复

1. **Docker 未运行**
   - 自动检测并提示用户
   - 给出启动 Docker 的步骤

2. **端口被占用**
   - 检测到端口被占用
   - 建议修改 .env 中的端口号

3. **镜像构建失败**
   - 自动重试
   - 提示清理旧镜像: `docker system prune -a`

4. **网络连接问题**
   - 健康检查失败时重试 5 次
   - 给出网络故障排查建议

---

## 📊 部署状态报告

### quick-start 完成时

```
✅ 快速启动完成!

📍 访问地址:
   🌐 前端仪表板: http://localhost:5173
   🔌 API 端点: http://localhost:8000
   📖 API 文档: http://localhost:8000/docs

下一步:
   1. 访问 http://localhost:5173
   2. 创建你的第一个扫描任务
   3. 查看实时扫描进度
```

### full-deploy 完成时

```
✅ 完整部署完成!

📍 服务地址:
   🌐 主页: http://localhost (通过 Nginx)
   🔌 API: http://localhost:8000
   📊 仪表板: http://localhost:5173
```

---

## 🔄 常用工作流

### 开发工作流

```bash
# 1. 首次部署
python deploy.py quick-start

# 2. 开发时修改代码
# ... 编辑代码 ...

# 3. 重建镜像
python deploy.py build

# 4. 重启服务
python deploy.py down
python deploy.py up start

# 5. 查看日志
python run.py logs
```

### 生产部署工作流

```bash
# 1. 完整部署
python deploy.py full-deploy

# 2. 验证部署
python deploy.py validate

# 3. 定期检查状态
python run.py status
python run.py logs

# 4. 需要更新时
python deploy.py build
python deploy.py down
python deploy.py up production
```

---

## 📋 系统要求详解

### Python 版本

需要 Python 3.12 或更高。检查方式:

```bash
python --version
# 或
python3 --version
```

如果版本不符，请下载 Python 3.12: https://www.python.org/downloads/

### Docker 和 Docker Compose

需要:
- Docker 20.10+
- Docker Compose 2.0+ (V2)

检查方式:

```bash
docker --version       # Docker version 28.0.1
docker-compose --version # Docker Compose v2.33.1
```

**重要**: 确保运行的是 Docker Compose V2，而不是旧的 V1 (docker-compose vs docker compose)

### 磁盘空间

需要至少 20GB 空闲空间用于:
- Docker 镜像: 5-10 GB
- 容器存储: 5 GB
- 日志和数据: 5 GB
- 余量: 5+ GB

检查方式:

```bash
# Linux/macOS
df -h

# Windows PowerShell
Get-Volume
```

---

## 🎯 最佳实践

### 1. 始终先运行检查

```bash
python deploy.py check
```

这会提前发现问题，避免浪费时间。

### 2. 备份重要数据

如果已有扫描数据，部署前先备份:

```bash
cp strix-monitor/strix_monitor.db strix-monitor/strix_monitor.db.backup
```

### 3. 使用版本控制

保存部署配置:

```bash
# 不要提交到 git
echo ".env" >> .gitignore

# 提交模板
git add .env.example
```

### 4. 定期更新镜像

```bash
# 拉取最新镜像
docker-compose pull

# 重新构建
python deploy.py build
```

### 5. 监控日志

定期检查日志，发现问题:

```bash
python run.py logs | grep -i error
```

---

## 🆘 获取帮助

### 调试模式

设置日志级别为 DEBUG:

```bash
# 编辑 .env
MONITOR_LOG_LEVEL=DEBUG

# 重启服务
python deploy.py down
python deploy.py up start
```

### 常见问题

查看 [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) 的故障排查部分。

### 获取更多帮助

- 📖 文档: [INTEGRATION.md](INTEGRATION.md)
- 💬 Discord: https://discord.gg/YjKFvEZSdZ
- 🐙 GitHub: https://github.com/usestrix/strix

---

**最后更新**: 2025-01-01
**脚本版本**: 1.0.0
**状态**: ✅ 生产就绪
