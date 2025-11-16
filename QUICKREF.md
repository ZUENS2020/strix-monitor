# Strix + Monitor 快速参考

## 🚀 快速启动命令

```bash
# Python 方式 (推荐，跨平台)
python run.py start          # 开发模式
python run.py production     # 生产模式
python run.py stop           # 停止服务

# 或使用脚本
./start.sh start             # Linux/macOS
start.bat start              # Windows

# 查看所有命令
python run.py --help
```

## 📍 重要地址

| 服务 | 地址 | 说明 |
|------|------|------|
| 前端 | http://localhost:5173 | React 仪表板 |
| 后端 API | http://localhost:8000 | FastAPI 接口 |
| WebSocket | ws://localhost:8000/ws | 实时推送 |
| 生产 | http://localhost | Nginx 反向代理 |
| API 文档 | http://localhost:8000/docs | Swagger UI |

## 🔧 常用命令

| 命令 | 说明 | 示例 |
|------|------|------|
| start | 启动开发环境 | `python run.py start` |
| production | 生产部署 | `python run.py production` |
| full | 完整系统 | `python run.py full` |
| stop | 停止服务 | `python run.py stop` |
| logs | 查看日志 | `python run.py logs` |
| status | 服务状态 | `python run.py status` |
| build | 构建镜像 | `python run.py build` |
| clean | 清理数据 | `python run.py clean` |
| install | 安装依赖 | `python run.py install` |

## 📦 环境配置

```bash
# 复制模板
cp .env.example .env

# 编辑关键配置
STRIX_LLM_PROVIDER=openai          # LLM 提供商
STRIX_LLM_API_KEY=sk-...           # API 密钥
MONITOR_PORT=8000                  # 后端端口
MONITOR_LOG_LEVEL=INFO             # 日志级别
```

## 🌐 Docker Compose 配置

```yaml
# 默认配置 (Monitor 只)
docker-compose up

# 生产配置 (Monitor + Nginx)
docker-compose --profile production up

# 完整配置 (Monitor + Strix + Nginx)
docker-compose --profile strix-main up

# 后台运行
docker-compose up -d
```

## 🔍 故障排查

| 问题 | 解决方案 |
|------|--------|
| 端口被占用 | 修改 .env 中的 MONITOR_PORT |
| WebSocket 失败 | 检查防火墙，重启后端 |
| 数据库错误 | `python run.py clean && python run.py start` |
| 镜像构建失败 | `docker system prune -a && python run.py build` |

## 📊 监控检查

```bash
# 健康检查
curl http://localhost:8000/health

# 服务状态
docker-compose ps

# 实时日志
docker-compose logs -f

# 资源使用
docker stats
```

## 🔒 安全检查清单

- [ ] LLM API 密钥已设置
- [ ] CORS 配置正确
- [ ] 数据库文件权限正确
- [ ] 防火墙已配置
- [ ] 定期备份已设置
- [ ] 日志监控已启用

## 📁 关键文件路径

| 文件 | 说明 |
|------|------|
| `.env` | 环境配置 |
| `docker-compose.yml` | 容器编排 |
| `nginx.conf` | 反向代理配置 |
| `start.sh` / `start.bat` | 启动脚本 |
| `strix-monitor/backend/main.py` | 后端代码 |
| `strix-monitor/src/App.tsx` | 前端代码 |
| `strix-monitor/strix_monitor.db` | 数据库 |
| `strix-monitor/logs/` | 日志文件 |

## 🔄 任务生命周期

```
创建 → 排队 → 执行 → 完成
       ↓     ↑
     暂停 ← 恢复
       ↓
      停止
```

## 📈 性能指标目标

| 指标 | 目标 | 说明 |
|------|------|------|
| API 响应时间 | < 200ms | RESTful 端点 |
| WebSocket 延迟 | < 100ms | 实时推送 |
| 前端加载时间 | < 2s | 首次加载 |
| 数据库查询 | < 100ms | 单条查询 |
| CPU 使用率 | < 80% | 系统整体 |
| 内存使用率 | < 80% | 系统整体 |

## 🔐 API 密钥管理

```bash
# 设置 API 密钥
export STRIX_LLM_API_KEY="sk-..."

# 从文件读取
export STRIX_LLM_API_KEY=$(cat /path/to/key.txt)

# 使用 .env 文件
source .env
```

## 📝 日志级别

| 级别 | 说明 | 用途 |
|------|------|------|
| DEBUG | 详细调试信息 | 开发调试 |
| INFO | 一般信息 | 正常运行 |
| WARNING | 警告信息 | 异常情况 |
| ERROR | 错误信息 | 故障诊断 |
| CRITICAL | 严重错误 | 系统故障 |

## 🚦 服务依赖关系

```
nginx (可选)
  ├─ strix-monitor-backend (必需)
  │   └─ strix_monitor.db (SQLite)
  └─ strix-monitor-frontend (必需)
       └─ strix-monitor-backend (通过 API)

strix-main (可选)
  └─ strix-monitor-backend (通过任务队列)
```

## 💾 备份和恢复

```bash
# 备份数据库
cp strix-monitor/strix_monitor.db strix_monitor.db.backup

# 恢复数据库
cp strix_monitor.db.backup strix-monitor/strix_monitor.db

# 完全重置
python run.py clean

# 恢复并验证
python run.py start
curl http://localhost:8000/health
```

## 📚 文档链接

- [完整集成指南](INTEGRATION.md)
- [Monitor 详细文档](strix-monitor/README.md)
- [API 使用指南](strix-monitor/USAGE.md)
- [部署检查清单](DEPLOYMENT_CHECKLIST.md)
- [项目 README](README.md)
- [贡献指南](CONTRIBUTING.md)

## ⚡ 性能优化建议

```bash
# 增加工作线程 (CPU 核心数)
export MONITOR_TASK_WORKERS=8

# 启用缓存
export MONITOR_CACHE_ENABLED=true

# 增加队列大小
export MONITOR_TASK_QUEUE_SIZE=200

# 调整超时
export MONITOR_TASK_TIMEOUT=600
```

## 🆘 获取帮助

- 📖 查看 [完整文档](INTEGRATION.md)
- 🐛 查看 [故障排查部分](INTEGRATION.md#故障排查)
- 💬 加入 [Discord 社区](https://discord.gg/YjKFvEZSdZ)
- 🐙 提交 [GitHub Issue](https://github.com/usestrix/strix/issues)

---

**最后更新**: 2024-01-01  
**版本**: 1.0.0
