# ⚡ Strix Monitor 快速参考

## 🚀 启动命令

### 一行启动 (推荐)
```bash
cd strix-monitor && python run.py
```

### Docker启动
```bash
docker-compose up -d
```

### 访问
- **前端**: http://localhost:5173
- **后端API**: http://localhost:8000
- **WebSocket**: ws://localhost:8000/ws/monitor

## 📁 重要文件

| 文件 | 用途 |
|------|------|
| `run.py` | 跨平台启动脚本（推荐） |
| `backend/main.py` | FastAPI后端服务 |
| `src/App.tsx` | React主应用 |
| `docker-compose.yml` | Docker编排配置 |
| `README.md` | 项目文档 |
| `USAGE.md` | 使用指南 |

## 🔌 API端点

| 方法 | URL | 功能 |
|------|-----|------|
| POST | /api/scans/start | 启动扫描 |
| GET | /api/scans | 获取所有扫描 |
| GET | /api/scans/{id} | 获取单个扫描 |
| POST | /api/scans/{id}/pause | 暂停扫描 |
| POST | /api/scans/{id}/resume | 继续扫描 |
| POST | /api/scans/{id}/stop | 停止扫描 |
| GET | /api/health | 健康检查 |
| WS | /ws/monitor | WebSocket连接 |

## 📊 UI路由

| 标签 | URL | 内容 |
|------|-----|------|
| 仪表板 | / | 实时进度、统计、图表 |
| 任务管理 | /tasks | 扫描列表、控制 |
| 日志 | /logs | 实时日志查看 |

## 🧵 多线程配置

**增加工作线程数：**

编辑 `backend/main.py` 第277行：
```python
task_queue = TaskQueue(max_workers=8)  # 从4改为8
```

## 💾 数据库

**位置**: `strix_monitor.db`

**备份**:
```bash
cp strix_monitor.db strix_monitor.db.backup
```

**查看**:
```bash
sqlite3 strix_monitor.db "SELECT * FROM scans;"
```

## 🐛 常见问题

### 端口被占用
```powershell
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Linux
lsof -i :8000
kill -9 <PID>
```

### WebSocket连接失败
- 检查防火墙
- 确保后端运行: `curl http://localhost:8000/api/health`

### 内存占用过高
- 减少工作线程数
- 清理旧扫描数据

## 🔧 配置修改

### 后端端口
编辑 `backend/main.py` 最后：
```python
uvicorn.run(app, host="0.0.0.0", port=9000)  # 改为9000
```

### 工作线程
编辑 `backend/main.py`:
```python
task_queue = TaskQueue(max_workers=8)
```

### 日志级别
编辑 `backend/main.py`:
```python
logging.basicConfig(level=logging.DEBUG)
```

## 📦 依赖检查

```bash
# 检查npm
npm --version

# 检查python
python --version

# 检查docker
docker --version
```

## 🔄 更新依赖

```bash
# 前端
npm update

# 后端
pip install --upgrade -r backend/requirements.txt
```

## 📊 性能调优

### 增加并发
- 增加工作线程数 (max_workers)
- 使用PostgreSQL替代SQLite
- 启用缓存

### 降低内存
- 减少工作线程
- 清理过期扫描
- 关闭WebSocket消息频率

## 🚢 生产部署

### Docker方式（推荐）
```bash
docker-compose up -d
docker-compose logs -f
```

### Systemd方式 (Linux)
```bash
sudo cp strix-monitor.service /etc/systemd/system/
sudo systemctl start strix-monitor
sudo systemctl enable strix-monitor
```

### Nginx反向代理
```nginx
server {
    listen 80;
    server_name monitor.example.com;
    location / {
        proxy_pass http://localhost:8000;
    }
}
```

## 📚 文档导航

| 文档 | 内容 |
|------|------|
| **README.md** | 项目概览 |
| **USAGE.md** | 详细使用指南 |
| **DEVELOP.md** | 开发和部署 |
| **QUICKSTART.md** | 快速参考 |
| **CHECKLIST.md** | 完成清单 |
| **DELIVERY.md** | 交付总结 |

## 🆘 获取帮助

```bash
# 查看日志
tail -f logs/strix_monitor.log

# 检查健康状态
curl http://localhost:8000/api/health

# 查看进程
ps aux | grep main.py

# 停止服务
Ctrl+C (或 docker-compose down)
```

## 💡 技巧

### 批量启动
```bash
python run.py start
```

### 仅构建前端
```bash
python run.py build
```

### 仅启动后端
```bash
python run.py backend
```

### 仅启动前端
```bash
python run.py frontend
```

### 仅安装依赖
```bash
python run.py install
```

---

**更多信息见完整文档。祝使用愉快！** 🦉
