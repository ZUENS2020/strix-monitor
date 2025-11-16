# Strix Monitor 使用指南

## 概述

Strix Monitor是一个独立的Web监控系统，为Strix安全扫描工具提供：
- 实时扫描进度监控
- 漏洞发现可视化
- 任务管理界面
- 24/7 多线程支持

## 系统要求

- Node.js 16+
- Python 3.8+
- pip / npm
- 4GB+ RAM（推荐）
- 2GB+ 磁盘空间

## 快速开始

### 方式1：本地开发运行

#### Windows

```bash
cd strix-monitor
start.bat
```

#### Linux / macOS

```bash
cd strix-monitor
chmod +x start.sh
./start.sh
```

#### 手动启动

**终端1 - 启动后端：**
```bash
cd strix-monitor/backend
pip install -r requirements.txt
python main.py
```

**终端2 - 启动前端：**
```bash
cd strix-monitor
npm install
npm run dev
```

访问 http://localhost:5173

### 方式2：Docker Compose 部署

```bash
cd strix-monitor
docker-compose up -d
```

访问 http://localhost:5173

### 方式3：通过Strix主项目CLI启动

（待实现）
```bash
strix monitor start
strix monitor status
strix monitor stop
```

## 功能特性

### 1. 仪表板 (Dashboard)

**显示内容：**
- 实时扫描进度条
- 发现的漏洞数量
- 运行时间统计
- 历史扫描统计
- 漏洞趋势图表

**操作：**
- 启动新扫描
- 输入扫描目标
- 添加自定义指令

### 2. 任务管理 (Task Manager)

**功能：**
- 查看所有活动扫描
- 暂停/继续扫描
- 停止扫描任务
- 查看任务进度
- 查看发现的漏洞数

**支持操作：**
```
运行中 → 暂停 → 继续 → 完成
运行中 → 停止 → 完成
```

### 3. 日志查看 (Log Viewer)

**功能：**
- 展开/折叠扫描日志
- 实时日志流
- 彩色日志分类：
  - 蓝色: 信息日志 [INFO]
  - 绿色: 警告日志 [ALERT]
  - 灰色: 调试日志 [DEBUG]
  - 红色: 错误日志 [ERROR]

## 多线程架构说明

### 后端多线程设计

#### 1. **核心线程池**
```
ThreadPoolExecutor (4个工作线程)
  ├── Worker-1 ──→ 执行扫描任务
  ├── Worker-2 ──→ 执行扫描任务
  ├── Worker-3 ──→ 执行扫描任务
  └── Worker-4 ──→ 执行扫描任务
```

#### 2. **任务队列**
- 线程安全的Queue
- FIFO队列顺序
- 支持暂停/继续/停止

#### 3. **数据库持久化**
```
SQLite ──→ 保存所有扫描结果
    ├── 扫描元数据
    ├── 进度信息
    ├── 漏洞数据
    └── 日志记录
```

#### 4. **WebSocket实时推送**
```
任务更新 → 事件系统 → WebSocket → 所有客户端
    ├── progress_update (每秒)
    ├── scan_created
    ├── scan_paused
    ├── scan_resumed
    └── scan_completed
```

### 24/7 持续运行

**支持特性：**
- ✅ 后台服务持续运行（不需要手动启动）
- ✅ 自动任务队列处理
- ✅ 自动故障恢复
- ✅ 优雅关闭（等待现有任务完成）
- ✅ 数据持久化（扫描结果保存到数据库）
- ✅ 多客户端连接（同时支持多个浏览器连接）

### 性能指标

| 指标 | 值 |
|------|-----|
| 最大并发扫描 | 4 |
| 内存占用 | ~200MB (基础) + 50MB/扫描 |
| API响应时间 | <100ms |
| WebSocket延迟 | <1s |
| 数据库查询时间 | <50ms |
| 最大连接数 | 100 |

## API 参考

### REST API

#### 启动扫描
```bash
curl -X POST http://localhost:8000/api/scans/start \
  -H "Content-Type: application/json" \
  -d '{
    "target": "https://example.com",
    "instructions": "专注于IDOR漏洞"
  }'
```

响应：
```json
{
  "success": true,
  "scan_id": "uuid-string",
  "data": {
    "id": "uuid-string",
    "name": "Scan-20240101-120000",
    "status": "idle",
    "progress": 0,
    "vulnerabilities": 0,
    "startTime": 1234567890.0,
    "endTime": null,
    "target": "https://example.com"
  }
}
```

#### 获取所有扫描
```bash
curl http://localhost:8000/api/scans
```

#### 获取单个扫描
```bash
curl http://localhost:8000/api/scans/{scan_id}
```

#### 暂停扫描
```bash
curl -X POST http://localhost:8000/api/scans/{scan_id}/pause
```

#### 继续扫描
```bash
curl -X POST http://localhost:8000/api/scans/{scan_id}/resume
```

#### 停止扫描
```bash
curl -X POST http://localhost:8000/api/scans/{scan_id}/stop
```

#### 健康检查
```bash
curl http://localhost:8000/api/health
```

### WebSocket API

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/monitor');

ws.onopen = () => {
  console.log('Connected to monitor');
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log('Received:', message);
};

