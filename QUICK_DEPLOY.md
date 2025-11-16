# ⚡ Strix 快速部署检查清单

快速参考，用于快速部署 Strix + Monitor 系统。

## 📋 部署前检查

在开始部署之前，请确保满足以下条件：

### ✅ 系统要求检查

- [ ] Windows 10+ / macOS 10.14+ / Ubuntu 20.04+
- [ ] Python 3.12 或更高版本 (`python --version`)
- [ ] Docker Desktop 已安装并运行 (`docker --version`)
- [ ] Docker Compose v2+ (`docker-compose --version`)
- [ ] 至少 20GB 磁盘空间可用 (`df -h` 或 `Get-Volume`)
- [ ] 至少 4GB 内存可用 (建议 8GB+)
- [ ] 互联网连接稳定

### ✅ 项目文件检查

- [ ] `strix/` 目录存在
- [ ] `strix-monitor/` 目录存在
- [ ] `docker-compose.yml` 文件存在
- [ ] `pyproject.toml` 文件存在
- [ ] `.env.example` 文件存在
- [ ] `deploy.py` 部署脚本存在
- [ ] `check_logic.py` 检查脚本存在

---

## 🚀 3分钟快速部署

### 步骤 1: 验证环境 (30秒)

```bash
python check_logic.py
```

**预期结果**: ✅ 通过: 45, ❌ 失败: 0

或运行:

```bash
python deploy.py check
```

**预期结果**: ✅ 环境检查通过!

**任务**: ☐ 环境检查完成

### 步骤 2: 准备部署 (30秒)

```bash
python deploy.py prepare
```

**预期结果**: ✅ 部署环境已准备就绪

**任务**: ☐ 部署环境已准备

### 步骤 3: 启动服务 (2分钟)

```bash
python deploy.py up start
```

**预期结果**:
```
✅ 服务已启动
✅ 后端 API 就绪
✅ 前端 就绪
```

**任务**: ☐ 服务已启动

### 步骤 4: 验证访问 (1分钟)

打开浏览器访问:

- [ ] http://localhost:5173 - Monitor 仪表板
- [ ] http://localhost:8000 - API 端点
- [ ] http://localhost:8000/docs - API 文档

**任务**: ☐ 已验证所有服务可访问

---

## 📦 完整部署 (一键部署)

如果你想从头开始完整部署 (包含 Nginx、所有依赖等):

```bash
python deploy.py full-deploy
```

这会自动:

1. ✅ 检查环境
2. ✅ 准备部署
3. ✅ 安装依赖
4. ✅ 构建 Docker 镜像
5. ✅ 启动服务
6. ✅ 验证部署

**预期时间**: 15-30 分钟 (取决于网络速度)

**任务**: ☐ 完整部署完成

---

## 🔧 LLM API 配置 (必需)

### 获取 API 密钥

部署前需要配置 LLM (大语言模型) 的 API 密钥。

#### 选项 1: OpenAI

1. 访问: https://platform.openai.com/api-keys
2. 创建新的 API 密钥
3. 复制密钥

#### 选项 2: Anthropic

1. 访问: https://console.anthropic.com/
2. 创建新的 API 密钥
3. 复制密钥

### 配置密钥

编辑 `.env` 文件:

```bash
code .env              # VS Code
nano .env              # Linux/macOS
notepad .env           # Windows
```

设置以下变量:

```env
# 选择 OpenAI
STRIX_LLM_PROVIDER=openai
STRIX_LLM_MODEL=gpt-4
STRIX_LLM_API_KEY=sk-your-key-here

# 或选择 Anthropic
STRIX_LLM_PROVIDER=anthropic
STRIX_LLM_MODEL=claude-sonnet-4-5
STRIX_LLM_API_KEY=sk-ant-your-key-here
```

**任务**: ☐ LLM API 密钥已配置

---

## 📊 部署状态检查

### 查看服务状态

```bash
python run.py status
```

或:

```bash
docker-compose ps
```

**预期输出** (所有容器 STATUS 应为 Up):

```
NAME                        STATUS
strix-monitor-backend       Up 2 minutes
strix-monitor-frontend      Up 2 minutes
strix-nginx (可选)          Up 2 minutes
```

**任务**: ☐ 已检查所有服务状态

### 查看实时日志

```bash
# 所有服务的日志
python run.py logs

# 特定服务的日志
python run.py logs strix-monitor-backend
python run.py logs strix-monitor-frontend

# 最后 50 行日志
docker-compose logs --tail=50
```

**任务**: ☐ 已查看日志确认无错误

---

## 🧪 功能测试

### 测试 1: 前端访问

- [ ] 打开 http://localhost:5173
- [ ] 看到 Monitor 仪表板
- [ ] 页面加载正常，无错误

**任务**: ☐ 前端功能正常

### 测试 2: API 端点

