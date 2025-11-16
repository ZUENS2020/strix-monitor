# Strix Monitor - 开发和部署指南

## 项目架构

```
┌─────────────────────────────────────────────────┐
│         React Frontend (Vite + TypeScript)      │
│  • Dashboard (仪表板)                            │
│  • Task Manager (任务管理)                       │
│  • Log Viewer (日志查看)                        │
│  • Real-time Updates (实时更新)                  │
└──────────┬──────────────────────────┬───────────┘
           │                          │
       HTTP API                   WebSocket
           │                          │
┌──────────▼──────────────────────────▼───────────┐
│       FastAPI Backend (Python 3.8+)             │
│  • REST API                                      │
│  • WebSocket Server                              │
│  • Task Queue (ThreadPoolExecutor)               │
│  • Database (SQLite)                             │
└──────────┬──────────────────────────┬───────────┘
           │                          │
      Strix Core            SQLite Database
   (待集成)                 (持久化存储)
```

## 本地开发

### 1. 环境设置

```bash
# 克隆项目
git clone https://github.com/usestrix/strix.git
cd strix/strix-monitor

# 创建Python虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

# 安装依赖
npm install
pip install -r backend/requirements.txt
```

### 2. 启动开发服务器

**终端1 - 后端：**
```bash
cd backend
python main.py
```

**终端2 - 前端：**
```bash
npm run dev
```

访问 http://localhost:5173

### 3. 代码结构

```
src/
├── App.tsx                 # 主应用组件
├── main.tsx                # React入口
├── styles.css              # 全局样式
└── components/
    ├── Dashboard.tsx       # 仪表板
    ├── TaskManager.tsx     # 任务管理
    └── LogViewer.tsx       # 日志查看

backend/
├── main.py                 # FastAPI应用
└── requirements.txt        # Python依赖
```

## 生产部署

### 方案1：Docker Compose（推荐）

```bash
# 构建和启动
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止
docker-compose down
```

### 方案2：Systemd (Linux)

```bash
# 1. 构建前端
npm run build

# 2. 安装系统服务
sudo cp strix-monitor.service /etc/systemd/system/

# 3. 启动服务
sudo systemctl daemon-reload
sudo systemctl start strix-monitor
sudo systemctl enable strix-monitor
```

### 方案3：手动启动

```bash
# 1. 构建前端
npm run build

# 2. 启动后端
python backend/main.py
```

然后配置Nginx反向代理。

## 性能优化

### 后端优化

#### 1. 增加工作线程（高并发）

```python
# backend/main.py 第277行
task_queue = TaskQueue(max_workers=8)  # 默认4，增加到8
```

#### 2. 使用PostgreSQL替代SQLite

```python
# 安装依赖
pip install psycopg2-binary sqlalchemy

# 编辑backend/main.py
DATABASE_URL = "postgresql://user:password@localhost/strix_monitor"
```

#### 3. 启用缓存

```python
from functools import lru_cache

@app.get("/api/scans")
@lru_cache(maxsize=128)
async def get_all_scans():
    ...
```

### 前端优化

#### 1. 代码分割

```typescript
// src/App.tsx
const Dashboard = React.lazy(() => import('./components/Dashboard'))
const TaskManager = React.lazy(() => import('./components/TaskManager'))

<Suspense fallback={<Loading />}>
  <Dashboard />
</Suspense>
```

#### 2. 虚拟列表（大量扫描）

```bash
npm install react-window
```

## 监控和日志

### 启用详细日志

```python
# backend/main.py
logging.basicConfig(
    level=logging.DEBUG,  # 从INFO改为DEBUG
    handlers=[
        logging.FileHandler('logs/debug.log'),
        logging.StreamHandler()
    ]
)
```

### 查看日志

```bash
# 实时日志
tail -f logs/strix_monitor.log

# 数据库日志
sqlite3 strix_monitor.db "SELECT * FROM scans WHERE created_at > datetime('now', '-1 hour');"
```

### 健康检查

