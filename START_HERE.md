# 🚀 从这里开始

欢迎来到 **Strix + Monitor** 项目！

这是一个完整的、生产就绪的安全扫描和实时监控系统。

---

## ⚡ 3 分钟快速启动

### 第 1 步: 配置环境

```bash
cd strix-main
cp .env.example .env
```

编辑 `.env` 文件，设置以下三个关键变量:

```
STRIX_LLM_PROVIDER=openai          # 或 anthropic
STRIX_LLM_MODEL=gpt-4             # 使用的模型
STRIX_LLM_API_KEY=sk-...          # 你的 API 密钥
```

### 第 2 步: 启动系统

```bash
# 最简单的方式 (跨平台)
python run.py start

# 或使用脚本
./start.sh start        # Linux/macOS
start.bat start         # Windows
```

### 第 3 步: 打开浏览器

访问 **http://localhost:5173**

🎉 **完成！** 你的 Strix Monitor 仪表板已启动。

---

## 📚 了解更多

根据你的需求选择：

### 我想...

| 需求 | 文档 | 描述 |
|------|------|------|
| **快速了解项目** | [📋 完成总结](COMPLETION_SUMMARY.md) | 项目成果概览 |
| **查看常用命令** | [🎯 快速参考](QUICKREF.md) | 命令速查和常见问题 |
| **深入了解系统** | [📖 完整指南](INTEGRATION.md) | 详细的技术文档 |
| **部署到生产** | [✅ 部署清单](DEPLOYMENT_CHECKLIST.md) | 完整的验收标准 |
| **查找所有资源** | [📚 资源索引](INDEX.md) | 完整的文档导航 |
| **查看交付清单** | [📦 文件清单](FILES_MANIFEST.md) | 所有交付的文件 |
| **查看项目统计** | [📊 交付报告](DELIVERY_REPORT.md) | 详细的项目统计 |
| **开发和贡献** | [🔧 Monitor 开发](strix-monitor/DEVELOP.md) | 开发指南 |

---

## 🎯 核心功能

- **📊 实时仪表板** - 监控扫描进度和结果
- **📝 任务管理** - 创建、控制和管理扫描任务
- **📋 日志查看** - 实时日志流和搜索
- **⚡ WebSocket** - 低延迟实时数据推送
- **🔄 多线程** - 支持并发任务执行
- **💾 数据持久化** - SQLite 数据库自动保存
- **🐳 容器化** - Docker 和 Docker Compose 支持
- **🌍 跨平台** - Windows、Linux、macOS 统一支持

---

## 🔧 常用命令

```bash
# 启动系统
python run.py start                  # 开发模式
python run.py production             # 生产模式 (含 Nginx)
python run.py full                   # 完整系统

# 管理系统
python run.py logs                   # 查看日志
python run.py status                 # 查看状态
python run.py stop                   # 停止服务

# 维护系统
python run.py build                  # 构建镜像
python run.py install                # 安装依赖
python run.py clean                  # 清理数据

# 帮助和验证
python run.py --help                 # 查看所有命令
python verify_project.py             # 验证项目完整性
```

---

## 📍 重要地址

| 服务 | 地址 |
|------|------|
| 前端仪表板 | http://localhost:5173 |
| API 端点 | http://localhost:8000 |
| API 文档 | http://localhost:8000/docs |
| WebSocket | ws://localhost:8000/ws |
| 生产环境 | http://localhost (启动 production 后) |

---

## 🆘 遇到问题？

### 常见问题

| 问题 | 解决方案 |
|------|--------|
| "找不到 python" | 确保 Python 3.12+ 已安装 |
| "Docker 未运行" | 启动 Docker 后重试 |
| "端口被占用" | 修改 `.env` 中的 MONITOR_PORT |
| "WebSocket 连接失败" | 检查防火墙设置 |

### 获取帮助

