"""
Strix Monitor - 扫描监控接口
"""

import os
import sys
import subprocess
import signal
from pathlib import Path
import asyncio
import logging

logger = logging.getLogger(__name__)


class MonitorManager:
    """监控服务管理器"""

    def __init__(self, monitor_dir: str | None = None):
        if monitor_dir is None:
            # 默认使用strix-monitor目录
            strix_root = Path(__file__).parent.parent.parent
            monitor_dir = str(strix_root / "strix-monitor")
        self.monitor_dir = Path(monitor_dir)
        self.backend_dir = self.monitor_dir / "backend"
        self.process: subprocess.Popen | None = None

    def start(self, host: str = "0.0.0.0", port: int = 8000) -> None:
        """启动监控服务"""
        if not self.backend_dir.exists():
            raise RuntimeError(f"Monitor directory not found: {self.backend_dir}")

        # 检查依赖
        self._check_dependencies()

        print(f"🦉 Starting Strix Monitor on {host}:{port}...")

        env = os.environ.copy()
        env["PYTHONUNBUFFERED"] = "1"

        cmd = [
            sys.executable,
            str(self.backend_dir / "main.py"),
        ]

        try:
            self.process = subprocess.Popen(
                cmd,
                cwd=str(self.backend_dir),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )

            print(f"✅ Monitor started! Access it at http://{host}:{port}")
            print("Press Ctrl+C to stop the server")

            # 读取输出
            if self.process.stdout:
                for line in self.process.stdout:
                    print(line.rstrip())

        except KeyboardInterrupt:
            self.stop()
        except Exception as e:
            print(f"❌ Failed to start monitor: {e}", file=sys.stderr)
            sys.exit(1)

    def stop(self) -> None:
        """停止监控服务"""
        if self.process and self.process.poll() is None:
            print("\n🛑 Stopping Strix Monitor...")
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()
            print("✅ Monitor stopped")

    def status(self) -> None:
        """检查监控服务状态"""
        import requests

        try:
            response = requests.get("http://localhost:8000/api/health", timeout=2)
            if response.status_code == 200:
                data = response.json()
                print("✅ Monitor is running")
                print(f"   Workers: {data.get('workers', 'N/A')}")
                print(f"   Connections: {data.get('connections', 'N/A')}")
                print(f"   Queued tasks: {data.get('queued_tasks', 'N/A')}")
            else:
                print("❌ Monitor is not responding correctly")
        except Exception as e:
            print(f"❌ Monitor is not running: {e}")

    def _check_dependencies(self) -> None:
        """检查Python依赖"""
        requirements_file = self.backend_dir / "requirements.txt"
        if not requirements_file.exists():
            raise RuntimeError(f"Requirements file not found: {requirements_file}")

        try:
            import fastapi  # noqa: F401
            import uvicorn  # noqa: F401
        except ImportError:
            print("📦 Installing Python dependencies...")
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)]
            )


def run_monitor_command(args) -> None:
    """执行monitor命令"""
    manager = MonitorManager()

    if args.subcommand == "start":
        manager.start(
            host=getattr(args, "host", "0.0.0.0"),
            port=getattr(args, "port", 8000),
        )
    elif args.subcommand == "stop":
        manager.stop()
    elif args.subcommand == "status":
        manager.status()
    else:
        print("Unknown monitor subcommand")