```bash
curl http://localhost:8000/api/health

# 输出
{
  "status": "healthy",
  "workers": 4,
  "connections": 2,
  "queued_tasks": 1
}
```

## 安全性

### 1. CORS 配置

```python
# backend/main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://example.com"],  # 生产环境限制来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 2. 认证（可选）

```python
from fastapi.security import HTTPBearer

security = HTTPBearer()

@app.post("/api/scans/start")
async def start_scan(credentials: HTTPAuthorizationCredentials = Depends(security)):
    # 验证token
    ...
```

### 3. SSL/TLS

在Nginx中配置：

```nginx
server {
    listen 443 ssl;
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
}
```

## 扩展和自定义

### 添加新的API端点

```python
# backend/main.py
@app.get("/api/custom/endpoint")
async def custom_endpoint():
    """自定义端点"""
    return {"message": "Hello"}
```

### 添加新的React组件

```typescript
// src/components/NewComponent.tsx
import React from 'react'

export default function NewComponent() {
  return <div>My Component</div>
}
```

### 集成Strix核心功能

```python
# backend/main.py (将来)
from strix.agents.StrixAgent import StrixAgent

async def execute_scan(scan: ScanResult):
    agent = StrixAgent(llm_config=...)
    results = await agent.run(scan.target)
    # 保存结果
```

## 故障排除

### 问题：WebSocket连接断开

**症状：** 日志显示 `WebSocketDisconnect`

**解决：**
```python
# 增加心跳
@app.websocket("/ws/monitor")
async def websocket_endpoint(websocket: WebSocket):
    while True:
        try:
            await asyncio.sleep(30)
            await websocket.send_json({"type": "ping"})
        except:
            break
```

### 问题：内存持续增长

**症状：** 进程内存占用不断增加

**解决：**
```python
# 定期清理过期扫描记录
import sqlite3
def cleanup_old_records():
    conn = sqlite3.connect('strix_monitor.db')
    cursor = conn.cursor()
    cursor.execute('''
        DELETE FROM scans 
        WHERE created_at < datetime('now', '-30 days')
    ''')
    conn.commit()
```

### 问题：高CPU占用

**症状：** CPU使用率高达80%以上

**解决：**
1. 减少worker数
2. 增加任务超时
3. 检查是否有无限循环任务

## 测试

### 单元测试

```bash
pytest backend/tests/
```

### 集成测试

```bash
pytest backend/tests/ -v --integration
```

### 性能测试

```bash
# 使用 locust 进行负载测试
pip install locust
locust -f locustfile.py
```

## CI/CD

### GitHub Actions 配置

创建 `.github/workflows/deploy.yml`：

```yaml
name: Deploy Strix Monitor

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Build and push Docker
        run: docker-compose build && docker-compose push
      - name: Deploy to server
        run: ssh user@server 'cd strix-monitor && docker-compose pull && docker-compose up -d'
```

## 更新和维护

### 更新依赖

```bash
# 前端
npm update

# 后端
pip install --upgrade -r backend/requirements.txt
```

### 数据库迁移

```bash
# 创建迁移脚本（如果升级了数据库架构）
python backend/migrations/migrate.py
```

## 成本优化

### 降低资源消耗

1. **减少websocket连接的发送频率**
   ```python
   # 从每秒改为每5秒
   await asyncio.sleep(5)
   ```

2. **使用消息压缩**
   ```python
   import gzip
   data = gzip.compress(json.dumps(message).encode())
   ```

3. **启用数据库连接池**
   ```python
   from sqlalchemy.pool import QueuePool
   ```

## 总结

Strix Monitor 提供了一个完整的、可扩展的实时监控解决方案。通过多线程架构和持久化存储，它可以24/7无间断运行。

关键特性：
- ✅ 实时WebSocket推送
- ✅ 多线程任务队列
- ✅ 数据库持久化
- ✅ 响应式Web UI
- ✅ 生产级部署支持

更多信息请参考 USAGE.md 文档。
