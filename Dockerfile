# Strix 主程序 Dockerfile
FROM python:3.12-slim

WORKDIR /app

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    curl \
    git \
    docker.io \
    && rm -rf /var/lib/apt/lists/*

# 安装Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -

ENV PATH="/root/.local/bin:$PATH"

# 复制项目文件
COPY pyproject.toml poetry.lock* ./

# 安装Python依赖
RUN poetry config virtualenvs.create false && \
    poetry install --no-interaction --no-ansi

# 复制源代码
COPY strix/ ./strix/
COPY containers/ ./containers/
COPY README.md LICENSE ./

# 创建运行目录
RUN mkdir -p /app/agent_runs /app/logs

# 暴露端口（如需CLI交互）
EXPOSE 8080

# 默认命令
CMD ["strix", "--help"]