1. **查看快速参考**: [QUICKREF.md](QUICKREF.md) 有故障排查部分
2. **查看完整指南**: [INTEGRATION.md](INTEGRATION.md) 有详细的问题排查
3. **运行验证脚本**: `python verify_project.py` 检查项目完整性
4. **加入社区**: [Discord](https://discord.gg/YjKFvEZSdZ)

---

## 📚 文档导航

```
项目根目录/
├── START_HERE.md                    ← 你在这里
├── README.md                        ← 项目说明
├── INDEX.md                         ← 完整资源索引
│
├── 快速开始
│   ├── COMPLETION_SUMMARY.md        ← 项目完成总结
│   ├── QUICKREF.md                  ← 快速参考卡片
│   └── FINAL_DELIVERY.md            ← 最终交付说明
│
├── 详细文档
│   ├── INTEGRATION.md               ← 完整集成指南
│   ├── DEPLOYMENT_CHECKLIST.md      ← 部署检查清单
│   └── PROJECT_SUMMARY.md           ← 项目总结
│
├── 项目信息
│   ├── FILES_MANIFEST.md            ← 文件清单
│   ├── DELIVERY_REPORT.md           ← 交付报告
│   └── DELIVERY_CONFIRMATION.md     ← 交付确认
│
└── Monitor 系统 (strix-monitor/)
    ├── README.md                    ← Monitor 说明
    ├── USAGE.md                     ← API 使用指南
    ├── DEVELOP.md                   ← 开发指南
    └── QUICKSTART.md                ← 快速开始
```

---

## ✨ 项目亮点

✅ **完整的应用** - React 前端 + FastAPI 后端  
✅ **美观的界面** - 现代化设计，支持暗黑模式  
✅ **实时通信** - WebSocket 双向推送，延迟 < 100ms  
✅ **生产级部署** - Docker、Nginx、多环境支持  
✅ **丰富的文档** - 4000+ 行详细说明  
✅ **易于使用** - 三行命令启动系统  

---

## 🎓 学习路径

### 初级用户 (3 分钟)

1. 按上面的"3 分钟快速启动"操作
2. 访问 http://localhost:5173
3. 创建一个测试任务
4. 观察实时更新

### 中级用户 (30 分钟)

1. 阅读 [COMPLETION_SUMMARY.md](COMPLETION_SUMMARY.md)
2. 阅读 [QUICKREF.md](QUICKREF.md)
3. 尝试不同的启动命令
4. 查看 API 文档 (http://localhost:8000/docs)

### 高级用户 (1-2 小时)

1. 阅读 [INTEGRATION.md](INTEGRATION.md)
2. 阅读 [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md)
3. 部署到生产环境
4. 配置 SSL/TLS 和认证
5. 查看源代码和贡献

---

## 🚀 后续步骤

### 现在就做

1. ✅ 按上面的 3 步快速启动
2. ✅ 访问仪表板
3. ✅ 创建测试任务

### 今天就做

4. ☐ 配置你的 LLM API 密钥
5. ☐ 阅读 [QUICKREF.md](QUICKREF.md)
6. ☐ 了解可用的命令

### 本周就做

7. ☐ 尝试生产部署: `python run.py production`
8. ☐ 配置备份和恢复
9. ☐ 设置日志监控

### 本月就做

10. ☐ 部署到你的服务器
11. ☐ 配置 SSL/TLS
12. ☐ 设置自动化测试

---

## 💡 贴士和技巧

### 使用开发模式调试

```bash
python run.py dev
# 在两个终端中分别运行:
# 终端 1: cd strix-monitor/backend && python main.py
# 终端 2: cd strix-monitor && npm run dev
```

### 查看实时日志

```bash
python run.py logs [service-name]
# 例如:
python run.py logs strix-monitor-backend
python run.py logs strix-monitor-frontend
```

### 构建生产镜像

```bash
python run.py build
# 或构建特定服务:
python run.py build strix-monitor-backend
```

---

## 📞 项目链接

- **主页**: [usestrix.com](https://usestrix.com)
- **GitHub**: [usestrix/strix](https://github.com/usestrix/strix)
- **Discord**: [加入社区](https://discord.gg/YjKFvEZSdZ)
- **文档**: 所有文档都在本项目中

---

## 📝 许可证

Apache License 2.0

---

## 🎊 开始你的旅程！

```bash
# 复制配置
cp .env.example .env

# 编辑 .env (设置 API 密钥)
# 编辑器打开: code .env  (VS Code)

# 启动系统
python run.py start

# 访问仪表板
open http://localhost:5173
```

**享受使用 Strix + Monitor！** 🚀

---

**项目版本**: 1.0.0  
**最后更新**: 2024-01-01  
**状态**: ✅ 生产就绪

如有任何问题，查看 [INDEX.md](INDEX.md) 找到相关文档。
