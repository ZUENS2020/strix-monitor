# Strix + Monitor 集成指南

## 概述

本项目是 Strix 与 Monitor 的完整集成，提供了一个统一的安全扫描和实时监控系统。

## 项目结构

```
strix-main/
├── strix/                          # Strix 核心扫描引擎
├── strix-monitor/                  # 实时监控系统
│   ├── src/                        # React 前端源代码
│   ├── backend/                    # FastAPI 后端源代码
│   ├── public/                     # 静态资源
│   ├── package.json                # 前端依赖
│   ├── vite.config.ts              # Vite 配置
│   ├── tailwind.config.js          # Tailwind CSS 配置
│   └── README.md                   # Monitor 详细文档
├── docker-compose.yml              # 容器编排配置
├── Dockerfile                      # Strix 主容器
├── nginx.conf                      # Nginx 反向代理配置
├── start.sh                        # Unix/Linux 启动脚本
├── start.bat                       # Windows 启动脚本
├── run.py                          # 跨平台 Python 启动器
├── .env.example                    # 环境配置模板
└── INTEGRATION.md                  # 本集成指南
```

## 核心组件

### 1. Strix 核心引擎 (`strix/`)

**功能**: 安全漏洞扫描和分析
- **位置**: `strix/` 目录
- **语言**: Python 3.12
- **框架**: FastAPI + Pydantic
- **关键模块**:
  - `agents/`: AI 代理系统
  - `tools/`: 扫描工具集合
  - `prompts/`: 漏洞识别提示词
  - `llm/`: LLM 集成

### 2. Monitor 系统 (`strix-monitor/`)

**功能**: 实时监控和任务管理
- **前端**: React 18 + TypeScript + Tailwind CSS
- **后端**: FastAPI + SQLite + WebSocket
- **特性**:
  - 实时仪表板
  - 任务管理界面
  - 日志查看器
  - WebSocket 实时推送

## 集成架构

### 通信流程

```
┌─────────────────────┐
│  React 前端         │
│  (Dashboard)        │
└──────────┬──────────┘
           │ HTTP/WebSocket
           ↓
┌─────────────────────┐
│  Monitor Backend    │
│  (FastAPI + Queue)  │
└──────────┬──────────┘
           │ Task Queue
           ↓
┌─────────────────────┐
│  Strix 核心引擎     │
│  (扫描执行器)       │
└─────────────────────┘
```

### 核心交互

1. **任务提交**: 前端将扫描任务发送到 Monitor 后端
2. **任务队列**: Monitor 将任务加入 ThreadPoolExecutor 队列
3. **任务执行**: Strix 核心引擎执行实际扫描
4. **结果回调**: 扫描结果写入数据库和 WebSocket
5. **实时推送**: Monitor 通过 WebSocket 推送结果到前端

## API 集成指南

### Monitor 后端 API 端点

#### REST 端点

**1. 获取任务列表**
```
GET /api/tasks
Response: {
  "tasks": [
    {
      "id": "task-001",
      "name": "Web 扫描",
      "status": "completed",
      "progress": 100,
      "created_at": "2024-01-01T10:00:00Z",
      "completed_at": "2024-01-01T10:15:30Z",
      "result": {...}
    }
  ]
}
```

**2. 创建任务**
```
POST /api/tasks
Body: {
  "name": "新扫描任务",
  "description": "扫描目标网址",
  "target": "https://example.com",
  "scan_type": "full",  # full, quick, custom
  "options": {
    "check_auth": true,
    "scan_depth": 3,
    "timeout": 300
  }
}
Response: {
  "id": "task-001",
  "name": "新扫描任务",
  "status": "queued"
}
```

**3. 获取任务详情**
```
GET /api/tasks/{task_id}
Response: {
  "id": "task-001",
  "name": "扫描任务",
  "status": "running",
  "progress": 45,
  "logs": [
    {"timestamp": "...", "level": "INFO", "message": "..."},
    ...
  ],
  "vulnerabilities": [...]
}
```

**4. 控制任务**
```
POST /api/tasks/{task_id}/action
Body: {
  "action": "pause" | "resume" | "stop"
}
```

**5. 获取日志**
```
GET /api/logs?limit=100&level=INFO
Response: {
  "logs": [...]
}
```

#### WebSocket 端点

**连接**: `ws://localhost:8000/ws`

**事件类型**:

