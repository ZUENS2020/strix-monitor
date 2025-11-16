#!/usr/bin/env python3
"""
Strix Monitor 启动脚本
支持跨平台运行（Windows, Linux, macOS）
"""

import os
import sys
import subprocess
import platform
import argparse
import signal
import time
from pathlib import Path
from typing import Optional

# 颜色输出
class Colors:
    GREEN = '\033[92m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def print_success(msg: str) -> None:
    """打印成功信息"""
    print(f"{Colors.GREEN}✅ {msg}{Colors.RESET}")


def print_info(msg: str) -> None:
    """打印信息"""
    print(f"{Colors.BLUE}ℹ️  {msg}{Colors.RESET}")


def print_warning(msg: str) -> None:
    """打印警告"""
    print(f"{Colors.YELLOW}⚠️  {msg}{Colors.RESET}")


def print_error(msg: str) -> None:
    """打印错误"""
    print(f"{Colors.RED}❌ {msg}{Colors.RESET}")


def check_command(cmd: str) -> bool:
    """检查命令是否存在"""
    result = subprocess.run(
        ['where' if platform.system() == 'Windows' else 'which', cmd],
        capture_output=True,
        text=True
    )
    return result.returncode == 0


def check_dependencies() -> bool:
    """检查所有依赖"""
    print_info("检查依赖...")
    
    deps_ok = True
    
    # 检查Node.js
    if not check_command('node'):
        print_error("Node.js 未安装。请访问 https://nodejs.org/")
        deps_ok = False
    else:
        try:
            result = subprocess.run(['node', '--version'], capture_output=True, text=True)
            print_info(f"Node.js {result.stdout.strip()}")
        except:
            pass
    
    # 检查Python
    if not check_command('python') and not check_command('python3'):
        print_error("Python 未安装。请访问 https://www.python.org/")
        deps_ok = False
    else:
        try:
            result = subprocess.run(['python', '--version'], capture_output=True, text=True)
            print_info(f"Python {result.stdout.strip()}")
        except:
            result = subprocess.run(['python3', '--version'], capture_output=True, text=True)
            print_info(f"Python {result.stdout.strip()}")
    
    # 检查npm
    if not check_command('npm'):
        print_error("npm 未安装")
        deps_ok = False
    else:
        try:
            result = subprocess.run(['npm', '--version'], capture_output=True, text=True)
            print_info(f"npm {result.stdout.strip()}")
        except:
            pass
    
    if not deps_ok:
        print_error("缺少必要的依赖。请先安装上述工具。")
        sys.exit(1)
    
    print_success("所有依赖已检查")
    return True


def install_node_dependencies(monitor_dir: Path) -> None:
    """安装Node.js依赖"""
    if (monitor_dir / 'node_modules').exists():
        print_info("Node.js 依赖已安装")
        return
    
    print_info("安装 Node.js 依赖...")
    result = subprocess.run(
        ['npm', 'install'],
        cwd=str(monitor_dir),
        capture_output=False
    )
    
    if result.returncode != 0:
        print_error("npm install 失败")
        sys.exit(1)
    
    print_success("Node.js 依赖已安装")


def install_python_dependencies(backend_dir: Path) -> None:
    """安装Python依赖"""
    print_info("检查 Python 依赖...")
    
    # 检查FastAPI
    try:
        import fastapi  # noqa: F401
        import uvicorn  # noqa: F401
        print_info("Python 依赖已安装")
        return
    except ImportError:
        pass
    
    print_info("安装 Python 依赖...")
    requirements = backend_dir / 'requirements.txt'
    
    if not requirements.exists():
        print_error(f"找不到 {requirements}")
        sys.exit(1)
    
    python_cmd = 'python' if check_command('python') else 'python3'
    result = subprocess.run(
        [python_cmd, '-m', 'pip', 'install', '-r', str(requirements)],
        capture_output=False
    )
    
    if result.returncode != 0:
        print_error("pip install 失败")
        sys.exit(1)
    
    print_success("Python 依赖已安装")


