# Strix + Monitor 部署检查清单

## 📋 系统要求

- [ ] Docker 已安装 (≥ 20.10)
- [ ] Docker Compose 已安装 (≥ 2.0)
- [ ] Python 3.12+ 已安装
- [ ] Node.js 18+ 已安装 (仅开发模式)
- [ ] npm 或 yarn 已安装 (仅开发模式)
- [ ] 8GB+ RAM 可用
- [ ] 5GB+ 磁盘空间可用

## 🔧 初始化步骤

### 1. 项目准备

- [ ] 克隆或下载 Strix 项目
- [ ] 进入项目目录: `cd strix-main`
- [ ] 检查项目结构:
  - [ ] `strix/` 目录存在
  - [ ] `strix-monitor/` 目录存在
  - [ ] `docker-compose.yml` 存在
  - [ ] `.env.example` 存在

### 2. 环境配置

- [ ] 复制环境配置: `cp .env.example .env`
- [ ] 编辑 `.env` 文件:
  - [ ] 设置 `STRIX_LLM_PROVIDER` (openai/anthropic/other)
  - [ ] 设置 `STRIX_LLM_MODEL` (gpt-4/claude-sonnet/other)
  - [ ] 设置 `STRIX_LLM_API_KEY` (你的 API 密钥)
  - [ ] (可选) 设置其他配置如端口、日志级别等

### 3. 依赖安装

```bash
# 安装所有依赖 (自动)
python run.py install

# 或手动安装
npm install           # 在 strix-monitor 目录
pip install -r strix-monitor/backend/requirements.txt
```

- [ ] 前端依赖安装成功
- [ ] 后端依赖安装成功
- [ ] 没有警告或错误

### 4. Docker 镜像构建

```bash
# 构建所有镜像
python run.py build

# 或选择性构建
docker-compose build strix-monitor-backend
docker-compose build strix-monitor-frontend
```

- [ ] `strix-monitor-backend` 镜像构建成功
- [ ] `strix-monitor-frontend` 镜像构建成功
- [ ] (可选) `strix-main` 镜像构建成功

## 🚀 开发环境启动

### 开发模式

```bash
python run.py start
```