```javascript
// 任务创建
{
  "type": "task_created",
  "task_id": "task-001",
  "timestamp": "2024-01-01T10:00:00Z"
}

// 任务进度更新
{
  "type": "task_progress",
  "task_id": "task-001",
  "progress": 45,
  "status": "running"
}

// 新漏洞发现
{
  "type": "vulnerability_found",
  "task_id": "task-001",
  "vulnerability": {
    "id": "vuln-001",
    "type": "XSS",
    "severity": "high",
    "description": "...",
    "location": "..."
  }
}

// 任务完成
{
  "type": "task_completed",
  "task_id": "task-001",
  "result": {
    "status": "completed",
    "total_vulnerabilities": 5,
    "severity_breakdown": {...}
  }
}

// 日志记录
{
  "type": "log",
  "level": "INFO",
  "message": "Starting vulnerability scan..."
}
```

### 集成 Strix 核心引擎

#### 1. 调用扫描接口

```python
# strix-monitor/backend/main.py

from strix.agents import StrixAgent
from strix.llm import LLMConfig

class TaskQueue:
    def execute_task(self, task):
        """执行扫描任务"""
        try:
            # 初始化 Strix 代理
            config = LLMConfig(
                provider=os.getenv("STRIX_LLM_PROVIDER"),
                model=os.getenv("STRIX_LLM_MODEL"),
                api_key=os.getenv("STRIX_LLM_API_KEY")
            )
            agent = StrixAgent(config=config)
            
            # 执行扫描
            result = agent.scan(
                target=task.target,
                scan_type=task.scan_type,
                options=task.options
            )
            
            # 保存结果
            self.db.save_result(task.id, result)
            
            # 广播更新
            self.notify_clients("task_completed", result)
            
        except Exception as e:
            self.handle_error(task.id, e)
```

#### 2. 处理扫描回调

```python
class StrixAgent:
    async def scan(self, target, scan_type, options):
        """执行扫描并回调进度"""
        vulnerabilities = []
        
        for check in self.get_checks(scan_type):
            # 执行检查
            result = await check.run(target, options)
            
            # 回调进度
            self.on_progress(
                progress=current / total * 100,
                status="running",
                vulnerability=result if result else None
            )
            
            if result:
                vulnerabilities.append(result)
        
        return {
            "vulnerabilities": vulnerabilities,
            "timestamp": datetime.now(),
            "status": "completed"
        }
```

#### 3. 数据模型映射

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass
class ScanResult:
    """扫描结果数据模型"""
    task_id: str
    target: str
    scan_type: str
    vulnerabilities: list
    severity_breakdown: dict
    timestamp: datetime
    duration: float

@dataclass
class Vulnerability:
    """漏洞数据模型"""
    id: str
    type: str              # XSS, SQLi, IDOR, etc.
    severity: str         # critical, high, medium, low
    description: str
    location: str         # 漏洞位置
    remediation: str      # 修复建议
    cve: Optional[str]
    cvss_score: Optional[float]
```

## 部署指南

### 开发环境

**快速启动** (需要 Docker)

```bash
# Unix/Linux
./start.sh start

# Windows
start.bat start

# 跨平台
python run.py start
```

访问 http://localhost:5173

### 生产环境

**使用 Docker Compose 部署**

```bash
# 启动完整系统 (包含 Nginx)
./start.sh production

# 或
python run.py production
```

**配置步骤**:

1. **配置环境变量** `.env`

```bash
cp .env.example .env
# 编辑 .env 文件，设置 LLM API 密钥等
```

2. **配置 Nginx** (可选)

编辑 `nginx.conf` 中的:
- 服务器域名
- SSL 证书路径
- 超时设置

3. **构建并启动**

```bash
python run.py build
python run.py production
```

### Docker Compose 配置

**可用的 Compose 配置文件**:

```yaml
# docker-compose.yml

services:
  strix-monitor-backend:    # FastAPI 后端
    image: strix-monitor-backend:latest
    ports: [8000:8000]
    environment:
      - MONITOR_DB_PATH=./strix_monitor.db
      - STRIX_LLM_API_KEY=${STRIX_LLM_API_KEY}

  strix-monitor-frontend:   # React 前端
    image: strix-monitor-frontend:latest
    ports: [5173:5173]
    depends_on: [strix-monitor-backend]

  nginx:                    # 反向代理 (profile: production)
    image: nginx:latest
    ports: [80:80, 443:443]
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf

  strix-main:              # Strix 核心 (profile: strix-main)
    build: .
    ports: [3000:3000]
    environment:
      - STRIX_LLM_API_KEY=${STRIX_LLM_API_KEY}
```

**启动特定配置**:

```bash
# 仅 Monitor
docker-compose up

# Monitor + Nginx (生产)
docker-compose --profile production up

# Monitor + Strix + Nginx (完整)
docker-compose --profile production --profile strix-main up
```

## 配置指南

### 环境变量

详见 `.env.example` 文件，关键配置:

```bash
# LLM 配置 (必须)
STRIX_LLM_PROVIDER=openai
STRIX_LLM_API_KEY=sk-...

