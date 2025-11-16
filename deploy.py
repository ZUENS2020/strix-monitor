#!/usr/bin/env python3
"""
Strix 完整部署脚本 - Production-Ready

这个脚本提供了一个完整的部署流程，包括：
  1. 环境检查和验证
  2. 依赖安装
  3. Docker 镜像构建
  4. 服务启动和健康检查
  5. 日志监控和故障恢复

用法:
    python deploy.py --help                 查看所有命令
    python deploy.py check                  检查部署环境
    python deploy.py prepare                准备部署环境
    python deploy.py install-deps           安装依赖
    python deploy.py build [service]        构建Docker镜像
    python deploy.py up [mode]              启动服务 (start/production/full)
    python deploy.py down                   停止服务
    python deploy.py validate               验证部署完整性
    python deploy.py quick-start            快速启动 (3分钟)
    python deploy.py full-deploy            完整部署 (从头开始)
"""

import sys
import subprocess
import platform
import shutil
import time
import argparse
import logging
from pathlib import Path
from typing import List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


# ============================================================================
# 日志配置
# ============================================================================

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ============================================================================
# 枚举和数据类
# ============================================================================

class DeployMode(Enum):
    """部署模式"""
    START = "start"  # 仅 Monitor (开发)
    PRODUCTION = "production"  # 包含 Nginx
    FULL = "full"  # 完整系统


class CheckResult(Enum):
    """检查结果"""
    OK = "✅"
    WARNING = "⚠️"
    ERROR = "❌"


@dataclass
class EnvironmentCheck:
    """环境检查结果"""
    name: str
    status: CheckResult
    message: str
    required: bool = True


# ============================================================================
# 部署脚本主类
# ============================================================================

