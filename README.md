<p align="center">
  <a href="https://usestrix.com/">
    <img src=".github/logo.png" width="150" alt="Strix Logo">
  </a>
</p>

<h1 align="center">Strix</h1>

<h2 align="center">Open-source AI Hackers to secure your Apps</h2>

<div align="center">

[![Python](https://img.shields.io/pypi/pyversions/strix-agent?color=3776AB)](https://pypi.org/project/strix-agent/)
[![PyPI](https://img.shields.io/pypi/v/strix-agent?color=10b981)](https://pypi.org/project/strix-agent/)
[![PyPI Downloads](https://static.pepy.tech/personalized-badge/strix-agent?period=total&units=INTERNATIONAL_SYSTEM&left_color=GREY&right_color=RED&left_text=Downloads)](https://pepy.tech/projects/strix-agent)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)

[![GitHub Stars](https://img.shields.io/github/stars/usestrix/strix)](https://github.com/usestrix/strix)
[![Discord](https://img.shields.io/badge/Discord-%235865F2.svg?&logo=discord&logoColor=white)](https://discord.gg/YjKFvEZSdZ)
[![Website](https://img.shields.io/badge/Website-usestrix.com-2d3748.svg)](https://usestrix.com)

<a href="https://trendshift.io/repositories/15362" target="_blank"><img src="https://trendshift.io/api/badge/repositories/15362" alt="usestrix%2Fstrix | Trendshift" style="width: 250px; height: 55px;" width="250" height="55"/></a>

</div>

<br>

<div align="center">
  <img src=".github/screenshot.png" alt="Strix Demo" width="800" style="border-radius: 16px;">
</div>

<br>

> [!TIP]
> **New!** Strix now integrates seamlessly with GitHub Actions and CI/CD pipelines. Automatically scan for vulnerabilities on every pull request and block insecure code before it reaches production!

---

## 🦉 Strix Overview

Strix are autonomous AI agents that act just like real hackers - they run your code dynamically, find vulnerabilities, and validate them through actual proof-of-concepts. Built for developers and security teams who need fast, accurate security testing without the overhead of manual pentesting or the false positives of static analysis tools.

**Key Capabilities:**

- 🔧 **Full hacker toolkit** out of the box
- 🤝 **Teams of agents** that collaborate and scale
- ✅ **Real validation** with PoCs, not false positives
- 💻 **Developer‑first** CLI with actionable reports
- 🔄 **Auto‑fix & reporting** to accelerate remediation


## 🎯 Use Cases

- **Application Security Testing** - Detect and validate critical vulnerabilities in your applications
- **Rapid Penetration Testing** - Get penetration tests done in hours, not weeks, with compliance reports
- **Bug Bounty Automation** - Automate bug bounty research and generate PoCs for faster reporting
- **CI/CD Integration** - Run tests in CI/CD to block vulnerabilities before reaching production

---

## 🚀 Quick Start

**Prerequisites:**
- Docker (running)
- Python 3.12+
- An LLM provider key (e.g. [get OpenAI API key](https://platform.openai.com/api-keys) or use a local LLM)

### Installation & First Scan

```bash
# Install Strix
pipx install strix-agent

# Configure your AI provider
export STRIX_LLM="openai/gpt-5"
export LLM_API_KEY="your-api-key"

# Run your first security assessment
strix --target ./app-directory
```

### 🎯 With Integrated Monitor Dashboard

```bash
# Start Monitor Dashboard (开发模式)
python run.py start

# Or using bash/batch scripts
./start.sh start        # Linux/macOS
start.bat start         # Windows

# Access the dashboard
open http://localhost:5173
```

> [!NOTE]
> First run automatically pulls the sandbox Docker image. Results are saved to `agent_runs/<run-name>` and appear in the Monitor Dashboard.

## 🎉 新功能：集成的实时监控仪表板

Strix 现在包含完整的**实时监控系统**，提供美观的 Web 界面来追踪扫描进度、管理任务和查看日志。

### Monitor 仪表板特性

- **📊 实时仪表板** - 监控扫描进度、任务状态和漏洞发现
- **🎯 任务管理** - 创建、暂停、恢复和停止扫描任务
- **📝 日志查看器** - 实时查看扫描日志和调试信息
- **📈 数据可视化** - 图表展示漏洞严重程度分布
- **🔄 WebSocket 实时推送** - 低延迟的双向通信

### 快速开始 Monitor

```bash
# 开发模式启动 (所有平台)
python run.py start

# 生产模式启动 (包含 Nginx 反向代理)
python run.py production

# 访问仪表板
open http://localhost:5173
```

**详见**: [集成指南](INTEGRATION.md) | [Monitor 文档](strix-monitor/README.md)

---

## 🏆 企业平台

想跳过设置？试试我们云托管版本 **[usestrix.com](https://usestrix.com)**

我们的托管平台提供：

- **📈 执行仪表板**
- **🧠 自定义微调模型**
- **⚙️ CI/CD 集成**
- **🔍 大规模扫描**
- **🔌 第三方集成**
- **🎯 企业支持**

[**获取企业演示 →**](https://usestrix.com)

---

## ✨ Features

### 🛠️ Agentic Security Tools

Strix agents come equipped with a comprehensive security testing toolkit:

- **Full HTTP Proxy** - Full request/response manipulation and analysis
- **Browser Automation** - Multi-tab browser for testing of XSS, CSRF, auth flows
- **Terminal Environments** - Interactive shells for command execution and testing
- **Python Runtime** - Custom exploit development and validation
- **Reconnaissance** - Automated OSINT and attack surface mapping
- **Code Analysis** - Static and dynamic analysis capabilities
- **Knowledge Management** - Structured findings and attack documentation

### 🎯 Comprehensive Vulnerability Detection

Strix can identify and validate a wide range of security vulnerabilities:

- **Access Control** - IDOR, privilege escalation, auth bypass
- **Injection Attacks** - SQL, NoSQL, command injection
- **Server-Side** - SSRF, XXE, deserialization flaws
- **Client-Side** - XSS, prototype pollution, DOM vulnerabilities
- **Business Logic** - Race conditions, workflow manipulation
- **Authentication** - JWT vulnerabilities, session management
- **Infrastructure** - Misconfigurations, exposed services

### 🕸️ Graph of Agents

Advanced multi-agent orchestration for comprehensive security testing:

- **Distributed Workflows** - Specialized agents for different attacks and assets
- **Scalable Testing** - Parallel execution for fast comprehensive coverage
- **Dynamic Coordination** - Agents collaborate and share discoveries

---

## 💻 Usage Examples

### Basic Usage

```bash
# Scan a local codebase
strix --target ./app-directory

# Security review of a GitHub repository
strix --target https://github.com/org/repo

# Black-box web application assessment
strix --target https://your-app.com
```

### Advanced Testing Scenarios

```bash
# Grey-box authenticated testing
strix --target https://your-app.com --instruction "Perform authenticated testing using credentials: user:pass"

# Multi-target testing (source code + deployed app)
strix -t https://github.com/org/app -t https://your-app.com

# Focused testing with custom instructions
strix --target api.your-app.com --instruction "Focus on business logic flaws and IDOR vulnerabilities"
```

### 🤖 Headless Mode

Run Strix programmatically without interactive UI using the `-n/--non-interactive` flag—perfect for servers and automated jobs. The CLI prints real-time vulnerability findings, and the final report before exiting. Exits with non-zero code when vulnerabilities are found.

```bash
strix -n --target https://your-app.com
```

### 🔄 CI/CD (GitHub Actions)

Strix can be added to your pipeline to run a security test on pull requests with a lightweight GitHub Actions workflow:

```yaml
name: strix-penetration-test

on:
  pull_request:

jobs:
  security-scan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install Strix
        run: pipx install strix-agent

      - name: Run Strix
        env:
          STRIX_LLM: ${{ secrets.STRIX_LLM }}
          LLM_API_KEY: ${{ secrets.LLM_API_KEY }}

        run: strix -n -t ./
```

### ⚙️ Configuration

```bash
export STRIX_LLM="openai/gpt-5"
export LLM_API_KEY="your-api-key"

# Optional
export LLM_API_BASE="your-api-base-url"  # if using a local model, e.g. Ollama, LMStudio
export PERPLEXITY_API_KEY="your-api-key"  # for search capabilities
```

[OpenAI's GPT-5](https://openai.com/api/) (`openai/gpt-5`) and [Anthropic's Claude Sonnet 4.5](https://claude.com/platform/api) (`anthropic/claude-sonnet-4-5`) work best with Strix, but we support many [other options](https://docs.litellm.ai/docs/providers).

## 🤝 Contributing

We welcome contributions from the community! There are several ways to contribute:

### Code Contributions
See our [Contributing Guide](CONTRIBUTING.md) for details on:
- Setting up your development environment
- Running tests and quality checks
- Submitting pull requests
- Code style guidelines

### Prompt Modules Collection
Help expand our collection of specialized prompt modules for AI agents:
- Advanced testing techniques for vulnerabilities, frameworks, and technologies
- See [Prompt Modules Documentation](strix/prompts/README.md) for guidelines
- Submit via [pull requests](https://github.com/usestrix/strix/pulls) or [issues](https://github.com/usestrix/strix/issues)

## 📦 统一部署

Strix 与 Monitor 系统集成到一个项目中，支持多种部署方式：

### 快速部署命令

```bash
# 开发环境
python run.py start
# 或
./start.sh start           # Linux/macOS
start.bat start            # Windows

# 生产环境 (包含 Nginx)
python run.py production

# 完整系统 (包含 Strix 主程序)
python run.py full

# 查看帮助
python run.py --help
```

### 部署选项

| 命令 | 说明 | 适用场景 |
|------|------|--------|
| `start` | Monitor 开发模式 | 本地开发、调试 |
| `production` | 包含 Nginx 的生产部署 | 生产环境、云部署 |
| `full` | 完整系统 (Strix + Monitor) | 完整的端到端测试 |
| `stop` | 停止所有服务 | 清理环境 |
| `logs` | 查看实时日志 | 故障排查 |
| `status` | 服务状态 | 监控状态 |
| `build` | 构建 Docker 镜像 | 更新镜像 |
| `clean` | 清理所有数据 | 重置系统 |
| `install` | 安装依赖 | 初始化环境 |

### 详细配置

详见:
- [集成指南](INTEGRATION.md) - 完整的集成和部署指南
- [Monitor 文档](strix-monitor/README.md) - Monitor 系统详细说明
- [Monitor 使用指南](strix-monitor/USAGE.md) - API 和 WebSocket 文档

### 环境变量

复制 `.env.example` 并根据需要修改：

```bash
cp .env.example .env
# 编辑 .env，设置:
# - STRIX_LLM_API_KEY: 你的 LLM API 密钥
# - MONITOR_PORT: Monitor 后端端口 (默认 8000)
# - NGINX_PORT: Nginx 端口 (默认 80)
```

详见 [.env.example](.env.example) 中的所有配置选项。

## 👥 Join Our Community

Have questions? Found a bug? Want to contribute? **[Join our Discord!](https://discord.gg/YjKFvEZSdZ)**

## 📚 完整文档和资源

### 快速开始
- **[快速参考卡片](QUICKREF.md)** - 常用命令、API 端点、环境变量速查
- **[最终交付说明](FINAL_DELIVERY.md)** - 项目完成总结和快速启动指南

### 部署和集成
- **[完整集成指南](INTEGRATION.md)** - 详细的架构说明、API 文档、部署指南
- **[部署检查清单](DEPLOYMENT_CHECKLIST.md)** - 系统要求、初始化步骤、验收标准
- **[文件清单](FILES_MANIFEST.md)** - 所有交付文件的完整列表

### 项目信息
- **[项目总结](PROJECT_SUMMARY.md)** - 项目概述、技术栈、统计数据
- **[Monitor 系统文档](strix-monitor/README.md)** - Monitor 实时监控系统详细说明

### 环境和配置
- **[.env.example](.env.example)** - 所有环境变量的详细说明

## 🌟 Support the Project

**Love Strix?** Give us a ⭐ on GitHub!

> [!WARNING]
> Only test apps you own or have permission to test. You are responsible for using Strix ethically and legally.

</div>