```bash
# 测试健康检查端点
curl http://localhost:8000/api/health

# 预期输出
# {"status":"ok"}
```

**任务**: ☐ API 端点正常

### 测试 3: WebSocket 连接

在浏览器控制台测试:

```javascript
const ws = new WebSocket('ws://localhost:8000/ws');
ws.onopen = () => console.log('Connected!');
ws.onmessage = (e) => console.log('Message:', e.data);
```

**任务**: ☐ WebSocket 连接正常

### 测试 4: 创建扫描任务

1. 访问 http://localhost:5173
2. 点击 "Create New Task"
3. 输入目标 URL: `https://example.com`
4. 点击 "Start Scan"
5. 观察任务状态更新

**任务**: ☐ 可以创建和运行扫描任务

---

## ⚠️ 常见问题快速解决

### ❌ "Docker 未运行"

```bash
# 启动 Docker Desktop (Windows/macOS)
# 或运行 (Linux):
sudo systemctl start docker
```

**任务**: ☐ Docker 已运行

### ❌ "端口被占用"

```bash
# Windows PowerShell - 查找占用 8000 端口的进程
Get-NetTCPConnection -LocalPort 8000

# 杀死进程
Stop-Process -Id <PID> -Force

# 或修改 .env 中的 MONITOR_PORT=8001
```

**任务**: ☐ 端口问题已解决

### ❌ "内存不足"

1. 关闭其他应用
2. 增加 Docker Desktop 内存:
   - Docker → Preferences → Resources → Memory
   - 设置为 4GB 或更高

**任务**: ☐ 内存已分配足够

### ❌ "构建镜像失败"

```bash
# 删除旧镜像
docker system prune -a

# 重新构建
python deploy.py build
```

**任务**: ☐ 镜像问题已解决

---

## 📝 部署完成清单

部署成功后，完成以下检查:

### 基础设置

- [ ] 所有服务已启动
- [ ] 前端可以访问
- [ ] API 端点可用
- [ ] WebSocket 连接正常
- [ ] 无错误日志

### 功能验证

- [ ] 可以创建新任务
- [ ] 任务实时状态更新
- [ ] 可以查看日志
- [ ] 可以停止任务

### 生产准备 (可选)

- [ ] 配置 SSL/TLS
- [ ] 启用认证
- [ ] 配置备份策略
- [ ] 设置监控告警
- [ ] 配置日志收集

---

## 🎯 后续步骤

### 立即

1. ✅ 创建你的第一个扫描任务
2. ✅ 查看实时扫描进度
3. ✅ 下载扫描报告

### 今天

4. ☐ 阅读完整的集成指南: [INTEGRATION.md](INTEGRATION.md)
5. ☐ 查看 API 文档: http://localhost:8000/docs
6. ☐ 尝试更复杂的扫描配置

### 本周

7. ☐ 配置生产环境 (SSL、认证等)
8. ☐ 设置自动备份
9. ☐ 部署到服务器

### 本月

10. ☐ 集成到 CI/CD 流程
11. ☐ 配置告警和监控
12. ☐ 制定安全扫描计划

---

## 📚 相关文档

| 文档 | 用途 |
|------|------|
| [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) | 完整部署指南 |
| [INTEGRATION.md](INTEGRATION.md) | 技术集成指南 |
| [QUICKREF.md](QUICKREF.md) | 常用命令速参 |
| [README.md](README.md) | 项目说明 |

---

## 🆘 获取帮助

遇到问题？

1. 查看 [QUICKREF.md](QUICKREF.md) 的故障排查部分
2. 查看 [INTEGRATION.md](INTEGRATION.md) 的详细技术文档
3. 查看服务日志: `python run.py logs`
4. 运行项目检查: `python check_logic.py`
5. 联系支持: https://discord.gg/YjKFvEZSdZ

---

## ✨ 部署成功标志

✅ 当你看到以下内容时，说明部署成功了:

```
✅ 服务已启动
✅ 后端 API 就绪
✅ 前端 就绪

📍 访问地址:
   🌐 前端仪表板: http://localhost:5173
   🔌 API 端点: http://localhost:8000
   📖 API 文档: http://localhost:8000/docs

🎉 快速部署完成!
```

**祝贺你！你的 Strix Monitor 系统已经准备就绪！🚀**

---

## 📞 快速命令参考

```bash
# 快速启动 (3分钟)
python deploy.py quick-start

# 完整部署
python deploy.py full-deploy

# 检查环境
python deploy.py check
python check_logic.py

# 管理服务
python run.py start          # 启动
python run.py stop           # 停止
python run.py status         # 查看状态
python run.py logs           # 查看日志
python run.py logs <service> # 查看特定服务日志

# 清理
python run.py clean          # 清理所有数据和容器
```

---

**最后更新**: 2025-01-01
**状态**: ✅ 生产就绪