def build_frontend(monitor_dir: Path) -> None:
    """构建前端"""
    print_info("构建前端...")
    
    result = subprocess.run(
        ['npm', 'run', 'build'],
        cwd=str(monitor_dir),
        capture_output=False
    )
    
    if result.returncode != 0:
        print_error("前端构建失败")
        sys.exit(1)
    
    print_success("前端已构建")


def start_backend(backend_dir: Path, port: int = 8000) -> subprocess.Popen:
    """启动后端服务"""
    print_info(f"启动后端服务 (0.0.0.0:{port})...")
    
    python_cmd = 'python' if check_command('python') else 'python3'
    
    env = os.environ.copy()
    env['PYTHONUNBUFFERED'] = '1'
    
    process = subprocess.Popen(
        [python_cmd, 'main.py'],
        cwd=str(backend_dir),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    print_success("后端服务已启动")
    return process


def start_frontend_dev(monitor_dir: Path) -> subprocess.Popen:
    """启动前端开发服务器"""
    print_info("启动前端开发服务器...")
    
    process = subprocess.Popen(
        ['npm', 'run', 'dev'],
        cwd=str(monitor_dir),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    print_success("前端开发服务器已启动")
    return process


def main() -> None:
    """主函数"""
    parser = argparse.ArgumentParser(
        description='Strix Monitor 启动脚本',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  %(prog)s start        # 启动完整服务（构建+后端+前端）
  %(prog)s backend      # 仅启动后端
  %(prog)s frontend     # 仅启动前端（需要后端运行）
  %(prog)s build        # 仅构建前端
  %(prog)s install      # 仅安装依赖
        '''
    )
    
    parser.add_argument(
        'command',
        nargs='?',
        default='start',
        choices=['start', 'backend', 'frontend', 'build', 'install'],
        help='要执行的命令'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=8000,
        help='后端端口（默认8000）'
    )
    
    parser.add_argument(
        '--host',
        default='0.0.0.0',
        help='后端主机（默认0.0.0.0）'
    )
    
    args = parser.parse_args()
    
    # 获取目录
    monitor_dir = Path(__file__).parent
    backend_dir = monitor_dir / 'backend'
    
    print(f"\n{Colors.BOLD}🦉 Strix Monitor Launcher{Colors.RESET}\n")
    
    # 检查依赖
    check_dependencies()
    
    try:
        if args.command in ['start', 'install']:
            install_node_dependencies(monitor_dir)
            install_python_dependencies(backend_dir)
        
        if args.command == 'install':
            print_success("依赖安装完成")
            return
        
        if args.command in ['start', 'build', 'frontend']:
            build_frontend(monitor_dir)
        
        if args.command == 'build':
            print_success("前端构建完成")
            return
        
        processes = []
        
        if args.command in ['start', 'backend']:
            process = start_backend(backend_dir, args.port)
            processes.append(('Backend', process))
        
        if args.command in ['start', 'frontend']:
            time.sleep(2)  # 等待后端启动
            process = start_frontend_dev(monitor_dir)
            processes.append(('Frontend', process))
        
        if args.command == 'start':
            print_success("所有服务已启动")
            print_info("访问 http://localhost:5173")
            print_info("后端API: http://localhost:8000")
        
        # 保持运行
        print_info("按 Ctrl+C 停止服务\n")
        
        def signal_handler(sig, frame):
            print(f"\n{Colors.BOLD}停止服务...{Colors.RESET}")
            for name, process in processes:
                if process.poll() is None:
                    process.terminate()
                    try:
                        process.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        process.kill()
                    print_info(f"{name} 已停止")
            print_success("所有服务已停止")
            sys.exit(0)
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
        
        # 读取输出
        for name, process in processes:
            if process.stdout:
                while True:
                    line = process.stdout.readline()
                    if not line:
                        break
                    print(f"[{name}] {line.rstrip()}")
    
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}中断...{Colors.RESET}")
        for name, process in processes:
            if process.poll() is None:
                process.terminate()
        sys.exit(0)
    except Exception as e:
        print_error(f"发生错误: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
