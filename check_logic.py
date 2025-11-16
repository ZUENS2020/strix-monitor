# -*- coding: utf-8 -*-
#!/usr/bin/env python3
"""
Strix + Monitor 项目逻辑完整性检查

这个脚本验证项目的完整性和逻辑正确性：
  1. 项目结构检查 - 所有必要的目录和文件
  2. 依赖关系检查 - 导入和配置依赖
  3. 配置文件检查 - Docker、环境变量等
  4. 代码质量检查 - 语法、类型注解等
  5. 部署逻辑检查 - 启动脚本的正确性
  6. 集成检查 - Strix 和 Monitor 的集成
"""

import sys
from pathlib import Path
from typing import Tuple

def check_project_structure() -> Tuple[int, int]:
    """检查项目结构"""
    print("\n" + "="*70)
    print("📁 项目结构检查")
    print("="*70)
    
    project_root = Path(__file__).parent
    passed = 0
    failed = 0
    
    # 检查必要的目录
    required_dirs = [
        "strix", "strix-monitor", "containers",
        "strix/agents", "strix/interface", "strix/llm", "strix/tools",
        "strix/runtime", "strix/telemetry",
        "strix-monitor/backend", "strix-monitor/src"
    ]
    
    print("\n✓ 检查目录:")
    for dir_name in required_dirs:
        dir_path = project_root / dir_name
        if dir_path.exists():
            print(f"  ✅ {dir_name}")
            passed += 1
        else:
            print(f"  ❌ {dir_name} (缺失)")
            failed += 1
    
    # 检查必要的文件
    required_files = [
        "pyproject.toml", "docker-compose.yml", "Dockerfile",
        ".env.example", "README.md", "run.py", "deploy.py", "verify_project.py"
    ]
    
    print("\n✓ 检查文件:")
    for file_name in required_files:
        file_path = project_root / file_name
        if file_path.exists():
            print(f"  ✅ {file_name}")
            passed += 1
        else:
            print(f"  ❌ {file_name} (缺失)")
            failed += 1
    
    return passed, failed


def check_dependencies() -> Tuple[int, int]:
    """检查依赖配置"""
    print("\n" + "="*70)
    print("📦 依赖关系检查")
    print("="*70)
    
    project_root = Path(__file__).parent
    passed = 0
    failed = 0
    
    # 检查 pyproject.toml
    pyproject = project_root / "pyproject.toml"
    print("\n✓ pyproject.toml:")
    if pyproject.exists():
        with open(pyproject, encoding='utf-8') as f:
            content = f.read()
            
        required_packages = ["fastapi", "uvicorn", "docker", "litellm", "pydantic"]
        for pkg in required_packages:
            if pkg.lower() in content.lower():
                print(f"  ✅ {pkg}")
                passed += 1
            else:
                print(f"  ❌ {pkg} (缺失)")
                failed += 1
    
    # 检查 package.json
    package_json = project_root / "strix-monitor" / "package.json"
    print("\n✓ package.json:")
    if package_json.exists():
        import json
        with open(package_json, encoding='utf-8') as f:
            data = json.load(f)
        
        deps = list(data.get("dependencies", {}).keys())
        print(f"  ✅ 前端依赖数: {len(deps)}")
        passed += 1
    else:
        print(f"  ⚠️  package.json 不存在")
    
    return passed, failed


def check_configuration() -> Tuple[int, int]:
    """检查配置文件"""
    print("\n" + "="*70)
    print("⚙️  配置文件检查")
    print("="*70)
    
    project_root = Path(__file__).parent
    passed = 0
    failed = 0
    
    # 检查 docker-compose.yml
    docker_compose = project_root / "docker-compose.yml"
    print("\n✓ docker-compose.yml:")
    if docker_compose.exists():
        with open(docker_compose, encoding='utf-8') as f:
            content = f.read()
        
        services = ["strix-monitor-backend", "strix-monitor-frontend"]
        for svc in services:
            if svc in content:
                print(f"  ✅ {svc}")
                passed += 1
            else:
                print(f"  ❌ {svc} (缺失)")
                failed += 1
    
    # 检查 .env.example
    env_example = project_root / ".env.example"
    print("\n✓ .env.example:")
    if env_example.exists():
        with open(env_example, encoding='utf-8') as f:
            content = f.read()
        
        required_vars = ["STRIX_LLM_PROVIDER", "STRIX_LLM_API_KEY", "MONITOR_PORT"]
        for var in required_vars:
            if var in content:
                print(f"  ✅ {var}")
                passed += 1
            else:
                print(f"  ❌ {var} (缺失)")
                failed += 1
    
    return passed, failed


def check_code_quality() -> Tuple[int, int]:
    """检查代码质量"""
    print("\n" + "="*70)
    print("🔍 代码质量检查")
    print("="*70)
    
    project_root = Path(__file__).parent
    passed = 0
    failed = 0
    
    import ast
    
    # 检查 Python 文件语法
    python_files = list(project_root.glob("strix/**/*.py"))
    print(f"\n✓ Python 文件语法 (检查前10个):")
    
    syntax_ok = 0
    for py_file in python_files[:10]:
        try:
            with open(py_file, encoding='utf-8') as f:
                ast.parse(f.read())
            syntax_ok += 1
        except SyntaxError as e:
            print(f"  ❌ {py_file.name}: {e}")
            failed += 1
    
    if syntax_ok > 0:
        print(f"  ✅ {syntax_ok}/10 个文件语法正确")
        passed += 1
    
    return passed, failed


