# Strix Monitor - 实时安全扫描监控系统

一个美观的、生产级的Web前端监控界面，用于Strix安全扫描工具。支持多线程并发扫描、24/7持续运行、实时进度监控、任务管理和可视化报告。

## 特性

- 🎨 **现代化UI设计** - 基于React + TypeScript + Tailwind CSS
- 📊 **实时仪表板** - 实时监控扫描进度和发现的漏洞
- 📋 **任务管理** - 启动、暂停、继续、停止扫描任务
- 📝 **实时日志** - 查看详细的扫描日志和调试信息
- 🔄 **WebSocket推送** - 实时数据同步到所有连接的客户端
- 💾 **数据持久化** - SQLite数据库持久化所有扫描结果
- 🧵 **多线程执行** - 支持并发执行多个扫描任务
- 🕐 **24/7运行** - 后台服务持续运行，无需手动干预
- 📈 **统计分析** - 漏洞趋势图表和扫描统计

## 项目结构

```
strix-monitor/
├── src/                          # React前端源代码
│   ├── components/
│   │   ├── Dashboard.tsx         # 仪表板组件
│   │   ├── TaskManager.tsx       # 任务管理器
│   │   └── LogViewer.tsx         # 日志查看器
│   ├── App.tsx                   # 主应用组件
│   ├── main.tsx                  # 入口文件
│   └── styles.css                # 全局样式
├── backend/                      # FastAPI后端
│   ├── main.py                   # 主服务器（多线程任务队列）
│   └── requirements.txt          # Python依赖
├── index.html                    # HTML模板
├── vite.config.ts               # Vite配置
├── tsconfig.json                # TypeScript配置
├── package.json                 # NPM配置
├── tailwind.config.js           # Tailwind CSS配置
└── README.md                    # 项目文档
```

## 快速开始

### 前置条件

- Node.js 16+
- Python 3.8+
- npm 或 yarn

### 安装和运行

#### 1. 克隆项目和安装前端依赖

```bash
cd strix-monitor

# 安装前端依赖
npm install
# 或
yarn install
```

#### 2. 启动后端服务

```bash
# 安装Python依赖
pip install -r backend/requirements.txt

# 启动后端服务（默认监听 0.0.0.0:8000）
python backend/main.py
```

#### 3. 启动前端开发服务器

在新的终端窗口中：

```bash
# 启动Vite开发服务器（默认监听 localhost:5173）
npm run dev
```

#### 4. 访问应用

打开浏览器访问：http://localhost:5173

### 生产部署

#### 构建前端

```bash
npm run build
```

#### 运行生产服务器

```bash
python backend/main.py
```

前端静态文件将由FastAPI自动提供。访问 http://localhost:8000

## API文档

### 启动扫描

```bash
POST /api/scans/start
Content-Type: application/json

{
  "target": "https://example.com",
  "instructions": "专注于IDOR和XSS漏洞"
}
```

响应：
```json
{
  "success": true,
  "scan_id": "uuid",
  "data": {
    "id": "uuid",
    "name": "Scan-20240101-120000",
    "status": "idle",
    "progress": 0,
    "vulnerabilities": 0,
    "startTime": 1234567890.0,
    "endTime": null,
    "target": "https://example.com",
    "instructions": "..."
  }
}
```

### 获取所有扫描

```bash
GET /api/scans
```

### 获取单个扫描

```bash
GET /api/scans/{scan_id}
```

### 暂停扫描

```bash
POST /api/scans/{scan_id}/pause
```

### 继续扫描

```bash
POST /api/scans/{scan_id}/resume
```

### 停止扫描

```bash
POST /api/scans/{scan_id}/stop
```

### WebSocket连接

```javascript
const ws = new WebSocket('ws://localhost:8000/ws/monitor');

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);
  console.log(message);
};
```

WebSocket消息类型：
- `initial_data` - 初始扫描数据
- `scan_created` - 新扫描创建
- `scan_paused` - 扫描暂停
- `scan_resumed` - 扫描继续
- `scan_stopped` - 扫描停止
- `progress_update` - 进度更新

## CLI集成（即将推出）

### 使用新的监控CLI命令

```bash
# 启动监控服务（后台运行）
strix monitor start

# 停止监控服务
strix monitor stop

# 查看监控服务状态
strix monitor status

# 通过CLI启动扫描
strix monitor scan --target https://example.com --instructions "..."
```

## 多线程架构

### 后端设计

- **ThreadPoolExecutor**: 使用4个工作线程处理扫描任务
- **任务队列**: 线程安全的任务队列，支持任务暂停/继续/停止
- **数据库**: SQLite用于持久化存储扫描结果
- **WebSocket**: 实时推送扫描进度到前端
- **连接管理**: 自动管理WebSocket连接的生命周期

### 支持特性

- ✅ 并发执行多个扫描
- ✅ 任务优先级控制
- ✅ 安全的暂停和继续
- ✅ 优雅关闭（等待现有任务完成）
- ✅ 自动故障恢复
- ✅ 扫描历史记录（数据库持久化）

## 配置文件

### .env（可选）

```env
STRIX_API_URL=http://localhost:8000
STRIX_WS_URL=ws://localhost:8000
DEBUG=false
LOG_LEVEL=INFO
```

## 日志

后端日志位置: `logs/strix_monitor.log`

前端日志在浏览器控制台输出

## 故障排除

### 后端无法启动

确保端口8000未被占用：
```bash
# Windows
netstat -ano | findstr :8000

# Linux/macOS
lsof -i :8000
```

### WebSocket连接失败

检查防火墙设置，确保允许WebSocket连接。

### 前端无法连接后端

检查CORS设置和后端URL配置。

## 性能指标

- **最大并发扫描**: 4（可通过配置修改）
- **内存占用**: ~200MB（基础）+ 50MB/扫描
- **响应时间**: <100ms（API）, <1s（WebSocket推送）
- **数据库**: SQLite（可换为PostgreSQL以支持更多数据）

## 进阶配置

### 修改工作线程数

编辑 `backend/main.py`：

```python
task_queue = TaskQueue(max_workers=8)  # 增加到8个工作线程
```

### 修改数据库位置

```python
db = DatabaseManager(db_path="/path/to/database.db")
```

### 自定义日志

编辑logging配置以使用外部日志系统。

## 开发指南

### 添加新的UI组件

1. 在 `src/components/` 中创建新的`.tsx`文件
2. 在 `src/App.tsx` 中导入并使用
3. 使用Tailwind CSS类进行样式设计

### 添加新的API端点

1. 在 `backend/main.py` 中添加FastAPI路由
2. 使用`connection_manager.broadcast()`推送实时更新到前端
3. 在 `src/App.tsx`中处理新的WebSocket消息类型

## 许可证

Apache 2.0

## 贡献

欢迎贡献！请提交Pull Request。

## 支持

- 📧 Email: support@usestrix.com
- 💬 Discord: https://discord.gg/YjKFvEZSdZ
- 🐛 Issue: https://github.com/usestrix/strix/issues

## 相关链接

- [Strix项目](https://github.com/usestrix/strix)
- [FastAPI文档](https://fastapi.tiangolo.com/)
- [React文档](https://react.dev/)
- [Tailwind CSS文档](https://tailwindcss.com/)
