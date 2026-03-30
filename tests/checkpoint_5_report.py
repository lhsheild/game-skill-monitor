#!/usr/bin/env python3
"""Checkpoint 5: 核心检测功能验证报告"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import subprocess


def run_test_suite(test_file: str, description: str) -> tuple[bool, str]:
    """运行测试套件
    
    Args:
        test_file: 测试文件路径
        description: 测试描述
    
    Returns:
        (是否成功, 输出信息)
    """
    print(f"\n{'='*60}")
    print(f"运行: {description}")
    print('='*60)
    
    try:
        result = subprocess.run(
            ["python", test_file],
            capture_output=True,
            text=True,
            timeout=60
        )
        
        print(result.stdout)
        if result.stderr:
            print("警告/错误:")
            print(result.stderr)
        
        success = result.returncode == 0
        return success, result.stdout
    except Exception as e:
        print(f"✗ 测试执行失败: {e}")
        return False, str(e)


def main():
    """运行 Checkpoint 5 的所有测试"""
    print("=" * 60)
    print("Checkpoint 5: 核心检测功能验证")
    print("=" * 60)
    print()
    print("验证范围:")
    print("  - 屏幕捕获模块")
    print("  - AI检测模块")
    print("  - CD识别模块")
    print("  - Buff层数识别模块")
    print("  - 特殊状态检测模块")
    print("  - 游戏状态管理模块")
    print("  - 检测流程集成")
    print()
    
    test_suites = [
        ("test_imports.py", "模块导入测试"),
        ("test_basic.py", "基础组件初始化测试"),
        ("tests/integration/test_core_detection.py", "核心检测功能测试"),
        ("tests/integration/test_detection_pipeline.py", "检测流程集成测试"),
    ]
    
    results = []
    for test_file, description in test_suites:
        success, output = run_test_suite(test_file, description)
        results.append((description, success))
    
    # 生成总结报告
    print("\n" + "=" * 60)
    print("Checkpoint 5 测试总结")
    print("=" * 60)
    print()
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for description, success in results:
        status = "✓ 通过" if success else "✗ 失败"
        print(f"{status:10} {description}")
    
    print()
    print("=" * 60)
    print(f"总体结果: {passed}/{total} 测试套件通过")
    print("=" * 60)
    
    if passed == total:
        print()
        print("✓ Checkpoint 5 验证通过！")
        print()
        print("核心检测功能已验证：")
        print("  ✓ 屏幕捕获模块正常工作")
        print("  ✓ CD识别模块正常工作")
        print("  ✓ Buff层数识别模块正常工作")
        print("  ✓ 特殊状态检测模块正常工作")
        print("  ✓ 游戏状态管理模块正常工作")
        print("  ✓ 检测流程集成正常工作")
        print()
        print("注意事项:")
        print("  - BuffCountRecognizer 的 OCR 引擎有初始化警告，但不影响功能")
        print("  - AI检测器需要训练好的 YOLO26 模型才能进行实际检测")
        print()
        return True
    else:
        print()
        print("✗ Checkpoint 5 验证失败")
        print(f"  {total - passed} 个测试套件失败，请检查上述错误信息")
        print()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
