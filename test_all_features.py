"""全功能测试脚本 - 测试所有主要功能模块"""

import sys
import time
import numpy as np
from pathlib import Path

def print_section(title):
    """打印测试章节标题"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)

def test_detection_modules():
    """测试检测模块"""
    print_section("1. 检测模块测试")
    
    # 1.1 屏幕捕获
    print("\n[1.1] 测试屏幕捕获...")
    try:
        from src.detection import ScreenCapture
        screen_capture = ScreenCapture()
        
        # 测试捕获
        frame = screen_capture.capture()
        if frame is not None:
            print(f"  ✓ 屏幕捕获成功: {frame.shape}")
        else:
            print("  ⚠ 屏幕捕获返回None（可能未设置捕获区域）")
        
        # 测试窗口查找
        try:
            screen_capture.find_game_window("诛仙世界")
            print("  ✓ 窗口查找功能正常")
        except Exception as e:
            print(f"  ⚠ 窗口未找到（正常，游戏未运行）: {e}")
        
    except Exception as e:
        print(f"  ✗ 屏幕捕获测试失败: {e}")
        return False
    
    # 1.2 YOLO检测器
    print("\n[1.2] 测试YOLO检测器...")
    try:
        from src.detection import SkillDetector
        skill_detector = SkillDetector(model_path="yolo11n.pt")
        
        # 测试检测
        test_frame = np.zeros((640, 640, 3), dtype=np.uint8)
        detections = skill_detector.detect_skills(test_frame)
        print(f"  ✓ YOLO检测器初始化成功")
        print(f"  ✓ 检测结果: {len(detections)} 个目标")
        
        # 获取统计信息
        stats = skill_detector.get_stats()
        print(f"  ✓ 设备: {stats['device']} ({stats['device_name']})")
        print(f"  ✓ 平均推理时间: {stats['avg_inference_time_ms']:.2f}ms")
        
    except Exception as e:
        print(f"  ✗ YOLO检测器测试失败: {e}")
        return False
    
    # 1.3 CD识别器
    print("\n[1.3] 测试CD识别器...")
    try:
        from src.detection import CooldownRecognizer
        cd_recognizer = CooldownRecognizer(use_angle_method=True)
        
        # 测试CD识别
        test_icon = np.zeros((64, 64, 3), dtype=np.uint8)
        progress = cd_recognizer.recognize_cooldown(test_icon)
        print(f"  ✓ CD识别器初始化成功")
        print(f"  ✓ CD识别结果: {progress}")
        
    except Exception as e:
        print(f"  ✗ CD识别器测试失败: {e}")
        return False
    
    # 1.4 Buff层数识别器
    print("\n[1.4] 测试Buff层数识别器...")
    try:
        from src.detection import BuffCountRecognizer
        buff_recognizer = BuffCountRecognizer(ocr_engine="paddleocr")
        
        # 测试Buff识别
        test_icon = np.zeros((64, 64, 3), dtype=np.uint8)
        count = buff_recognizer.recognize_count(test_icon)
        print(f"  ✓ Buff识别器初始化成功")
        print(f"  ✓ Buff识别结果: {count}")
        
        # 获取统计信息
        stats = buff_recognizer.get_stats()
        print(f"  ✓ OCR引擎: {stats['ocr_engine']}")
        print(f"  ✓ 初始化状态: {stats['is_initialized']}")
        
    except Exception as e:
        print(f"  ✗ Buff识别器测试失败: {e}")
        return False
    
    # 1.5 特殊状态检测器
    print("\n[1.5] 测试特殊状态检测器...")
    try:
        from src.detection import SpecialStateDetector
        special_detector = SpecialStateDetector()
        
        # 测试特殊状态检测
        test_icon = np.zeros((64, 64, 3), dtype=np.uint8)
        state = special_detector.detect_special_state(test_icon, "skill_1")
        print(f"  ✓ 特殊状态检测器初始化成功")
        print(f"  ✓ 特殊状态: {state}")
        
    except Exception as e:
        print(f"  ✗ 特殊状态检测器测试失败: {e}")
        return False
    
    return True

def test_state_modules():
    """测试状态管理模块"""
    print_section("2. 状态管理模块测试")
    
    # 2.1 游戏状态管理器
    print("\n[2.1] 测试游戏状态管理器...")
    try:
        from src.state import GameStateManager
        from src.models import Detection, BoundingBox, SkillState, SpecialState
        
        state_manager = GameStateManager(history_duration=10.0)
        
        # 测试更新状态
        test_detection = Detection(
            skill_id="skill_1",
            bbox=BoundingBox(x=100, y=100, width=64, height=64),
            confidence=0.95,
            state=SkillState.READY,
            cooldown_progress=None,
            buff_count=None,
            special_state=SpecialState.NORMAL,
            timestamp=time.time()
        )
        
        state_manager.update_detections([test_detection])
        print(f"  ✓ 游戏状态管理器初始化成功")
        
        # 获取状态
        game_state = state_manager.get_current_state()
        print(f"  ✓ 当前状态: {len(game_state.skills)} 个技能")
        
        # 获取历史
        history = state_manager.get_history(duration=5.0)
        print(f"  ✓ 历史记录: {len(history)} 条")
        
    except Exception as e:
        print(f"  ✗ 游戏状态管理器测试失败: {e}")
        return False
    
    # 2.2 状态跟踪器
    print("\n[2.2] 测试状态跟踪器...")
    try:
        from src.tracking import StateTracker
        from src.detection import ScreenCapture, SkillDetector, CooldownRecognizer
        from src.detection import BuffCountRecognizer, SpecialStateDetector
        
        screen_capture = ScreenCapture()
        skill_detector = SkillDetector(model_path="yolo11n.pt")
        cd_recognizer = CooldownRecognizer()
        buff_recognizer = BuffCountRecognizer(ocr_engine="paddleocr")
        special_detector = SpecialStateDetector()
        state_manager = GameStateManager()
        
        state_tracker = StateTracker(
            screen_capture=screen_capture,
            skill_detector=skill_detector,
            cooldown_recognizer=cd_recognizer,
            buff_count_recognizer=buff_recognizer,
            special_state_detector=special_detector,
            game_state_manager=state_manager,
            target_fps=20.0
        )
        
        print(f"  ✓ 状态跟踪器初始化成功")
        print(f"  ✓ 目标FPS: {state_tracker.target_fps}")
        
        # 测试启动/停止
        state_tracker.start()
        print(f"  ✓ 状态跟踪器启动成功")
        time.sleep(0.5)
        state_tracker.stop()
        print(f"  ✓ 状态跟踪器停止成功")
        
        # 获取统计信息
        stats = state_tracker.get_stats()
        print(f"  ✓ 实际FPS: {stats['actual_fps']:.2f}")
        print(f"  ✓ 处理帧数: {stats['frames_processed']}")
        
    except Exception as e:
        print(f"  ✗ 状态跟踪器测试失败: {e}")
        return False
    
    return True

def test_macro_modules():
    """测试宏引擎模块"""
    print_section("3. 宏引擎模块测试")
    
    # 3.1 输入模拟器
    print("\n[3.1] 测试输入模拟器...")
    try:
        from src.input import InputSimulator
        
        input_sim = InputSimulator(
            enable_randomization=True,
            randomization_variance=0.02
        )
        
        print(f"  ✓ 输入模拟器初始化成功")
        print(f"  ✓ 随机化: {input_sim.enable_randomization}")
        print(f"  ✓ 方差: {input_sim.randomization_variance}s")
        
        # 注意：不实际执行按键，只测试初始化
        
    except Exception as e:
        print(f"  ✗ 输入模拟器测试失败: {e}")
        return False
    
    # 3.2 条件评估器
    print("\n[3.2] 测试条件评估器...")
    try:
        from src.macro import ConditionEvaluator
        from src.state import GameStateManager
        from src.models import Condition, ConditionType
        
        state_manager = GameStateManager()
        evaluator = ConditionEvaluator(state_manager)
        
        # 测试条件评估
        test_condition = Condition(
            type=ConditionType.SKILL_READY,
            skill_id="skill_1",
            operator="==",
            value=True
        )
        
        result = evaluator.evaluate(test_condition)
        print(f"  ✓ 条件评估器初始化成功")
        print(f"  ✓ 条件评估结果: {result}")
        
        # 获取统计信息
        stats = evaluator.get_stats()
        print(f"  ✓ 评估次数: {stats['total_evaluations']}")
        
    except Exception as e:
        print(f"  ✗ 条件评估器测试失败: {e}")
        return False
    
    # 3.3 动作执行器
    print("\n[3.3] 测试动作执行器...")
    try:
        from src.macro import ActionExecutor
        from src.input import InputSimulator
        from src.models import Action, ActionType
        
        input_sim = InputSimulator()
        executor = ActionExecutor(input_sim)
        
        print(f"  ✓ 动作执行器初始化成功")
        
        # 测试启动/停止
        executor.start()
        print(f"  ✓ 动作执行器启动成功")
        executor.stop()
        print(f"  ✓ 动作执行器停止成功")
        
        # 获取统计信息
        stats = executor.get_stats()
        print(f"  ✓ 执行动作数: {stats['actions_executed']}")
        
    except Exception as e:
        print(f"  ✗ 动作执行器测试失败: {e}")
        return False
    
    # 3.4 宏引擎
    print("\n[3.4] 测试宏引擎...")
    try:
        from src.macro import MacroEngine, ConditionEvaluator, ActionExecutor
        from src.state import GameStateManager
        from src.input import InputSimulator
        
        state_manager = GameStateManager()
        input_sim = InputSimulator()
        evaluator = ConditionEvaluator(state_manager)
        executor = ActionExecutor(input_sim)
        
        macro_engine = MacroEngine(
            condition_evaluator=evaluator,
            action_executor=executor,
            game_state_manager=state_manager,
            evaluation_frequency=20.0
        )
        
        print(f"  ✓ 宏引擎初始化成功")
        print(f"  ✓ 评估频率: {macro_engine.evaluation_frequency} Hz")
        
        # 测试启动/停止
        macro_engine.start()
        print(f"  ✓ 宏引擎启动成功")
        time.sleep(0.5)
        macro_engine.stop()
        print(f"  ✓ 宏引擎停止成功")
        
        # 获取统计信息
        stats = macro_engine.get_stats()
        print(f"  ✓ 加载脚本数: {stats['loaded_scripts']}")
        print(f"  ✓ 活跃脚本数: {stats['active_scripts']}")
        
    except Exception as e:
        print(f"  ✗ 宏引擎测试失败: {e}")
        return False
    
    return True

def test_config_modules():
    """测试配置管理模块"""
    print_section("4. 配置管理模块测试")
    
    # 4.1 配置管理器
    print("\n[4.1] 测试配置管理器...")
    try:
        from src.config_manager import ConfigManager
        
        config_manager = ConfigManager(config_dir="config")
        
        print(f"  ✓ 配置管理器初始化成功")
        
        # 获取当前配置
        config = config_manager.get_current_config()
        print(f"  ✓ 当前配置: {config.game_window_title}")
        print(f"  ✓ 捕获FPS: {config.capture_fps}")
        print(f"  ✓ 检测置信度: {config.detection_confidence}")
        
        # 列出配置文件
        configs = config_manager.list_configs()
        print(f"  ✓ 可用配置: {configs}")
        
    except Exception as e:
        print(f"  ✗ 配置管理器测试失败: {e}")
        return False
    
    # 4.2 错误处理器
    print("\n[4.2] 测试错误处理器...")
    try:
        from src.error_handler import get_error_handler
        
        error_handler = get_error_handler()
        
        print(f"  ✓ 错误处理器初始化成功")
        
        # 测试错误记录
        try:
            raise ValueError("测试错误")
        except Exception as e:
            error_handler.handle_error(e, context="测试")
            print(f"  ✓ 错误记录成功")
        
        # 获取统计信息
        stats = error_handler.get_stats()
        print(f"  ✓ 错误总数: {stats['total_errors']}")
        
    except Exception as e:
        print(f"  ✗ 错误处理器测试失败: {e}")
        return False
    
    # 4.3 资源管理器
    print("\n[4.3] 测试资源管理器...")
    try:
        from src.resource_manager import get_resource_manager
        
        resource_manager = get_resource_manager()
        
        print(f"  ✓ 资源管理器初始化成功")
        
        # 测试资源监控
        resource_manager.start_monitoring()
        print(f"  ✓ 资源监控启动成功")
        time.sleep(0.5)
        
        # 获取资源使用情况
        usage = resource_manager.get_resource_usage()
        print(f"  ✓ CPU使用率: {usage['cpu_percent']:.1f}%")
        print(f"  ✓ 内存使用: {usage['memory_mb']:.1f} MB")
        
        resource_manager.stop_monitoring()
        print(f"  ✓ 资源监控停止成功")
        
    except Exception as e:
        print(f"  ✗ 资源管理器测试失败: {e}")
        return False
    
    return True

def test_training_module():
    """测试模型训练模块"""
    print_section("5. 模型训练模块测试")
    
    print("\n[5.1] 测试模型训练器...")
    try:
        from src.training import ModelTrainer
        from src.detection import ScreenCapture
        
        screen_capture = ScreenCapture()
        trainer = ModelTrainer(
            screen_capture=screen_capture,
            data_dir="training_data",
            model_dir="models"
        )
        
        print(f"  ✓ 模型训练器初始化成功")
        print(f"  ✓ 数据目录: {trainer.data_dir}")
        print(f"  ✓ 模型目录: {trainer.model_dir}")
        
        # 获取统计信息
        stats = trainer.get_stats()
        print(f"  ✓ 训练样本数: {stats['total_samples']}")
        print(f"  ✓ 标注样本数: {stats['labeled_samples']}")
        
    except Exception as e:
        print(f"  ✗ 模型训练器测试失败: {e}")
        return False
    
    return True

def test_ui_modules():
    """测试UI模块"""
    print_section("6. UI模块测试")
    
    print("\n[6.1] 测试UI组件初始化...")
    try:
        from PyQt6.QtWidgets import QApplication
        from src.config_manager import ConfigManager
        from src.state import GameStateManager
        from src.tracking import StateTracker
        from src.macro import MacroEngine, ConditionEvaluator, ActionExecutor
        from src.input import InputSimulator
        from src.detection import ScreenCapture, SkillDetector, CooldownRecognizer
        from src.detection import BuffCountRecognizer, SpecialStateDetector
        
        app = QApplication.instance()
        if app is None:
            app = QApplication(sys.argv)
        
        # 初始化依赖组件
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
        
        # 6.1.1 主窗口
        print("\n  [6.1.1] 测试主窗口...")
        from src.ui import MainWindow
        main_window = MainWindow(
            state_tracker=state_tracker,
            macro_engine=macro_engine,
            game_state_manager=state_manager,
            config_manager=config_manager
        )
        print(f"    ✓ 主窗口初始化成功")
        
        # 6.1.2 设置对话框
        print("\n  [6.1.2] 测试设置对话框...")
        from src.ui.settings_dialog import SettingsDialog
        settings_dialog = SettingsDialog(config_manager)
        print(f"    ✓ 设置对话框初始化成功")
        
        # 6.1.3 宏编辑器
        print("\n  [6.1.3] 测试宏编辑器...")
        from src.ui.macro_editor import MacroEditor
        macro_editor = MacroEditor(macro_engine)
        print(f"    ✓ 宏编辑器初始化成功")
        
        # 6.1.4 调试面板
        print("\n  [6.1.4] 测试调试面板...")
        from src.ui.debug_panel import DebugPanel
        debug_panel = DebugPanel(
            condition_evaluator=evaluator,
            action_executor=executor,
            game_state_manager=state_manager
        )
        print(f"    ✓ 调试面板初始化成功")
        
        # 6.1.5 训练窗口
        print("\n  [6.1.5] 测试训练窗口...")
        from src.ui.trainer_window import TrainerWindow
        trainer = ModelTrainer(
            screen_capture=screen_capture,
            data_dir="training_data",
            model_dir="models"
        )
        trainer_window = TrainerWindow(trainer)
        print(f"    ✓ 训练窗口初始化成功")
        
        print(f"\n  ✓ 所有UI组件初始化成功")
        
    except Exception as e:
        print(f"  ✗ UI模块测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("  游戏技能监控宏工具 - 全功能测试")
    print("=" * 60)
    
    results = {}
    
    # 运行所有测试
    results["检测模块"] = test_detection_modules()
    results["状态管理模块"] = test_state_modules()
    results["宏引擎模块"] = test_macro_modules()
    results["配置管理模块"] = test_config_modules()
    results["模型训练模块"] = test_training_module()
    results["UI模块"] = test_ui_modules()
    
    # 打印测试总结
    print_section("测试总结")
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    for module, result in results.items():
        status = "✓ 通过" if result else "✗ 失败"
        print(f"  {module}: {status}")
    
    print(f"\n总计: {passed}/{total} 个模块通过测试")
    
    if passed == total:
        print("\n🎉 所有功能测试通过！")
        return 0
    else:
        print(f"\n⚠ {total - passed} 个模块测试失败")
        return 1

if __name__ == "__main__":
    sys.exit(main())