**检查项**:
- [ ] 后端服务启动 (http://localhost:8000)
- [ ] 前端服务启动 (http://localhost:5173)
- [ ] WebSocket 连接正常 (ws://localhost:8000/ws)
- [ ] 前端可访问: http://localhost:5173

**验证**:
```bash
# 检查后端健康状态
curl http://localhost:8000/health

# 输出应为:
# {"status":"healthy","database":"connected","workers":4,"active_tasks":0}
```

- [ ] 后端健康检查通过
- [ ] 前端可以看到仪表板
- [ ] 可以看到 "No tasks yet" 消息

### 测试功能

- [ ] 创建新任务:
  1. 打开前端
  2. 点击 "New Task"
  3. 填写表单
  4. 点击 "Create"
  
- [ ] 查看任务列表
- [ ] 查看实时日志
- [ ] 打开浏览器开发者工具:
  - [ ] 没有 WebSocket 错误
  - [ ] 没有 CORS 错误
  - [ ] Console 中没有错误

## 🌐 生产环境部署

### 生产部署

```bash
python run.py production
```

**检查项**:
- [ ] Nginx 容器启动 (http://localhost)
- [ ] Monitor 后端启动
- [ ] Monitor 前端启动
- [ ] 反向代理工作正常

**验证**:
```bash
# 测试反向代理
curl http://localhost/api/health
curl http://localhost/ws  # 会升级为 WebSocket

# 访问前端
open http://localhost
```

- [ ] http://localhost 可访问
- [ ] 前端加载正常
- [ ] API 调用成功
- [ ] WebSocket 连接正常

### SSL/TLS 配置 (可选)

- [ ] 准备 SSL 证书文件
- [ ] 编辑 `nginx.conf`:
  - [ ] 设置 `ssl_certificate` 路径
  - [ ] 设置 `ssl_certificate_key` 路径
- [ ] 配置 HTTPS 监听:
  - [ ] `listen 443 ssl http2;`
  - [ ] `listen [::]:443 ssl http2;`
- [ ] 重启 Nginx
- [ ] 验证 HTTPS 连接

## 🔒 安全检查

### API 安全

- [ ] CORS 配置正确 (仅允许受信源)
- [ ] (可选) API 密钥认证已启用
  - [ ] 设置 `MONITOR_ENABLE_AUTH=true`
  - [ ] 设置 `MONITOR_API_KEY=<secure-key>`
- [ ] (可选) 输入验证启用

### 数据安全

- [ ] LLM API 密钥使用环境变量
- [ ] 数据库文件权限正确: `chmod 600 strix_monitor.db`
- [ ] 定期备份数据库
- [ ] (生产环境) 启用日志审计

### 网络安全

- [ ] 防火墙配置:
  - [ ] 允许端口 80 (HTTP)
  - [ ] 允许端口 443 (HTTPS, 如使用 SSL)
  - [ ] 仅允许必要的入站流量
- [ ] (可选) 配置 WAF (Web 应用防火墙)
- [ ] (可选) 启用 DDoS 防护

## 📊 监控和日志

### 日志验证

```bash
# 查看所有服务日志
python run.py logs

# 查看特定服务日志
python run.py logs strix-monitor-backend
python run.py logs strix-monitor-frontend
```

- [ ] 应用日志可访问
- [ ] 错误日志正常 (没有异常错误)
- [ ] 日志文件位置: `strix-monitor/logs/`

### 健康检查

```bash
# 检查服务状态
python run.py status

# 输出应显示所有容器 "Up" 状态
```

- [ ] 所有容器运行正常
- [ ] CPU 使用率正常 (< 80%)
- [ ] 内存使用率正常 (< 80%)
- [ ] 没有僵尸进程

### 性能指标

- [ ] Monitor 后端响应时间 < 200ms
- [ ] 前端页面加载时间 < 2s
- [ ] WebSocket 延迟 < 100ms
- [ ] 数据库查询时间 < 100ms

## 🔄 持续运维

### 日常检查

- [ ] **每天**: 检查错误日志和异常
- [ ] **每周**: 检查系统资源使用情况
- [ ] **每月**: 更新依赖和安全补丁

### 定期维护

- [ ] **备份**:
  - [ ] 每天备份数据库
  - [ ] 备份存储在单独的位置
  - [ ] 测试备份恢复流程

- [ ] **更新**:
  - [ ] 定期检查 Docker 镜像更新
  - [ ] 更新 Python 依赖
  - [ ] 更新 npm 依赖

- [ ] **清理**:
  - [ ] 定期清理日志 (> 30 天)
  - [ ] 清理旧的容器和镜像
  - [ ] 定期清理临时文件

### 故障恢复

- [ ] 测试备份恢复程序:
  ```bash
  # 备份数据库
  cp strix-monitor/strix_monitor.db strix_monitor.db.backup
  
  # 模拟故障，清理数据
  python run.py clean
  
  # 恢复数据库
  cp strix_monitor.db.backup strix-monitor/strix_monitor.db
  
  # 验证恢复
  python run.py start
  ```

- [ ] 记录恢复过程
- [ ] 更新故障恢复文档

## 🐛 常见问题排查

### 启动问题

- [ ] 检查 Docker 运行状态: `docker ps`
- [ ] 检查端口占用: 
  - 8000 (后端)
  - 5173 (前端)
  - 80/443 (Nginx, 生产模式)
- [ ] 检查环境变量: `printenv | grep STRIX`
- [ ] 查看详细日志: `python run.py logs`

### 连接问题

- [ ] 检查网络连接: `ping localhost:8000`
- [ ] 检查防火墙设置
- [ ] 检查 DNS 解析
- [ ] 验证 WebSocket: 浏览器开发者工具 > Network > WS

### 性能问题

- [ ] 检查系统资源: `docker stats`
- [ ] 增加工作线程: `MONITOR_TASK_WORKERS=8`
- [ ] 启用缓存: `MONITOR_CACHE_ENABLED=true`
- [ ] 优化数据库: 添加索引

### 数据问题

- [ ] 检查数据库连接: 
  ```bash
  python run.py logs strix-monitor-backend | grep -i database
  ```
- [ ] 检查磁盘空间: `df -h`
- [ ] 验证数据库完整性
- [ ] 恢复数据库备份

## 📝 文档检查

- [ ] [README.md](README.md) - 已阅读项目概述
- [ ] [.env.example](.env.example) - 理解所有配置选项
- [ ] [INTEGRATION.md](INTEGRATION.md) - 理解集成架构
- [ ] [strix-monitor/README.md](strix-monitor/README.md) - Monitor 系统文档
- [ ] [strix-monitor/USAGE.md](strix-monitor/USAGE.md) - API 和 WebSocket 文档
- [ ] [CONTRIBUTING.md](CONTRIBUTING.md) - 贡献指南

## ✅ 最终验收

### 功能验收

- [ ] 前端可以创建新任务
- [ ] 后端可以接收任务
- [ ] 任务执行状态可以在前端看到
- [ ] 日志可以在前端实时查看
- [ ] 可以暂停、恢复、停止任务
- [ ] 任务完成后显示结果

### 性能验收

- [ ] 系统响应时间正常
- [ ] CPU 使用率 < 80%
- [ ] 内存使用率 < 80%
- [ ] 没有内存泄漏

### 可靠性验收

- [ ] 服务可以正常启动和停止
- [ ] 数据持久化正常
- [ ] 故障恢复流程有效
- [ ] 日志记录完整

### 安全验收

- [ ] 敏感数据通过环境变量管理
- [ ] API 端点权限控制正确
- [ ] 输入数据验证正常
- [ ] 没有已知安全漏洞

## 🎉 部署完成

当所有检查项都完成时，您的 Strix + Monitor 系统已准备好投入使用！

### 后续步骤

1. **配置 CI/CD**:
   - 集成 GitHub Actions 或其他 CI/CD 系统
   - 配置自动化扫描触发

2. **用户培训**:
   - 培训用户使用前端界面
   - 培训运维人员维护系统

3. **监控告警**:
   - 配置错误告警
   - 配置性能告警
   - 配置审计日志

4. **持续改进**:
   - 收集用户反馈
   - 优化性能
   - 增加新功能

---

**最后更新**: 2024-01-01
**版本**: 1.0.0
