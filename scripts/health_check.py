"""系统健康检查脚本 - 验证所有组件是否正常工作"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.logger import get_logger

logger = get_logger(__name__)


def check_imports():
    """检查所有模块是否可以正常导入"""
    logger.info("Checking imports...")
    
    checks = []
    
    try:
        from src.detection import (
            ScreenCapture,
            SkillDetector,
            CooldownRecognizer,
            BuffCountRecognizer,
            SpecialStateDetector
        )
        checks.append(("Detection modules", True, None))
    except Exception as e:
        checks.append(("Detection modules", False, str(e)))
    
    try:
        from src.state import GameStateManager
        checks.append(("State module", True, None))
    except Exception as e:
        checks.append(("State module", False, str(e)))
    
    try:
        from src.tracking import StateTracker
        checks.append(("Tracking module", True, None))
    except Exception as e:
        checks.append(("Tracking module", False, str(e)))
    
    try:
        from src.macro import ConditionEvaluator, ActionExecutor, MacroEngine
        checks.append(("Macro modules", True, None))
    except Exception as e:
        checks.append(("Macro modules", False, str(e)))
    
    try:
        from src.input import InputSimulator
        checks.append(("Input module", True, None))
    except Exception as e:
        checks.append(("Input module", False, str(e)))
    
    try:
        from src.config_manager import ConfigManager
        checks.append(("Config manager", True, None))
    except Exception as e:
        checks.append(("Config manager", False, str(e)))
    
    try:
        from src.error_handler import get_error_handler
        checks.append(("Error handler", True, None))
    except Exception as e:
        checks.append(("Error handler", False, str(e)))
    
    try:
        from src.resource_manager import get_resource_manager
        checks.append(("Resource manager", True, None))
    except Exception as e:
        checks.append(("Resource manager", False, str(e)))
    
    try:
        from src.training import ModelTrainer
        checks.append(("Training module", True, None))
    except Exception as e:
        checks.append(("Training module", False, str(e)))
    
    try:
        from src.ui import MainWindow, MacroEditor, DebugPanel, TrainerWindow, SettingsDialog
        checks.append(("UI modules", True, None))
    except Exception as e:
        checks.append(("UI modules", False, str(e)))
    
    return checks


def check_dependencies():
    """检查依赖库是否安装"""
    logger.info("Checking dependencies...")
    
    checks = []
    
    dependencies = [
        "mss",
        "ultralytics",
        "cv2",
        "paddleocr",
        "pynput",
        "PyQt6",
        "yaml",
        "numpy"
    ]
    
    for dep in dependencies:
        try:
            __import__(dep)
            checks.append((dep, True, None))
        except ImportError as e:
            checks.append((dep, False, str(e)))
    
    return checks


def check_directories():
    """检查必要的目录是否存在"""
    logger.info("Checking directories...")
    
    checks = []
    
    directories = [
        "config",
        "logs",
        "models",
        "training_data",
        "src",
        "tests"
    ]
    
    for directory in directories:
        exists = os.path.exists(directory)
        checks.append((directory, exists, None if exists else "Directory not found"))
    
    return checks


def print_results(title, checks):
    """打印检查结果
    
    Args:
        title: 标题
        checks: 检查结果列表 [(name, success, error), ...]
    """
    print(f"\n{'=' * 60}")
    print(f"{title}")
    print(f"{'=' * 60}")
    
    for name, success, error in checks:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status:10} {name:30}", end="")
        if error:
            print(f" - {error}")
        else:
            print()
    
    passed = sum(1 for _, success, _ in checks if success)
    total = len(checks)
    print(f"\nResult: {passed}/{total} passed")
    
    return passed == total


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("游戏技能监控宏工具 - 系统健康检查")
    print("=" * 60)
    
    all_passed = True
    
    # 检查依赖
    dep_checks = check_dependencies()
    all_passed &= print_results("Dependency Check", dep_checks)
    
    # 检查目录
    dir_checks = check_directories()
    all_passed &= print_results("Directory Check", dir_checks)
    
    # 检查导入
    import_checks = check_imports()
    all_passed &= print_results("Import Check", import_checks)
    
    # 总结
    print("\n" + "=" * 60)
    if all_passed:
        print("✓ All checks passed! System is healthy.")
        print("=" * 60)
        return 0
    else:
        print("✗ Some checks failed. Please fix the issues above.")
        print("=" * 60)
        return 1


if __name__ == "__main__":
    sys.exit(main())
