"""准备上传到GitHub的清理脚本"""

import os
import shutil
from pathlib import Path

def get_size_mb(path):
    """获取文件或目录大小（MB）"""
    if os.path.isfile(path):
        return os.path.getsize(path) / (1024 * 1024)
    
    total = 0
    for dirpath, dirnames, filenames in os.walk(path):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            if os.path.exists(filepath):
                total += os.path.getsize(filepath)
    return total / (1024 * 1024)

def find_large_files(root_dir, size_limit_mb=10):
    """查找大文件"""
    large_files = []
    
    for dirpath, dirnames, filenames in os.walk(root_dir):
        # 跳过虚拟环境
        if '.venv' in dirpath or 'venv' in dirpath:
            continue
        
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            try:
                size_mb = get_size_mb(filepath)
                if size_mb > size_limit_mb:
                    large_files.append((filepath, size_mb))
            except:
                pass
    
    return sorted(large_files, key=lambda x: x[1], reverse=True)

def check_sensitive_patterns(root_dir):
    """检查可能的敏感信息"""
    sensitive_patterns = [
        'password', 'secret', 'api_key', 'token', 
        'private_key', 'access_key', 'credential'
    ]
    
    suspicious_files = []
    
    for dirpath, dirnames, filenames in os.walk(root_dir):
        # 跳过虚拟环境和缓存
        if any(skip in dirpath for skip in ['.venv', 'venv', '__pycache__', '.git']):
            continue
        
        for filename in filenames:
            # 只检查文本文件
            if not filename.endswith(('.py', '.yaml', '.yml', '.txt', '.md', '.json')):
                continue
            
            filepath = os.path.join(dirpath, filename)
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read().lower()
                    for pattern in sensitive_patterns:
                        if pattern in content:
                            suspicious_files.append((filepath, pattern))
                            break
            except:
                pass
    
    return suspicious_files

def list_files_to_clean():
    """列出建议清理的文件"""
    files_to_clean = {
        "大文件（模型和数据）": [
            "models/*.pt",
            "models/*.pth",
            "models/*.onnx",
            "training_data/images/",
            "training_data/labels/",
            "yolo*.pt",
        ],
        "临时文件": [
            "logs/*.log",
            "__pycache__/",
            ".pytest_cache/",
            ".coverage",
            "*.pyc",
            "*.pyo",
        ],
        "IDE配置": [
            ".vscode/",
            ".idea/",
            "*.swp",
            "*.swo",
        ],
        "缓存": [
            ".paddleocr/",
            ".cache/",
        ],
    }
    
    return files_to_clean

def main():
    """主函数"""
    print("=" * 60)
    print("  GitHub 上传准备检查")
    print("=" * 60)
    
    root_dir = "."
    
    # 1. 检查大文件
    print("\n[1] 检查大文件（>10MB）...")
    large_files = find_large_files(root_dir, size_limit_mb=10)
    
    if large_files:
        print(f"  发现 {len(large_files)} 个大文件：")
        for filepath, size_mb in large_files[:10]:  # 只显示前10个
            print(f"    - {filepath}: {size_mb:.2f} MB")
        if len(large_files) > 10:
            print(f"    ... 还有 {len(large_files) - 10} 个文件")
    else:
        print("  ✓ 没有发现大文件")
    
    # 2. 检查敏感信息
    print("\n[2] 检查可能的敏感信息...")
    suspicious = check_sensitive_patterns(root_dir)
    
    if suspicious:
        print(f"  ⚠ 发现 {len(suspicious)} 个可疑文件：")
        for filepath, pattern in suspicious[:10]:
            print(f"    - {filepath}: 包含 '{pattern}'")
        if len(suspicious) > 10:
            print(f"    ... 还有 {len(suspicious) - 10} 个文件")
        print("\n  请手动检查这些文件，确保没有真实的敏感信息！")
    else:
        print("  ✓ 没有发现明显的敏感信息")
    
    # 3. 列出建议清理的文件
    print("\n[3] 建议清理的文件类型：")
    files_to_clean = list_files_to_clean()
    
    for category, patterns in files_to_clean.items():
        print(f"\n  {category}:")
        for pattern in patterns:
            print(f"    - {pattern}")
    
    # 4. 检查 .gitignore
    print("\n[4] 检查 .gitignore...")
    gitignore_path = Path(".gitignore")
    if gitignore_path.exists():
        print("  ✓ .gitignore 文件存在")
    else:
        print("  ✗ .gitignore 文件不存在！")
    
    # 5. 检查 LICENSE
    print("\n[5] 检查 LICENSE...")
    license_path = Path("LICENSE")
    if license_path.exists():
        print("  ✓ LICENSE 文件存在")
    else:
        print("  ✗ LICENSE 文件不存在！")
    
    # 6. 检查 README
    print("\n[6] 检查 README...")
    readme_paths = [Path("README.md"), Path("README_GITHUB.md")]
    readme_exists = any(p.exists() for p in readme_paths)
    if readme_exists:
        print("  ✓ README 文件存在")
    else:
        print("  ✗ README 文件不存在！")
    
    # 7. 总结
    print("\n" + "=" * 60)
    print("  检查完成")
    print("=" * 60)
    
    print("\n下一步：")
    print("1. 查看 GITHUB_CHECKLIST.md 了解详细清单")
    print("2. 手动删除或移动大文件")
    print("3. 检查并删除敏感信息")
    print("4. 运行测试确保代码正常：python test_quick.py")
    print("5. 初始化Git仓库：git init")
    print("6. 添加文件：git add .")
    print("7. 提交：git commit -m 'Initial commit'")
    print("8. 推送到GitHub")
    
    print("\n⚠ 重要提醒：")
    print("- 不要上传 .venv/ 虚拟环境")
    print("- 不要上传大文件（>100MB）")
    print("- 不要上传敏感信息（密钥、密码）")
    print("- 确保 .gitignore 配置正确")

if __name__ == "__main__":
    main()
