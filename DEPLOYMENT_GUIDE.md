# Strix + Monitor 部署指南

## 📋 目录

- [概述](#概述)
- [环境要求](#环境要求)
- [快速部署 (3分钟)](#快速部署-3分钟)
- [完整部署](#完整部署)
- [部署脚本详解](#部署脚本详解)
- [故障排查](#故障排查)
- [项目逻辑验证](#项目逻辑验证)

---

## 概述

本指南介绍如何部署 Strix + Monitor 完整系统。项目包含：

- **Strix**: 开源 AI 安全扫描工具，使用 LLM 进行自动化渗透测试
- **Monitor**: 实时监控仪表板，用于管理和跟踪扫描任务
- **Docker 支持**: 完整的容器化部署方案

### 系统架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Strix + Monitor                          │
├─────────────────────────────────────────────────────────────┤
│ 前端 (React)     │ 后端 (FastAPI)  │ Strix主程序 (Python) │
│   :5173         │    :8000        │   Docker容器        │
├─────────────────────────────────────────────────────────────┤
│ Nginx (生产)    │  Docker Compose  │  WebSocket通信      │
└─────────────────────────────────────────────────────────────┘
```

---

## 环境要求

### 必需软件

| 软件 | 版本 | 用途 |
|------|------|------|
| Python | 3.12+ | Strix 和 Monitor 后端 |
| Docker | 20.10+ | 容器运行时 |
| Docker Compose | 2.0+ | 容器编排 |
| Node.js | 18+ | 前端构建 (可选) |

### 系统要求

- **OS**: Windows / macOS / Linux
- **磁盘空间**: 至少 20GB
- **内存**: 至少 4GB (建议 8GB+)
- **网络**: 需要互联网连接 (拉取 Docker 镜像、LLM API)

### 检查环境

```bash
# 检查 Python 版本
python --version          # 应该显示 3.12+

# 检查 Docker
docker --version         # 应该显示 20.10+
docker-compose --version # 应该显示 2.0+

# 检查磁盘空间 (Linux/macOS)
df -h                    # 查看可用空间

# 检查磁盘空间 (Windows PowerShell)
Get-Volume
```

---

## 快速部署 (3分钟)

最快的方式启动 Monitor 开发环境。

### 步骤 1: 检查环境

```bash
python deploy.py check
```

**期望输出**:
```
✅ Python 版本            Python 3.12
✅ Docker               Docker version X.X.X
✅ Docker Compose       Docker Compose X.X.X
✅ 项目结构              所有必要目录都存在
✅ 环境检查通过!
```

### 步骤 2: 准备部署

```bash
python deploy.py prepare
```

这会创建必要的目录和 `.env` 文件。

### 步骤 3: 启动服务

```bash
python deploy.py up start
```

**期望输出**:
```
✅ 服务已启动
✅ 后端 API 就绪
✅ 前端 就绪

📍 访问地址:
   🌐 前端仪表板: http://localhost:5173
   🔌 API 端点: http://localhost:8000
   📖 API 文档: http://localhost:8000/docs
```

### 步骤 4: 访问应用

打开浏览器访问: **http://localhost:5173**

🎉 完成！你现在可以创建第一个扫描任务了。

---

## 完整部署

完整部署包含 Nginx 反向代理和所有可选服务。

### 单一命令部署

```bash
python deploy.py full-deploy
```

这会自动执行以下步骤：

1. ✅ 环境检查
2. ✅ 准备部署环境
3. ✅ 安装依赖
4. ✅ 构建 Docker 镜像
5. ✅ 启动所有服务
6. ✅ 验证部署完整性

### 分步部署

如果需要更细粒度的控制，可以分步执行：

#### 1. 检查环境

```bash
python deploy.py check
```

#### 2. 准备环境

```bash
python deploy.py prepare
```

编辑 `.env` 文件，设置必要的环境变量：

```bash
# 编辑器打开 .env
code .env          # VS Code
nano .env          # Linux/macOS
notepad .env       # Windows
```

**必需配置**:

```env
# LLM 配置 (必需)
STRIX_LLM_PROVIDER=openai          # openai 或 anthropic
STRIX_LLM_MODEL=gpt-4             # 你选择的模型
STRIX_LLM_API_KEY=sk-...          # 你的 API 密钥

# Monitor 配置 (可选，有默认值)
MONITOR_PORT=8000
MONITOR_HOST=0.0.0.0
```

#### 3. 安装依赖

```bash
python deploy.py install-deps
```

**需要什么时间**: 5-10 分钟（取决于网络速度）

#### 4. 构建镜像

```bash
python deploy.py build              # 构建所有镜像
python deploy.py build strix-monitor-backend   # 只构建后端
```

**需要什么时间**: 10-20 分钟

#### 5. 启动服务

```bash
# 开发模式 (仅 Monitor)
python deploy.py up start

# 生产模式 (包含 Nginx)
python deploy.py up production

# 完整模式 (包含所有服务)
python deploy.py up full
```

#### 6. 验证部署

```bash
python deploy.py validate
```

查看所有容器的状态和日志。

---

## 部署脚本详解

### deploy.py 命令列表

| 命令 | 说明 | 用途 |
|------|------|------|
| `check` | 环境检查 | 验证系统满足要求 |
| `prepare` | 准备部署 | 创建目录、配置文件 |
| `install-deps` | 安装依赖 | 安装所有项目依赖 |
| `build [service]` | 构建镜像 | 构建 Docker 镜像 |
| `up [mode]` | 启动服务 | 启动 Docker 容器 |
| `down` | 停止服务 | 停止并移除容器 |
| `validate` | 验证部署 | 检查部署状态 |
| `quick-start` | 快速启动 | 3分钟快速部署 |
| `full-deploy` | 完整部署 | 从头开始的完整部署 |

### deploy.py 的工作原理

```python
StrixDeployer
├── 环境检查 (check_environment)
│   ├── Python 版本 (3.12+)
│   ├── Docker 安装
│   ├── Docker Compose 安装
│   ├── 项目结构
│   └── 磁盘空间
│
├── 准备部署 (prepare_deployment)
│   ├── 创建 .env 文件
│   └── 创建必要目录
│
├── 安装依赖 (install_dependencies)
│   ├── 前端依赖 (npm install)
│   ├── 后端依赖 (pip install)
│   └── Strix 依赖 (poetry install)
│
├── 构建镜像 (build_images)
│   └── docker-compose build
│
├── 启动服务 (start_services)
│   ├── 启动容器
│   └── 健康检查
│
└── 验证部署 (validate_deployment)
    ├── 检查容器状态
    └── 查看日志
```

---

## 故障排查

### 问题 1: Docker 未运行

**错误信息**:
```
❌ Docker 未安装
或
❌ Docker 已安装但无法运行
```

**解决方案**:

1. 安装 Docker Desktop: https://www.docker.com/products/docker-desktop
2. 启动 Docker Desktop 应用
3. 验证: `docker ps`

### 问题 2: Docker Compose 版本过低

**错误信息**:
```
❌ Docker Compose 版本不支持
```

**解决方案**:

```bash
# 更新 Docker Desktop (包含最新 Compose)
docker-compose --version    # 检查版本

# 或手动安装最新版本
# https://docs.docker.com/compose/install/
```

### 问题 3: 端口被占用

**错误信息**:
```
ERROR: Address already in use 0.0.0.0:8000
或
ERROR: Address already in use 0.0.0.0:5173
```

**解决方案**:

**Windows PowerShell**:
```powershell
# 查找占用端口的进程
Get-NetTCPConnection -LocalPort 8000

# 杀死进程
Stop-Process -Id <PID> -Force
```

**Linux/macOS**:
```bash
# 查找占用端口的进程
lsof -i :8000

# 杀死进程
kill -9 <PID>
```

**或修改端口** (编辑 `.env`):
```env
MONITOR_PORT=8001          # 改为 8001
```

### 问题 4: 内存不足

**错误信息**:
```
ERROR: Cannot connect to the Docker daemon
或
Out of memory
```

**解决方案**:

1. 停止其他应用程序
2. 关闭浏览器标签页
3. 增加 Docker Desktop 的内存分配:
   - Docker Desktop → Preferences → Resources → Memory
   - 设置为 4GB 或更高

### 问题 5: 网络连接问题

**错误信息**:
```
Could not resolve docker.io
或
Failed to pull image
```

**解决方案**:

1. 检查网络连接: `ping google.com`
2. 检查 DNS: `nslookup docker.io`
3. 如果在公司网络，可能需要配置代理

### 问题 6: LLM API 密钥错误

**错误信息**:
```
Invalid API key
或
Authentication failed
```

**解决方案**:

1. 检查 `.env` 文件中的密钥格式
2. 确保密钥有效 (登录 OpenAI/Anthropic 账户)
3. 检查 API 配额 (是否已用完)
4. 验证 API 区域设置

---

## 项目逻辑验证

在部署前，强烈建议运行逻辑检查脚本验证项目完整性。

### 运行检查脚本

```bash
python check_logic.py
```

**期望输出**:

```
🦉 Strix + Monitor 项目逻辑完整性检查
======================================================================

📁 项目结构检查
✅ 所有必要目录都存在
✅ 所有必要文件都存在
✅ Python 包结构正确

📦 依赖关系检查
✅ 所有核心依赖都已声明
✅ 前端依赖正确配置
✅ 后端依赖正确配置

⚙️  配置文件检查
✅ docker-compose.yml 有效
✅ .env.example 完整
✅ nginx.conf 正确配置

🔍 代码质量检查
✅ Python 文件语法正确
✅ 类型注解完整
✅ 导入组织正确

🚀 部署脚本检查
✅ run.py 包含所有必要方法
✅ deploy.py 包含所有必要方法
✅ Dockerfile 存在

🔗 系统集成检查
✅ Monitor 后端完整集成
✅ Strix 主程序正确配置
✅ Docker Compose 集成正确

📊 检查总结
✅ 通过: 45
❌ 失败: 0

🎉 所有检查都通过了!
```

**检查包含的内容**:

1. ✅ 项目结构 - 所有目录和文件
2. ✅ 依赖关系 - Python、npm 依赖
3. ✅ 配置文件 - Docker、环境、Nginx
4. ✅ 代码质量 - 语法、类型注解
5. ✅ 部署脚本 - run.py、deploy.py
6. ✅ 系统集成 - Strix-Monitor 集成

---

## 部署后的步骤

### 1. 访问应用

```
🌐 前端: http://localhost:5173
🔌 API: http://localhost:8000
📖 文档: http://localhost:8000/docs
```

### 2. 创建第一个任务

1. 打开浏览器访问 http://localhost:5173
2. 点击 "Create New Task" 按钮
3. 输入目标 URL 或代码路径
4. 点击 "Start Scan" 开始扫描

### 3. 监控扫描进度

- **Dashboard** 标签: 查看实时进度和漏洞数
- **Tasks** 标签: 管理所有扫描任务
- **Logs** 标签: 查看详细扫描日志

### 4. 查看扫描报告

扫描完成后，可以：

- 导出 JSON 报告
- 查看漏洞详情
- 查看证明代码 (PoC)

---

## 常用命令速参

### 快速启动

```bash
# 最快启动 (3分钟)
python deploy.py quick-start

# 或使用旧脚本
python run.py start
```

### 日常操作

```bash
# 查看日志
python run.py logs
python run.py logs strix-monitor-backend

# 查看状态
python run.py status

# 停止服务
python run.py stop
python deploy.py down

# 重启服务
python run.py stop
python run.py start
```

### 开发工作

```bash
# 启动开发环境
python run.py dev

# 构建新镜像
python deploy.py build

# 清理所有数据
python run.py clean
```

---

## 生产部署建议

### 1. 安全配置

```env
# .env 配置
MONITOR_ENABLE_AUTH=true           # 启用认证
MONITOR_CORS_ORIGINS=yourdomain.com # 限制 CORS
MONITOR_API_KEY=your-secret-key     # 设置 API 密钥
```

### 2. SSL/TLS 配置

编辑 `nginx.conf`:

```nginx
server {
    listen 443 ssl;
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    # ... 其他配置
}
```

### 3. 性能优化

```env
# Monitor 性能配置
MONITOR_WORKERS=4                  # 工作进程数 (CPU核心数)
MONITOR_TASK_WORKERS=8             # 任务工作线程数
MONITOR_MAX_CONNECTIONS=1000       # 最大并发连接

# 启用缓存
MONITOR_CACHE_ENABLED=true
MONITOR_CACHE_TTL=300
```

### 4. 日志和监控

```env
# 日志配置
MONITOR_LOG_LEVEL=INFO
MONITOR_LOG_DIR=/var/log/strix-monitor

# 健康检查
docker-compose ps
docker-compose logs --tail=100
```

### 5. 备份策略

```bash
# 备份数据库
docker-compose exec strix-monitor-backend cp strix_monitor.db /backup/

# 定期备份
0 2 * * * docker-compose exec strix-monitor-backend cp strix_monitor.db /backup/strix_$(date +%Y%m%d).db
```

---

## 相关文档

- [完整集成指南](INTEGRATION.md) - 详细的技术文档
- [快速参考](QUICKREF.md) - 常用命令速参
- [项目总结](PROJECT_SUMMARY.md) - 技术栈和架构
- [部署检查清单](DEPLOYMENT_CHECKLIST.md) - 验收标准

---

## 获取帮助

### 常见问题

查看 [QUICKREF.md](QUICKREF.md) 的故障排查部分。

### 联系支持

- 📧 Email: hi@usestrix.com
- 💬 Discord: https://discord.gg/YjKFvEZSdZ
- 🐙 GitHub: https://github.com/usestrix/strix

---

## 下一步

✅ 部署完成后：

1. ✅ 配置 LLM API 密钥
2. ✅ 创建第一个扫描任务
3. ✅ 查看扫描报告
4. ✅ 配置生产环境 (可选)

**祝你使用愉快！🎉**
