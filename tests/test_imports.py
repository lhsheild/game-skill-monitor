#!/usr/bin/env python3
"""测试所有模块导入"""

import sys

def test_imports():
    """测试所有关键模块的导入"""
    
    print("=" * 60)
    print("测试模块导入")
    print("=" * 60)
    
    tests = []
    
    # 测试检测模块
    try:
        from src.detection import (
            ScreenCapture,
            SkillDetector,
            CooldownRecognizer,
            BuffCountRecognizer,
            SpecialStateDetector
        )
        tests.append(("Detection modules", True, None))
    except Exception as e:
        tests.append(("Detection modules", False, str(e)))
    
    # 测试状态模块
    try:
        from src.state import GameStateManager
        tests.append(("State module", True, None))
    except Exception as e:
        tests.append(("State module", False, str(e)))
    
    # 测试跟踪模块
    try:
        from src.tracking import StateTracker
        tests.append(("Tracking module", True, None))
    except Exception as e:
        tests.append(("Tracking module", False, str(e)))
    
    # 测试宏模块
    try:
        from src.macro import ConditionEvaluator, ActionExecutor, MacroEngine
        tests.append(("Macro modules", True, None))
    except Exception as e:
        tests.append(("Macro modules", False, str(e)))
    
    # 测试输入模块
    try:
        from src.input import InputSimulator
        tests.append(("Input module", True, None))
    except Exception as e:
        tests.append(("Input module", False, str(e)))
    
    # 测试配置管理器
    try:
        from src.config_manager import ConfigManager
        tests.append(("Config manager", True, None))
    except Exception as e:
        tests.append(("Config manager", False, str(e)))
    
    # 测试UI模块
    try:
        from src.ui import MainWindow, MacroEditor, DebugPanel, TrainerWindow, SettingsDialog
        tests.append(("UI modules", True, None))
    except Exception as e:
        tests.append(("UI modules", False, str(e)))
    
    # 测试数据模型
    try:
        from src.models import (
            SkillState, Detection, GameState, MacroScript, Config
        )
        tests.append(("Data models", True, None))
    except Exception as e:
        tests.append(("Data models", False, str(e)))
    
    # 打印结果
    print()
    for name, success, error in tests:
        status = "✓ PASS" if success else "✗ FAIL"
        print(f"{status:10} {name:30}", end="")
        if error:
            print(f"\n           Error: {error}")
        else:
            print()
    
    # 统计
    passed = sum(1 for _, success, _ in tests if success)
    total = len(tests)
    
    print()
    print("=" * 60)
    print(f"结果: {passed}/{total} 通过")
    print("=" * 60)
    
    return passed == total


if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
