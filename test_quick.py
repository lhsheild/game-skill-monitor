"""快速功能测试 - 测试关键功能是否正常工作"""

import sys

def test_imports():
    """测试所有模块导入"""
    print("=" * 60)
    print("测试模块导入")
    print("=" * 60)
    
    modules = [
        ("检测模块", "src.detection"),
        ("状态管理", "src.state"),
        ("跟踪模块", "src.tracking"),
        ("宏引擎", "src.macro"),
        ("输入模拟", "src.input"),
        ("配置管理", "src.config_manager"),
        ("错误处理", "src.error_handler"),
        ("资源管理", "src.resource_manager"),
        ("模型训练", "src.training"),
        ("UI模块", "src.ui"),
    ]
    
    passed = 0
    for name, module in modules:
        try:
            __import__(module)
            print(f"✓ {name}")
            passed += 1
        except Exception as e:
            print(f"✗ {name}: {e}")
    
    print(f"\n结果: {passed}/{len(modules)} 通过\n")
    return passed == len(modules)

def test_core_components():
    """测试核心组件初始化"""
    print("=" * 60)
    print("测试核心组件初始化")
    print("=" * 60)
    
    results = {}
    
    # 1. 屏幕捕获
    try:
        from src.detection import ScreenCapture
        sc = ScreenCapture()
        frame = sc.capture_frame()
        print(f"✓ 屏幕捕获: {frame.shape}")
        results["屏幕捕获"] = True
    except Exception as e:
        print(f"✗ 屏幕捕获: {e}")
        results["屏幕捕获"] = False
    
    # 2. YOLO检测器
    try:
        from src.detection import SkillDetector
        detector = SkillDetector(model_path="yolo11n.pt")
        stats = detector.get_stats()
        print(f"✓ YOLO检测器: {stats['device']}")
        results["YOLO检测器"] = True
    except Exception as e:
        print(f"✗ YOLO检测器: {e}")
        results["YOLO检测器"] = False
    
    # 3. CD识别器
    try:
        from src.detection import CooldownRecognizer
        cd = CooldownRecognizer()
        print(f"✓ CD识别器")
        results["CD识别器"] = True
    except Exception as e:
        print(f"✗ CD识别器: {e}")
        results["CD识别器"] = False
    
    # 4. Buff识别器
    try:
        from src.detection import BuffCountRecognizer
        buff = BuffCountRecognizer(ocr_engine="paddleocr")
        print(f"✓ Buff识别器")
        results["Buff识别器"] = True
    except Exception as e:
        print(f"✗ Buff识别器: {e}")
        results["Buff识别器"] = False
    
    # 5. 游戏状态管理器
    try:
        from src.state import GameStateManager
        gsm = GameStateManager()
        print(f"✓ 游戏状态管理器")
        results["游戏状态管理器"] = True
    except Exception as e:
        print(f"✗ 游戏状态管理器: {e}")
        results["游戏状态管理器"] = False
    
    # 6. 输入模拟器
    try:
        from src.input import InputSimulator
        input_sim = InputSimulator()
        print(f"✓ 输入模拟器")
        results["输入模拟器"] = True
    except Exception as e:
        print(f"✗ 输入模拟器: {e}")
        results["输入模拟器"] = False
    
    # 7. 配置管理器
    try:
        from src.config_manager import ConfigManager
        cm = ConfigManager(config_dir="config")
        config = cm.get_current_config()
        print(f"✓ 配置管理器: {config.game_window_title}")
        results["配置管理器"] = True
    except Exception as e:
        print(f"✗ 配置管理器: {e}")
        results["配置管理器"] = False
    
    passed = sum(1 for v in results.values() if v)
    print(f"\n结果: {passed}/{len(results)} 通过\n")
    return passed == len(results)