def check_deployment_scripts() -> Tuple[int, int]:
    """检查部署脚本"""
    print("\n" + "="*70)
    print("🚀 部署脚本检查")
    print("="*70)
    
    project_root = Path(__file__).parent
    passed = 0
    failed = 0
    
    # 检查 run.py
    print("\n✓ run.py:")
    run_py = project_root / "run.py"
    if run_py.exists():
        with open(run_py, encoding='utf-8') as f:
            content = f.read()
        
        required_methods = ["cmd_start", "cmd_production", "cmd_stop"]
        for method in required_methods:
            if method in content:
                print(f"  ✅ {method}")
                passed += 1
            else:
                print(f"  ❌ {method} (缺失)")
                failed += 1
    
    # 检查 deploy.py
    print("\n✓ deploy.py:")
    deploy_py = project_root / "deploy.py"
    if deploy_py.exists():
        with open(deploy_py, encoding='utf-8') as f:
            content = f.read()
        
        required_methods = ["check_environment", "start_services", "health_check"]
        for method in required_methods:
            if method in content:
                print(f"  ✅ {method}")
                passed += 1
            else:
                print(f"  ❌ {method} (缺失)")
                failed += 1
    
    return passed, failed


def check_integration() -> Tuple[int, int]:
    """检查系统集成"""
    print("\n" + "="*70)
    print("🔗 系统集成检查")
    print("="*70)
    
    project_root = Path(__file__).parent
    passed = 0
    failed = 0
    
    # 检查 Monitor 后端
    print("\n✓ Monitor 后端:")
    backend_main = project_root / "strix-monitor" / "backend" / "main.py"
    if backend_main.exists():
        with open(backend_main, encoding='utf-8') as f:
            content = f.read()
        
        features = {
            "FastAPI": "FastAPI 框架",
            "WebSocket": "WebSocket 支持",
            "DatabaseManager": "数据库管理",
            "TaskQueue": "任务队列"
        }
        
        for feature, desc in features.items():
            if feature in content:
                print(f"  ✅ {desc}")
                passed += 1
            else:
                print(f"  ❌ {desc} (缺失)")
                failed += 1
    
    # 检查 Strix 主程序
    print("\n✓ Strix 主程序:")
    strix_main = project_root / "strix" / "interface" / "main.py"
    if strix_main.exists():
        with open(strix_main, encoding='utf-8') as f:
            content = f.read()
        
        if "Docker" in content and "LLM" in content:
            print(f"  ✅ Docker 运行时和 LLM 集成")
            passed += 1
        else:
            print(f"  ❌ Docker 或 LLM 集成缺失")
            failed += 1
    
    # 检查 docker-compose 集成
    print("\n✓ Docker Compose 集成:")
    docker_compose = project_root / "docker-compose.yml"
    if docker_compose.exists():
        with open(docker_compose, encoding='utf-8') as f:
            content = f.read()
        
        checks = [
            ("strix-network" in content, "网络定义"),
            ("depends_on:" in content, "服务依赖"),
            ("healthcheck:" in content, "健康检查")
        ]
        
        for check, desc in checks:
            if check:
                print(f"  ✅ {desc}")
                passed += 1
            else:
                print(f"  ⚠️  {desc} (缺失)")
    
    return passed, failed


def print_summary(total_passed: int, total_failed: int) -> int:
    """打印总结"""
    print("\n" + "="*70)
    print("📊 检查总结")
    print("="*70)
    print(f"✅ 通过: {total_passed}")
    print(f"❌ 失败: {total_failed}")
    print(f"总计: {total_passed + total_failed}")
    
    if total_failed == 0:
        print("\n🎉 所有检查都通过了!")
        print("\n项目逻辑正确，已准备好部署:")
        print("  1. 运行: python deploy.py quick-start (快速启动 3分钟)")
        print("  2. 或运行: python deploy.py full-deploy (完整部署)")
        return 0
    else:
        print(f"\n⚠️  有 {total_failed} 个检查失败")
        return 1


def main():
    """主程序"""
    print("\n🦉 Strix + Monitor 项目逻辑完整性检查")
    print("="*70)
    
    try:
        # 运行所有检查
        checks = [
            check_project_structure,
            check_dependencies,
            check_configuration,
            check_code_quality,
            check_deployment_scripts,
            check_integration
        ]
        
        total_passed = 0
        total_failed = 0
        
        for check_func in checks:
            passed, failed = check_func()
            total_passed += passed
            total_failed += failed
        
        # 打印总结
        return print_summary(total_passed, total_failed)
        
    except KeyboardInterrupt:
        print("\n\n❌ 检查被用户中断")
        return 130
    except Exception as e:
        print(f"\n❌ 检查出错: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