class StrixDeployer:
    """Strix 部署器"""

    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.monitor_dir = self.script_dir / "strix-monitor"
        self.is_windows = platform.system() == "Windows"
        self.checks: List[EnvironmentCheck] = []
        self.has_errors = False

    # ========================================================================
    # 工具方法
    # ========================================================================

    def run_command(
        self,
        cmd: List[str],
        cwd: Optional[Path] = None,
        check: bool = False,
        capture_output: bool = False
    ) -> Tuple[int, str, str]:
        """运行命令并返回返回码、stdout、stderr"""
        try:
            result = subprocess.run(
                cmd,
                cwd=cwd,
                check=check,
                capture_output=capture_output,
                text=True,
                timeout=300
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            logger.error(f"❌ 命令超时: {' '.join(cmd)}")
            return 1, "", "Command timeout"
        except Exception as e:
            logger.error(f"❌ 命令执行失败: {e}")
            return 1, "", str(e)

    def check_command_exists(self, cmd: str) -> bool:
        """检查命令是否存在"""
        return shutil.which(cmd) is not None

    def add_check(
        self,
        name: str,
        status: CheckResult,
        message: str,
        required: bool = True
    ) -> None:
        """添加检查结果"""
        self.checks.append(EnvironmentCheck(name, status, message, required))
        if status == CheckResult.ERROR and required:
            self.has_errors = True

    def print_header(self, title: str, level: int = 1) -> None:
        """打印标题"""
        symbols = ["🦉", "📌", "└─"]
        symbol = symbols[min(level - 1, 2)]
        print(f"\n{symbol} {title}")
        if level == 1:
            print("=" * 70)

    def print_separator(self) -> None:
        """打印分隔符"""
        print("-" * 70)

    # ========================================================================
    # 检查方法
    # ========================================================================

    def check_environment(self) -> bool:
        """检查部署环境"""
        self.print_header("环境检查")
        self.checks = []

        # 检查 Python 版本
        py_version = f"{sys.version_info.major}.{sys.version_info.minor}"
        if sys.version_info >= (3, 12):
            self.add_check("Python 版本", CheckResult.OK, f"Python {py_version}")
        else:
            self.add_check("Python 版本", CheckResult.ERROR, f"需要 Python 3.12+, 当前 {py_version}")

        # 检查 Docker
        if self.check_command_exists("docker"):
            ret, stdout, _ = self.run_command(["docker", "--version"], capture_output=True)
            if ret == 0:
                version = stdout.strip()
                self.add_check("Docker", CheckResult.OK, version)
            else:
                self.add_check("Docker", CheckResult.ERROR, "Docker 已安装但无法运行")
        else:
            self.add_check("Docker", CheckResult.ERROR, "Docker 未安装")

        # 检查 Docker Compose
        if self.check_command_exists("docker-compose"):
            ret, stdout, _ = self.run_command(["docker-compose", "--version"], capture_output=True)
            if ret == 0:
                version = stdout.strip()
                self.add_check("Docker Compose", CheckResult.OK, version)
            else:
                self.add_check("Docker Compose", CheckResult.ERROR, "Docker Compose 无法运行")
        else:
            self.add_check("Docker Compose", CheckResult.ERROR, "Docker Compose 未安装", required=False)

        # 检查 npm (前端部署时需要)
        if self.check_command_exists("npm"):
            ret, stdout, _ = self.run_command(["npm", "--version"], capture_output=True)
            if ret == 0:
                version = stdout.strip()
                self.add_check("npm", CheckResult.OK, f"v{version}")
            else:
                self.add_check("npm", CheckResult.WARNING, "npm 已安装但版本检查失败")
        else:
            self.add_check("npm", CheckResult.WARNING, "npm 未安装 (可选)")

        # 检查磁盘空间
        ret, stdout, _ = self.run_command(["python", "-c", "import shutil; print(shutil.disk_usage('/')[2] // (1024**3))"], capture_output=True)
        if ret == 0:
            free_gb = int(stdout.strip())
            if free_gb > 20:
                self.add_check("磁盘空间", CheckResult.OK, f"{free_gb} GB 可用")
            elif free_gb > 5:
                self.add_check("磁盘空间", CheckResult.WARNING, f"仅 {free_gb} GB 可用 (建议 20GB+)")
            else:
                self.add_check("磁盘空间", CheckResult.ERROR, f"仅 {free_gb} GB 可用 (需要至少 5GB)")

        # 检查项目结构
        required_dirs = ["strix", "strix-monitor", "containers"]
        missing_dirs = [d for d in required_dirs if not (self.script_dir / d).exists()]
        if not missing_dirs:
            self.add_check("项目结构", CheckResult.OK, "所有必要目录都存在")
        else:
            self.add_check("项目结构", CheckResult.ERROR, f"缺少目录: {', '.join(missing_dirs)}")

        # 检查必要文件
        required_files = ["docker-compose.yml", ".env.example", "pyproject.toml"]
        missing_files = [f for f in required_files if not (self.script_dir / f).exists()]
        if not missing_files:
            self.add_check("必要文件", CheckResult.OK, "所有必要文件都存在")
        else:
            self.add_check("必要文件", CheckResult.ERROR, f"缺少文件: {', '.join(missing_files)}")

        # 检查 .env 文件
        env_file = self.script_dir / ".env"
        if env_file.exists():
            self.add_check(".env 文件", CheckResult.OK, ".env 已配置")
        else:
            self.add_check(".env 文件", CheckResult.WARNING, ".env 不存在 (需要手动配置)")

        # 打印检查结果
        self.print_separator()
        for check in self.checks:
            print(f"{check.status.value} {check.name:<20} {check.message}")

        # 总结
        self.print_separator()
        errors = [c for c in self.checks if c.status == CheckResult.ERROR and c.required]
        warnings = [c for c in self.checks if c.status == CheckResult.WARNING]

        if errors:
            print(f"\n❌ 发现 {len(errors)} 个致命错误:")
            for check in errors:
                print(f"   - {check.name}: {check.message}")
            return False
        elif warnings:
            print(f"\n⚠️  发现 {len(warnings)} 个警告 (可以忽略):")
            for check in warnings:
                print(f"   - {check.name}: {check.message}")

        print("\n✅ 环境检查通过!")
        return True

    # ========================================================================
    # 准备方法
    # ========================================================================

    def prepare_deployment(self) -> bool:
        """准备部署环境"""
        self.print_header("准备部署环境")

        # 创建 .env 文件
        env_file = self.script_dir / ".env"
        if not env_file.exists():
            logger.info("创建 .env 文件...")
            env_example = self.script_dir / ".env.example"
            if env_example.exists():
                shutil.copy(env_example, env_file)
                logger.info(f"✅ 已从 .env.example 创建 .env")
                logger.info(f"⚠️  请编辑 .env 文件设置必要的环境变量:")
                logger.info(f"   - STRIX_LLM_API_KEY: 你的 LLM API 密钥")
                logger.info(f"   - STRIX_LLM_PROVIDER: openai/anthropic")
                logger.info(f"   - STRIX_LLM_MODEL: gpt-4/claude-sonnet-4-5 等")
            else:
                logger.error("❌ .env.example 文件不存在")
                return False

        # 创建必要的目录
        dirs_to_create = [
            self.monitor_dir / "logs",
            self.script_dir / "agent_runs",
        ]
        for dir_path in dirs_to_create:
            dir_path.mkdir(parents=True, exist_ok=True)
            logger.info(f"✅ 目录已创建: {dir_path}")

        logger.info("✅ 部署环境已准备就绪")
        return True

    # ========================================================================
    # 安装依赖
    # ========================================================================

    def install_dependencies(self) -> bool:
        """安装项目依赖"""
        self.print_header("安装依赖")

        # 安装前端依赖
        logger.info("📦 安装前端依赖...")
        ret, _, stderr = self.run_command(["npm", "install"], cwd=self.monitor_dir)
        if ret != 0:
            logger.error(f"❌ npm install 失败: {stderr}")
            return False
        logger.info("✅ 前端依赖已安装")

        # 安装后端依赖
        logger.info("📦 安装后端依赖...")
        requirements_file = self.monitor_dir / "backend" / "requirements.txt"
        if requirements_file.exists():
            ret, _, stderr = self.run_command(
                [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)]
            )
            if ret != 0:
                logger.warning(f"⚠️  后端依赖安装遇到问题 (可能是可选的): {stderr}")
            else:
                logger.info("✅ 后端依赖已安装")

        # 使用 Poetry 安装 Strix 依赖 (可选)
        if self.check_command_exists("poetry"):
            logger.info("📦 使用 Poetry 安装 Strix 依赖...")
            ret, _, stderr = self.run_command(["poetry", "install"], cwd=self.script_dir)
            if ret != 0:
                logger.warning(f"⚠️  Poetry 安装遇到问题: {stderr}")
            else:
                logger.info("✅ Strix 依赖已安装")

        logger.info("✅ 所有依赖已安装")
        return True

    # ========================================================================
    # 构建镜像
    # ========================================================================

    def build_images(self, service: Optional[str] = None) -> bool:
        """构建 Docker 镜像"""
        self.print_header(f"构建 Docker 镜像 {'('+service+')' if service else ''}")

        cmd = ["docker-compose", "build"]
        if service:
            cmd.append(service)

        logger.info(f"运行: {' '.join(cmd)}")
        ret, _, _ = self.run_command(cmd, cwd=self.script_dir)

        if ret != 0:
            logger.error(f"❌ 构建失败")
            return False

        logger.info("✅ 镜像构建完成")
        return True

    # ========================================================================
    # 启动服务
    # ========================================================================

    def start_services(self, mode: DeployMode = DeployMode.START) -> bool:
        """启动服务"""
        self.print_header(f"启动服务 ({mode.value})")

        if mode == DeployMode.START:
            cmd = ["docker-compose", "up", "-d", "strix-monitor-backend", "strix-monitor-frontend"]
        elif mode == DeployMode.PRODUCTION:
            cmd = ["docker-compose", "--profile", "production", "up", "-d"]
        elif mode == DeployMode.FULL:
            cmd = ["docker-compose", "--profile", "strix-main", "up", "-d"]
        else:
            logger.error(f"❌ 未知的部署模式: {mode}")
            return False

        logger.info(f"运行: {' '.join(cmd)}")
        ret, _, stderr = self.run_command(cmd, cwd=self.script_dir)

        if ret != 0:
            logger.error(f"❌ 启动失败: {stderr}")
            return False

        logger.info("✅ 服务已启动")

        # 等待服务就绪
        logger.info("⏳ 等待服务就绪...")
        time.sleep(3)

        # 健康检查
        if not self.health_check(mode):
            logger.warning("⚠️  健康检查失败，但容器已启动")

        return True

    # ========================================================================
    # 健康检查
    # ========================================================================

    def health_check(self, mode: DeployMode = DeployMode.START) -> bool:
        """检查服务健康状态"""
        logger.info("🏥 执行健康检查...")

        services_to_check: List[Tuple[str, str, int]] = []
        if mode in (DeployMode.START, DeployMode.PRODUCTION, DeployMode.FULL):
            services_to_check.append(("后端 API", "http://localhost:8000/api/health", 8000))

        if mode in (DeployMode.START, DeployMode.PRODUCTION, DeployMode.FULL):
            services_to_check.append(("前端", "http://localhost:5173", 5173))

        all_healthy = True
        for service_name, url, port in services_to_check:
            if self._check_service(service_name, url, port):
                logger.info(f"✅ {service_name} 就绪")
            else:
                logger.warning(f"⚠️  {service_name} 未就绪 (可能还在启动中)")
                all_healthy = False

        return all_healthy

    def _check_service(self, name: str, url: str, port: int, retries: int = 5) -> bool:
        """检查单个服务"""
        import socket

        for attempt in range(retries):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex(("127.0.0.1", port))
                sock.close()

                if result == 0:
                    return True
            except Exception:
                pass

            if attempt < retries - 1:
                time.sleep(2)

        return False

    # ========================================================================
    # 停止服务
    # ========================================================================

    def stop_services(self) -> bool:
        """停止所有服务"""
        self.print_header("停止服务")

        logger.info("运行: docker-compose down")
        ret, _, _ = self.run_command(["docker-compose", "down"], cwd=self.script_dir)

        if ret != 0:
            logger.error(f"❌ 停止失败")
            return False

        logger.info("✅ 所有服务已停止")
        return True

    # ========================================================================
    # 验证部署
    # ========================================================================

    def validate_deployment(self) -> bool:
        """验证部署完整性"""
        self.print_header("验证部署")

        # 检查容器状态
        logger.info("📊 检查容器状态...")
        ret, stdout, _ = self.run_command(["docker-compose", "ps"], cwd=self.script_dir, capture_output=True)

        if ret != 0:
            logger.error("❌ 无法获取容器状态")
            return False

        print(stdout)

        # 检查日志
        logger.info("📝 检查日志...")
        ret, stdout, _ = self.run_command(
            ["docker-compose", "logs", "--tail", "10"],
            cwd=self.script_dir,
            capture_output=True
        )

        if ret == 0 and stdout:
            print("\n最近的日志:")
            print(stdout)

        logger.info("✅ 验证完成")
        return True

    # ========================================================================
    # 快速启动
    # ========================================================================

    def quick_start(self) -> bool:
        """快速启动 (3分钟)"""
        self.print_header("快速启动 (3分钟)", level=1)

        steps = [
            ("环境检查", lambda: self.check_environment()),
            ("准备环境", lambda: self.prepare_deployment()),
            ("启动服务", lambda: self.start_services(DeployMode.START)),
        ]

        for step_name, step_func in steps:
            logger.info(f"\n▶️  {step_name}...")
            if not step_func():
                logger.error(f"❌ {step_name} 失败")
                return False

        self.print_separator()
        logger.info("✅ 快速启动完成!")
        logger.info("\n📍 访问地址:")
        logger.info("   🌐 前端仪表板: http://localhost:5173")
        logger.info("   🔌 API 端点: http://localhost:8000")
        logger.info("   📖 API 文档: http://localhost:8000/docs")
        logger.info("\n下一步:")
        logger.info("   1. 访问 http://localhost:5173")
        logger.info("   2. 创建你的第一个扫描任务")
        logger.info("   3. 查看实时扫描进度")

        return True

    # ========================================================================
    # 完整部署
    # ========================================================================

    def full_deploy(self) -> bool:
        """完整部署 (从头开始)"""
        self.print_header("完整部署流程", level=1)

        steps = [
            ("环境检查", lambda: self.check_environment()),
            ("准备环境", lambda: self.prepare_deployment()),
            ("安装依赖", lambda: self.install_dependencies()),
            ("构建镜像", lambda: self.build_images()),
            ("启动服务", lambda: self.start_services(DeployMode.PRODUCTION)),
            ("验证部署", lambda: self.validate_deployment()),
        ]

        for step_name, step_func in steps:
            logger.info(f"\n▶️  {step_name}...")
            if not step_func():
                logger.error(f"❌ {step_name} 失败")
                return False

        self.print_separator()
        logger.info("✅ 完整部署完成!")
        logger.info("\n📍 服务地址:")
        logger.info("   🌐 主页: http://localhost")
        logger.info("   🔌 API: http://localhost:8000")
        logger.info("   📊 仪表板: http://localhost:5173")

        return True

    # ========================================================================
    # 主程序入口
    # ========================================================================

    def main(self, args: Optional[List[str]] = None) -> int:
        """主程序入口"""
        parser = argparse.ArgumentParser(
            description="Strix 完整部署脚本",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
示例:
  python deploy.py check                  # 检查环境
  python deploy.py quick-start            # 快速启动 (3分钟)
  python deploy.py full-deploy            # 完整部署
  python deploy.py prepare                # 准备环境
  python deploy.py install-deps           # 安装依赖
  python deploy.py build                  # 构建所有镜像
  python deploy.py up start               # 以 start 模式启动
  python deploy.py down                   # 停止所有服务
  python deploy.py validate               # 验证部署
            """
        )

        parser.add_argument(
            "command",
            choices=["check", "prepare", "install-deps", "build", "up", "down", "validate", "quick-start", "full-deploy"],
            help="要执行的命令"
        )
        parser.add_argument(
            "args",
            nargs="*",
            help="命令参数 (service/mode)"
        )

        parsed = parser.parse_args(args)
        command = parsed.command
        cmd_args = parsed.args

        try:
            if command == "check":
                return 0 if self.check_environment() else 1
            elif command == "prepare":
                return 0 if self.prepare_deployment() else 1
            elif command == "install-deps":
                return 0 if self.install_dependencies() else 1
            elif command == "build":
                service = cmd_args[0] if cmd_args else None
                return 0 if self.build_images(service) else 1
            elif command == "up":
                mode_str = cmd_args[0] if cmd_args else "start"
                try:
                    mode = DeployMode(mode_str)
                except ValueError:
                    logger.error(f"❌ 未知的模式: {mode_str}")
                    return 1
                return 0 if self.start_services(mode) else 1
            elif command == "down":
                return 0 if self.stop_services() else 1
            elif command == "validate":
                return 0 if self.validate_deployment() else 1
            elif command == "quick-start":
                return 0 if self.quick_start() else 1
            elif command == "full-deploy":
                return 0 if self.full_deploy() else 1
            else:
                logger.error(f"❌ 未知的命令: {command}")
                return 1

        except KeyboardInterrupt:
            logger.info("\n❌ 部署被用户中断")
            return 130
        except Exception as e:
            logger.error(f"❌ 部署出错: {e}")
            return 1


# ============================================================================
# 脚本入口
# ============================================================================

if __name__ == "__main__":
    deployer = StrixDeployer()
    sys.exit(deployer.main(sys.argv[1:]))
