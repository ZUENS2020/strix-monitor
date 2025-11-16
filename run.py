#!/usr/bin/env python3
"""
Strix + Monitor 统一启动脚本 (跨平台)

用法:
    python run.py start          - 启动 Monitor (开发模式)
    python run.py production     - 启动完整系统 (生产模式)
    python run.py full           - 启动所有服务 (包含主程序)
    python run.py stop           - 停止所有服务
    python run.py logs [service] - 查看日志
    python run.py status         - 服务状态
    python run.py build [service]- 构建镜像
    python run.py clean          - 清理所有数据
    python run.py install        - 安装依赖
    python run.py dev            - 启动开发环境
"""

import sys
import subprocess
import platform
import shutil
from pathlib import Path
from typing import List, Optional

class StrixMonitor:
    def __init__(self):
        self.script_dir = Path(__file__).parent
        self.monitor_dir = self.script_dir / "strix-monitor"
        self.is_windows = platform.system() == "Windows"
        
    def run_command(self, cmd: List[str], cwd: Optional[Path] = None) -> int:
        """运行命令"""
        try:
            result = subprocess.run(cmd, cwd=cwd)
            return result.returncode
        except Exception as e:
            print(f"❌ 命令执行失败: {e}")
            return 1
    
    def check_docker(self) -> bool:
        """检查Docker是否安装"""
        if shutil.which("docker") is None:
            print("❌ Docker 未安装")
            return False
        return True
    
    def print_header(self):
        """打印头部"""
        print("\n")
        print("🦉 Strix + Monitor 启动脚本")
        print()
    
    def cmd_start(self):
        """启动 Monitor (开发模式)"""
        if not self.check_docker():
            return 1
        
        print("🚀 启动 Strix Monitor (开发模式)")
        cmd = ["docker-compose", "up", "-d", "strix-monitor-backend", "strix-monitor-frontend"]
        ret = self.run_command(cmd, self.script_dir)
        
        if ret == 0:
            print("✅ 启动完成")
            print()
            print("📍 访问地址:")
            print("  前端: http://localhost:5173")
            print("  API: http://localhost:8000")
        
        return ret
    
    def cmd_production(self):
        """启动完整系统 (生产模式)"""
        if not self.check_docker():
            return 1
        
        print("🚀 启动完整系统 (生产模式)")
        cmd = ["docker-compose", "--profile", "production", "up", "-d"]
        ret = self.run_command(cmd, self.script_dir)
        
        if ret == 0:
            print("✅ 启动完成")
            print()
            print("📍 访问地址:")
            print("  主页: http://localhost")
        
        return ret
    
    def cmd_full(self):
        """启动完整系统 (包含Strix主程序)"""
        if not self.check_docker():
            return 1
        
        print("🚀 启动完整系统 (包含Strix主程序)")
        cmd = ["docker-compose", "--profile", "strix-main", "up", "-d"]
        return self.run_command(cmd, self.script_dir)
    
    def cmd_stop(self):
        """停止所有服务"""
        print("🛑 停止所有服务")
        ret = self.run_command(["docker-compose", "down"], self.script_dir)
        if ret == 0:
            print("✅ 已停止")
        return ret
    
    def cmd_logs(self, service: Optional[str] = None):
        """查看日志"""
        print("📝 查看实时日志")
        cmd = ["docker-compose", "logs", "-f"]
        if service:
            cmd.append(service)
        return self.run_command(cmd, self.script_dir)
    
    def cmd_status(self):
        """服务状态"""
        print("📊 服务状态")
        return self.run_command(["docker-compose", "ps"], self.script_dir)
    
    def cmd_build(self, service: Optional[str] = None):
        """构建镜像"""
        print("🔨 构建镜像")
        cmd = ["docker-compose", "build"]
        if service:
            cmd.append(service)
        ret = self.run_command(cmd, self.script_dir)
        if ret == 0:
            print("✅ 构建完成")
        return ret
    
    def cmd_clean(self):
        """清理所有容器、镜像和数据"""
        confirm = input("🧹 确认清理所有容器、镜像和数据？(y/N): ")
        if confirm.lower() != "y":
            print("已取消")
            return 0
        
        print("清理中...")
        ret = self.run_command(["docker-compose", "down", "-v"], self.script_dir)
        
        # 删除数据库文件
        db_file = self.monitor_dir / "strix_monitor.db"
        if db_file.exists():
            db_file.unlink()
            print(f"已删除: {db_file}")
        
        # 删除日志目录
        logs_dir = self.monitor_dir / "logs"
        if logs_dir.exists():
            shutil.rmtree(logs_dir)
            print(f"已删除: {logs_dir}")
        
        print("✅ 清理完成")
        return ret
    
    def cmd_install(self):
        """安装依赖"""
        print("📦 安装依赖")
        
        # 前端依赖
        print("  前端依赖...")
        ret = self.run_command(["npm", "install"], self.monitor_dir)
        if ret != 0:
            return ret
        
        # 后端依赖
        print("  后端依赖...")
        requirements_file = self.monitor_dir / "backend" / "requirements.txt"
        ret = self.run_command([sys.executable, "-m", "pip", "install", "-r", str(requirements_file)])
        
        if ret == 0:
            print("✅ 安装完成")
        
        return ret
    
    def cmd_dev(self):
        """启动开发环境"""
        print("🚀 启动开发环境")
        print()
        print("⚠️  需要在两个终端中分别运行:")
        print()
        print("终端1 - 后端:")
        backend_path = self.monitor_dir / "backend"
        print(f"  cd {backend_path}")
        print(f"  python main.py")
        print()
        print("终端2 - 前端:")
        print(f"  cd {self.monitor_dir}")
        print(f"  npm run dev")
        return 0
    
    def print_usage(self):
        """打印使用说明"""
        print("用法:")
        print(f"  {Path(__file__).name} start          - 启动 Monitor (开发模式)")
        print(f"  {Path(__file__).name} production     - 启动完整系统 (生产模式)")
        print(f"  {Path(__file__).name} full           - 启动所有服务 (包含主程序)")
        print(f"  {Path(__file__).name} stop           - 停止所有服务")
        print(f"  {Path(__file__).name} logs [service] - 查看日志")
        print(f"  {Path(__file__).name} status         - 服务状态")
        print(f"  {Path(__file__).name} build [service]- 构建镜像")
        print(f"  {Path(__file__).name} clean          - 清理所有数据")
        print(f"  {Path(__file__).name} install        - 安装依赖")
        print(f"  {Path(__file__).name} dev            - 启动开发环境")
    
    def main(self, args: List[str]) -> int:
        """主函数"""
        self.print_header()
        
        if not args:
            cmd = "start"
        else:
            cmd = args[0]
        
        service = args[1] if len(args) > 1 else None
        
        if cmd == "start":
            return self.cmd_start()
        elif cmd == "production":
            return self.cmd_production()
        elif cmd == "full":
            return self.cmd_full()
        elif cmd == "stop":
            return self.cmd_stop()
        elif cmd == "logs":
            return self.cmd_logs(service)
        elif cmd == "status":
            return self.cmd_status()
        elif cmd == "build":
            return self.cmd_build(service)
        elif cmd == "clean":
            return self.cmd_clean()
        elif cmd == "install":
            return self.cmd_install()
        elif cmd == "dev":
            return self.cmd_dev()
        else:
            self.print_usage()
            return 1

if __name__ == "__main__":
    monitor = StrixMonitor()
    sys.exit(monitor.main(sys.argv[1:]))
