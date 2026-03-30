#!/usr/bin/env python3
"""基础功能测试"""

import sys

def test_basic_initialization():
    """测试基础组件初始化"""
    
    print("=" * 60)
    print("测试基础组件初始化")
    print("=" * 60)
    
    tests = []
    
    # 测试屏幕捕获
    try:
        from src.detection import ScreenCapture
        screen_capture = ScreenCapture()
        tests.append(("ScreenCapture", True, None))
    except Exception as e:
        tests.append(("ScreenCapture", False, str(e)))
    
    # 测试游戏状态管理器
    try:
        from src.state import GameStateManager
        game_state = GameStateManager()
        tests.append(("GameStateManager", True, None))
    except Exception as e:
        tests.append(("GameStateManager", False, str(e)))
    
    # 测试配置管理器
    try:
        from src.config_manager import ConfigManager
        config_mgr = ConfigManager()
        config = config_mgr.get_current_config()
        tests.append(("ConfigManager", True, None))
    except Exception as e:
        tests.append(("ConfigManager", False, str(e)))
    
    # 测试输入模拟器
    try:
        from src.input import InputSimulator
        input_sim = InputSimulator()
        tests.append(("InputSimulator", True, None))
    except Exception as e:
        tests.append(("InputSimulator", False, str(e)))
    
    # 测试条件评估器
    try:
        from src.macro import ConditionEvaluator
        from src.state import GameStateManager
        game_state = GameStateManager()
        cond_eval = ConditionEvaluator(game_state)
        tests.append(("ConditionEvaluator", True, None))
    except Exception as e:
        tests.append(("ConditionEvaluator", False, str(e)))
    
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
    success = test_basic_initialization()
    sys.exit(0 if success else 1)