// 消息类型
// {
//   "type": "initial_data",
//   "data": [...]
// }
// 
// {
//   "type": "progress_update",
//   "data": {
//     "scanId": "uuid",
//     "progress": 50,
//     "vulnerabilities": 3
//   }
// }
//
// {
//   "type": "scan_created",
//   "data": {...}
// }
```

## 配置

### 环境变量

创建 `.env` 文件：

```env
# 服务器配置
FASTAPI_HOST=0.0.0.0
FASTAPI_PORT=8000
DEBUG=false

# 数据库
DATABASE_URL=sqlite:///strix_monitor.db

# 日志
LOG_LEVEL=INFO

# Strix集成
STRIX_API_URL=http://localhost:8000
```

### 配置文件

编辑 `config.ini`：

```ini
[server]
host = 0.0.0.0
port = 8000

[tasks]
max_workers = 4
task_timeout = 3600

[database]
type = sqlite
path = strix_monitor.db
cleanup_days = 30
```

## 高级配置

### 增加工作线程数

编辑 `backend/main.py`：

```python
# 第277行附近
task_queue = TaskQueue(max_workers=8)  # 增加到8个
```

### 更改数据库

使用PostgreSQL而不是SQLite：

```python
# 编辑backend/main.py中的DatabaseManager类
class DatabaseManager:
    def __init__(self, db_url: str = "postgresql://user:pass@localhost/strix"):
        self.db_url = db_url
        # 使用SQLAlchemy或asyncpg连接
```

### 自定义日志级别

```python
# backend/main.py
logging.basicConfig(
    level=logging.DEBUG,  # 或 INFO, WARNING, ERROR
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

## 故障排除

### 1. 后端无法启动

**问题：** `Address already in use`

**解决：**
```bash
# 查找占用端口8000的进程
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux
lsof -i :8000
kill -9 <PID>
```

### 2. WebSocket连接失败

**问题：** `Failed to connect to WebSocket`

**解决：**
- 检查防火墙设置
- 确保后端正在运行：`curl http://localhost:8000/api/health`
- 检查浏览器控制台错误

### 3. 前端无法加载

**问题：** `Cannot GET /`

**解决：**
- 确保前端已构建：`npm run build`
- 检查Vite配置中的代理设置
- 清除浏览器缓存

### 4. 扫描任务卡住

**问题：** 扫描进度不更新

**解决：**
- 检查后端日志：`tail -f logs/strix_monitor.log`
- 重启后端服务
- 检查worker线程状态

### 5. 数据库损坏

**问题：** `database disk image malformed`

**解决：**
```bash
# 备份旧数据库
mv strix_monitor.db strix_monitor.db.bak

# 重启服务（将创建新的数据库）
python backend/main.py
```

## 日志位置

- **后端日志：** `logs/strix_monitor.log`
- **前端日志：** 浏览器开发工具 (F12 → Console)
- **数据库：** `strix_monitor.db`

## 性能优化

### 1. 增加工作线程
```python
task_queue = TaskQueue(max_workers=8)
```

### 2. 使用反向代理
```nginx
server {
    listen 80;
    server_name monitor.example.com;
    
    location / {
        proxy_pass http://localhost:8000;
    }
}
```

### 3. 启用数据库连接池
```python
# 使用SQLAlchemy with connection pooling
from sqlalchemy import create_engine
engine = create_engine('sqlite:///strix_monitor.db', pool_pre_ping=True)
```

### 4. 增加内存
```bash
# Docker运行内存限制
docker run -m 2g strix-monitor
```

## 备份和恢复

### 备份数据库
```bash
cp strix_monitor.db strix_monitor.db.backup.$(date +%Y%m%d)
```

### 导出扫描结果
```bash
# 将来支持导出为JSON/CSV
sqlite3 strix_monitor.db ".dump" > backup.sql
```

## 在生产环境中部署

### 使用Systemd (Linux)

创建 `/etc/systemd/system/strix-monitor.service`：

```ini
[Unit]
Description=Strix Monitor Service
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/strix-monitor
ExecStart=/usr/bin/python3 backend/main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

启动服务：
```bash
sudo systemctl enable strix-monitor
sudo systemctl start strix-monitor
```

### 使用Supervisor

创建 `/etc/supervisor/conf.d/strix-monitor.conf`：

```ini
[program:strix-monitor]
command=/usr/bin/python3 /opt/strix-monitor/backend/main.py
directory=/opt/strix-monitor
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/strix-monitor.log
```

### 使用Nginx反向代理

```nginx
upstream strix_monitor {
    server localhost:8000;
}

server {
    listen 80;
    server_name monitor.example.com;

    location / {
        proxy_pass http://strix_monitor;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 常见问题

### Q: 是否可以远程访问监控？

**A:** 是的。配置服务器IP并使用反向代理（如Nginx）或开放防火墙端口。

### Q: 最多可以运行多少个扫描？

**A:** 同时运行取决于工作线程数（默认4）。队列大小没有限制。

### Q: 扫描数据会保存多久？

**A:** 默认30天。可在 `config.ini` 中修改 `cleanup_days`。

### Q: 是否支持HTTPS？

**A:** 是的。在Nginx反向代理中配置SSL证书。

### Q: 如何与Strix主项目集成？

**A:** （待实现）通过新的CLI命令 `strix monitor`。

## 支持和反馈

- 📧 Email: support@usestrix.com
- 💬 Discord: https://discord.gg/YjKFvEZSdZ
- 🐛 Issue: https://github.com/usestrix/strix/issues

## 许可证

Apache 2.0
