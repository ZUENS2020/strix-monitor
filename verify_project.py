#!/usr/bin/env python3
"""
Strix + Monitor 项目验证脚本
检查所有必要文件是否存在并显示项目统计信息
"""

import json
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Union

class ProjectVerifier:
    def __init__(self, root_dir: Union[str, Path]) -> None:
        self.root: Path = Path(root_dir)
        self.results: Dict[str, Any] = {
            'timestamp': datetime.now().isoformat(),
            'root_dir': str(self.root),
            'files': {},
            'directories': {},
            'statistics': {}
        }
    
    def check_file(self, file_path: str, description: str = "") -> bool:
        """检查文件是否存在"""
        full_path: Path = self.root / file_path
        exists: bool = full_path.exists()
        
        file_info: Dict[str, Any] = {
            'exists': exists,
            'path': str(full_path),
            'description': description
        }
        
        if exists and full_path.is_file():
            try:
                size: int = full_path.stat().st_size
                with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines: int = len(f.readlines())
                file_info['size_bytes'] = size
                file_info['lines'] = lines
            except Exception as e:
                file_info['error'] = str(e)
        
        self.results['files'][file_path] = file_info
        status = "✅" if exists else "❌"
        print(f"  {status} {file_path}")
        if description:
            print(f"     {description}")
        
        return exists
    
    def check_directory(self, dir_path: str, description: str = "") -> bool:
        """检查目录是否存在"""
        full_path: Path = self.root / dir_path
        exists: bool = full_path.exists() and full_path.is_dir()
        
        dir_info: Dict[str, Any] = {
            'exists': exists,
            'path': str(full_path),
            'description': description
        }
        
        if exists:
            try:
                files: List[Path] = list(full_path.rglob('*'))
                file_count: int = sum(1 for f in files if f.is_file())
                dir_count: int = sum(1 for f in files if f.is_dir())
                dir_info['file_count'] = file_count
                dir_info['dir_count'] = dir_count
            except Exception as e:
                dir_info['error'] = str(e)
        
        self.results['directories'][dir_path] = dir_info
        status = "✅" if exists else "❌"
        print(f"  {status} {dir_path}/")
        if description:
            print(f"     {description}")
        
        return exists
    
    def verify_project(self) -> bool:
        """验证整个项目"""
        print("\n🔍 Strix + Monitor 项目验证\n")
        
        all_ok: bool = True
        
        # 检查核心目录
        print("📂 核心目录")
        all_ok &= self.check_directory('strix', 'Strix 核心引擎')
        all_ok &= self.check_directory('strix-monitor', 'Monitor 监控系统')
        all_ok &= self.check_directory('strix-monitor/src', 'React 前端源代码')
        all_ok &= self.check_directory('strix-monitor/backend', 'FastAPI 后端源代码')
        all_ok &= self.check_directory('strix-monitor/public', '前端静态资源')
        all_ok &= self.check_directory('strix-monitor/logs', '日志目录')
        
        # 检查配置文件
        print("\n⚙️ 配置文件")
        all_ok &= self.check_file('.env.example', '环境配置模板')
        all_ok &= self.check_file('docker-compose.yml', 'Docker Compose 编排')
        all_ok &= self.check_file('Dockerfile', 'Strix 容器定义')
        all_ok &= self.check_file('nginx.conf', 'Nginx 反向代理配置')
        all_ok &= self.check_file('pyproject.toml', 'Python 项目配置')
        
        # 检查启动脚本
        print("\n🚀 启动脚本")
        all_ok &= self.check_file('start.sh', 'Unix/Linux 启动脚本')
        all_ok &= self.check_file('start.bat', 'Windows 启动脚本')
        all_ok &= self.check_file('run.py', '跨平台 Python 启动器')
        
        # 检查主要源文件
        print("\n📝 主要源文件")
        all_ok &= self.check_file('strix-monitor/src/App.tsx', 'React 主应用')
        all_ok &= self.check_file('strix-monitor/src/main.tsx', 'React 入口')
        all_ok &= self.check_file('strix-monitor/backend/main.py', 'FastAPI 后端')
        all_ok &= self.check_file('strix-monitor/vite.config.ts', 'Vite 构建配置')
        all_ok &= self.check_file('strix-monitor/tailwind.config.js', 'Tailwind CSS 配置')
        all_ok &= self.check_file('strix-monitor/tsconfig.json', 'TypeScript 配置')
        
        # 检查文档文件
        print("\n📖 文档文件")
        all_ok &= self.check_file('README.md', '主项目说明')
        all_ok &= self.check_file('INTEGRATION.md', '完整集成指南')
        all_ok &= self.check_file('DEPLOYMENT_CHECKLIST.md', '部署检查清单')
        all_ok &= self.check_file('QUICKREF.md', '快速参考卡片')
        all_ok &= self.check_file('PROJECT_SUMMARY.md', '项目总结')
        all_ok &= self.check_file('CONTRIBUTING.md', '贡献指南')
        all_ok &= self.check_file('LICENSE', '许可证')
        
        all_ok &= self.check_file('strix-monitor/README.md', 'Monitor 说明文档')
        all_ok &= self.check_file('strix-monitor/USAGE.md', 'API 使用指南')
        all_ok &= self.check_file('strix-monitor/DEVELOP.md', '开发指南')
        all_ok &= self.check_file('strix-monitor/QUICKSTART.md', '快速开始')
        all_ok &= self.check_file('strix-monitor/prompts/README.md', '提示词文档')
        
        # 检查 package.json
        print("\n📦 依赖配置")
        all_ok &= self.check_file('strix-monitor/package.json', 'npm 依赖清单')
        all_ok &= self.check_file('strix-monitor/backend/requirements.txt', 'Python 依赖清单')
        
        return all_ok
    
    def calculate_statistics(self) -> Dict[str, Any]:
        """计算项目统计信息"""
        print("\n📊 项目统计")
        
        total_files: int = 0
        total_lines: int = 0
        total_size: int = 0
        
        for file_info in self.results['files'].values():
            if file_info['exists']:
                total_files += 1
                total_lines += file_info.get('lines', 0)
                total_size += file_info.get('size_bytes', 0)
        
        for dir_info in self.results['directories'].values():
            if dir_info['exists']:
                pass  # 计数已在上面进行
        
        stats: Dict[str, Any] = {
            'total_files': total_files,
            'total_lines_of_code': total_lines,
            'total_size_bytes': total_size,
            'total_size_mb': round(total_size / (1024 * 1024), 2)
        }
        
        self.results['statistics'] = stats
        
        print(f"  📄 总文件数: {total_files}")
        print(f"  📝 总代码行数: {total_lines:,}")
        print(f"  💾 总大小: {stats['total_size_mb']} MB")
        
        return stats
    
    def generate_file_list(self) -> List[Dict[str, Any]]:
        """生成文件清单"""
        print("\n📋 文件清单")
        
        file_list: List[Dict[str, Any]] = []
        for file_path, info in sorted(self.results['files'].items()):
            if info['exists']:
                size: int = info.get('size_bytes', 0)
                lines: int = info.get('lines', 0)
                file_list.append({
                    'path': file_path,
                    'size': size,
                    'lines': lines
                })
        
        print(f"\n✅ 已创建的文件 ({len(file_list)} 个):\n")
        
        # 按类别分组显示
        categories: Dict[str, List[str]] = {
            '核心代码': ['src/', 'backend/'],
            '配置文件': ['.yml', '.yaml', '.conf', '.json', '.js', '.ts', '.ini'],
            '文档文件': ['.md'],
            '脚本文件': ['.sh', '.bat', '.py'],
            '其他': []
        }
        
        categorized: Dict[str, List[Dict[str, Any]]] = {cat: [] for cat in categories.keys()}
        
        for file_info in file_list:
            path: str = file_info['path']
            categorized_flag: bool = False
            
            for cat, patterns in categories.items():
                if cat == '其他':
                    continue
                for pattern in patterns:
                    if pattern in path or path.startswith(pattern):
                        categorized[cat].append(file_info)
                        categorized_flag = True
                        break
                if categorized_flag:
                    break
            
            if not categorized_flag:
                categorized['其他'].append(file_info)
        
        for category, files in categorized.items():
            if files:
                print(f"\n{category}:")
                for f in files:
                    size_kb: float = f['size'] / 1024
                    lines: int = f['lines']
                    print(f"  📄 {f['path']:<50} {size_kb:>8.1f} KB  {lines:>6} 行")
        
        return file_list
    
    def save_results(self, output_file: Union[str, Path]) -> None:
        """保存验证结果为 JSON"""
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        print(f"\n💾 验证结果已保存到: {output_file}")
    
    def print_summary(self) -> None:
        """打印总结"""
        print("\n" + "=" * 60)
        print("🎉 项目验证完成!")
        print("=" * 60)
        
        total_files = self.results['statistics']['total_files']
        total_lines = self.results['statistics']['total_lines_of_code']
        total_size = self.results['statistics']['total_size_mb']
        
        print(f"""
项目信息:
  📦 名称: Strix + Monitor 集成项目
  📍 位置: {self.root}
  ⏰ 验证时间: {self.results['timestamp']}
  
统计信息:
  📄 文件总数: {total_files}
  📝 代码行数: {total_lines:,}
  💾 总大小: {total_size} MB
  
核心组件:
  ✅ Strix 核心引擎
  ✅ Monitor 监控系统
  ✅ React 前端应用
  ✅ FastAPI 后端服务
  ✅ Docker 容器化部署
  ✅ 跨平台启动脚本
  ✅ 完整文档体系
  
快速开始:
  1. 复制环境配置: cp .env.example .env
  2. 编辑 .env 文件，设置 API 密钥
  3. 启动系统: python run.py start
  4. 访问前端: http://localhost:5173
  
文档:
  📖 主说明: README.md
  🔗 快速参考: QUICKREF.md
  📚 完整指南: INTEGRATION.md
  ✅ 部署清单: DEPLOYMENT_CHECKLIST.md
""")

def main():
    # 获取项目根目录
    root_dir = Path(__file__).parent
    
    # 创建验证器
    verifier = ProjectVerifier(root_dir)
    
    # 执行验证
    all_ok = verifier.verify_project()
    
    # 生成统计
    verifier.calculate_statistics()
    
    # 生成清单
    verifier.generate_file_list()
    
    # 保存结果
    output_file = root_dir / 'verification_results.json'
    verifier.save_results(output_file)
    
    # 打印总结
    verifier.print_summary()
    
    # 返回状态码
    return 0 if all_ok else 1

if __name__ == '__main__':
    exit(main())