# Monitor 配置 (可选)
MONITOR_PORT=8000
MONITOR_LOG_LEVEL=INFO
MONITOR_TASK_WORKERS=4

# 生产配置
NGINX_PORT=80
```

### 数据库配置

Monitor 使用 SQLite，自动初始化:

- 位置: `strix-monitor/strix_monitor.db`
- 自动迁移: 启动时自动创建表
- 备份: 定期复制数据库文件

### 日志配置

Monitor 日志在 `strix-monitor/logs/`:

```
logs/
├── app.log          # 应用日志
├── access.log       # 访问日志
└── error.log        # 错误日志
```

配置:

```python
# strix-monitor/backend/main.py
LOGGING_CONFIG = {
    'level': os.getenv('MONITOR_LOG_LEVEL', 'INFO'),
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': 'logs/app.log'
}
```

## 监控和维护

### 健康检查

Monitor 提供健康检查端点:

```bash
curl http://localhost:8000/health

# 响应
{
  "status": "healthy",
  "database": "connected",
  "workers": 4,
  "active_tasks": 2
}
```

### 查看日志

```bash
# 所有服务
./start.sh logs

# 特定服务
./start.sh logs strix-monitor-backend
./start.sh logs strix-monitor-frontend

# Python 方式
python run.py logs strix-monitor-backend
```

### 性能监控

Monitor Dashboard 提供:
- CPU 和内存使用率
- 活跃任务数量
- 吞吐量指标
- 错误率统计

### 故障排查

**常见问题**:

| 问题 | 解决方案 |
|------|--------|
| 端口被占用 | 修改环境变量 `MONITOR_PORT`, `MONITOR_FRONTEND_PORT` |
| WebSocket 连接失败 | 检查防火墙，确保 8000 端口开放 |
| 数据库锁定 | 停止所有进程，删除 `.db-journal` 文件 |
| 任务卡住 | 重启 Monitor 后端: `./start.sh stop && ./start.sh start` |

## 性能优化

### 前端优化

- 生产构建: `npm run build` 生成优化的静态资源
- CDN: 在 nginx.conf 中配置缓存头
- 压缩: 启用 Gzip 压缩 (已配置)

### 后端优化

- 数据库: 为 `task_id`, `status` 添加索引
- 缓存: 启用 Redis 缓存 (可选)
- 连接池: 调整 `MONITOR_MAX_CONNECTIONS`

### 多线程优化

```python
# 调整工作线程数
MONITOR_TASK_WORKERS=8  # 根据 CPU 核心数调整

# 调整队列大小
MONITOR_TASK_QUEUE_SIZE=200  # 增加缓冲容量
```

## 扩展指南

### 添加新的扫描模块

```python
# strix/agents/custom_agent.py

class CustomAgent(BaseAgent):
    def scan(self, target, options):
        """自定义扫描逻辑"""
        # 实现扫描
        pass
```

在 Monitor 中使用:

```python
# strix-monitor/backend/main.py

from strix.agents import CustomAgent

# 在 task executor 中注册
AGENT_REGISTRY = {
    "custom": CustomAgent(),
    ...
}
```

### 添加新的报告格式

```python
# strix-monitor/backend/main.py

def generate_report(result, format="json"):
    if format == "json":
        return json.dumps(result)
    elif format == "html":
        return render_html_report(result)
    elif format == "pdf":
        return generate_pdf_report(result)
```

### 集成外部工具

```python
# 在 Strix 工具注册表中添加

from strix.tools import register_tool

@register_tool
class ExternalTool:
    def execute(self, target, options):
        # 调用外部工具
        result = subprocess.run([...])
        return parse_result(result)
```

## 安全建议

1. **LLM API 密钥**: 使用环境变量或密钥管理服务
2. **CORS 配置**: 限制允许的源
3. **认证**: 生产环境启用 API 密钥认证
4. **HTTPS**: 生产环境使用 SSL/TLS 证书
5. **输入验证**: 验证所有用户输入
6. **日志记录**: 记录所有扫描活动用于审计

## 故障恢复

### 备份和恢复

```bash
# 备份数据库
cp strix-monitor/strix_monitor.db strix_monitor.db.backup

# 恢复
cp strix_monitor.db.backup strix-monitor/strix_monitor.db
```

### 重置系统

```bash
# 清理所有数据
./start.sh clean

# 重新初始化
./start.sh install
./start.sh start
```

## 技术支持

详见 `strix-monitor/README.md` 和 `strix-monitor/USAGE.md`

---

**最后更新**: 2024-01-01
**维护者**: Strix Team