def test_ui_components():
    """测试UI组件"""
    print("=" * 60)
    print("测试UI组件")
    print("=" * 60)
    
    try:
        from PyQt6.QtWidgets import QApplication
        from src.config_manager import ConfigManager
        from src.state import GameStateManager
        from src.tracking import StateTracker
        from src.macro import MacroEngine, ConditionEvaluator, ActionExecutor
        from src.input import InputSimulator
        from src.detection import (
            ScreenCapture, SkillDetector, CooldownRecognizer,
            BuffCountRecognizer, SpecialStateDetector
        )
        
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        # 初始化依赖
        config_manager = ConfigManager(config_dir="config")
        state_manager = GameStateManager()
        
        screen_capture = ScreenCapture()
        skill_detector = SkillDetector(model_path="yolo11n.pt")
        cd_recognizer = CooldownRecognizer()
        buff_recognizer = BuffCountRecognizer(ocr_engine="paddleocr")
        special_detector = SpecialStateDetector()
        
        state_tracker = StateTracker(
            screen_capture=screen_capture,
            skill_detector=skill_detector,
            cooldown_recognizer=cd_recognizer,
            buff_count_recognizer=buff_recognizer,
            special_state_detector=special_detector,
            game_state_manager=state_manager,
            target_fps=20.0
        )
        
        input_sim = InputSimulator()
        evaluator = ConditionEvaluator(state_manager)
        executor = ActionExecutor(input_sim)
        
        macro_engine = MacroEngine(
            condition_evaluator=evaluator,
            action_executor=executor,
            game_state_manager=state_manager,
            evaluation_frequency=20.0
        )
        
        results = {}
        
        # 测试主窗口
        try:
            from src.ui import MainWindow
            main_window = MainWindow(
                state_tracker=state_tracker,
                macro_engine=macro_engine,
                game_state_manager=state_manager,
                config_manager=config_manager
            )
            print(f"✓ 主窗口")
            results["主窗口"] = True
        except Exception as e:
            print(f"✗ 主窗口: {e}")
            results["主窗口"] = False
        
        # 测试设置对话框
        try:
            from src.ui.settings_dialog import SettingsDialog
            settings = SettingsDialog(config_manager)
            print(f"✓ 设置对话框")
            results["设置对话框"] = True
        except Exception as e:
            print(f"✗ 设置对话框: {e}")
            results["设置对话框"] = False
        
        # 测试调试面板
        try:
            from src.ui.debug_panel import DebugPanel
            debug = DebugPanel(
                macro_engine=macro_engine,
                condition_evaluator=evaluator,
                game_state_manager=state_manager
            )
            print(f"✓ 调试面板")
            results["调试面板"] = True
        except Exception as e:
            print(f"✗ 调试面板: {e}")
            results["调试面板"] = False
        
        # 测试训练窗口
        try:
            from src.ui.trainer_window import TrainerWindow
            from src.training import ModelTrainer
            trainer = ModelTrainer(
                screen_capture=screen_capture,
                data_dir="training_data",
                model_dir="models"
            )
            trainer_window = TrainerWindow(
                trainer=trainer,
                screen_capture=screen_capture
            )
            print(f"✓ 训练窗口")
            results["训练窗口"] = True
        except Exception as e:
            print(f"✗ 训练窗口: {e}")
            results["训练窗口"] = False
        
        passed = sum(1 for v in results.values() if v)
        print(f"\n结果: {passed}/{len(results)} 通过\n")
        return passed == len(results)
        
    except Exception as e:
        print(f"✗ UI测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("  游戏技能监控宏工具 - 快速功能测试")
    print("=" * 60 + "\n")
    
    results = []
    
    # 运行测试
    results.append(("模块导入", test_imports()))
    results.append(("核心组件", test_core_components()))
    results.append(("UI组件", test_ui_components()))
    
    # 打印总结
    print("=" * 60)
    print("测试总结")
    print("=" * 60)
    
    for name, passed in results:
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"{name}: {status}")
    
    total_passed = sum(1 for _, p in results if p)
    print(f"\n总计: {total_passed}/{len(results)} 通过")
    
    if total_passed == len(results):
        print("\n🎉 所有测试通过！系统运行正常。")
        return 0
    else:
        print(f"\n⚠ {len(results) - total_passed} 个测试失败")
        return 1

if __name__ == "__main__":
    sys.exit(main())
