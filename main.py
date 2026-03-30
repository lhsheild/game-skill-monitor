"""游戏技能监控宏工具 - 主程序入口"""

import sys
import argparse
import signal
from pathlib import Path

from PyQt6.QtWidgets import QApplication, QSplashScreen, QMessageBox
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap

from src.detection import (
    ScreenCapture,
    SkillDetector,
    CooldownRecognizer,
    BuffCountRecognizer,
    SpecialStateDetector
)
from src.state import GameStateManager
from src.tracking import StateTracker
from src.macro import ConditionEvaluator, ActionExecutor, MacroEngine
from src.input import InputSimulator
from src.config_manager import ConfigManager
from src.error_handler import get_error_handler
from src.resource_manager import get_resource_manager
from src.training import ModelTrainer
from src.ui import MainWindow
from src.ui.splash_screen import SplashScreen
from src.logger import get_logger

logger = get_logger(__name__)

# 全局组件引用（用于信号处理）
_components = None


def signal_handler(signum, frame):
    """信号处理器（用于优雅关闭）"""
    global _components
    logger.info("Received signal %d, initiating graceful shutdown...", signum)
    
    if _components:
        try:
            _components["resource_manager"].cleanup()
        except Exception as e:
            logger.error("Error during cleanup: %s", e)
    
    sys.exit(0)


def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="游戏技能监控宏工具 - 基于YOLO26的AI游戏宏"
    )
    
    parser.add_argument(
        "--config-dir",
        type=str,
        default="config",
        help="配置文件目录 (默认: config)"
    )
    
    parser.add_argument(
        "--model-path",
        type=str,
        default="models/yolo11n.pt",
        help="YOLO模型路径 (默认: models/yolo11n.pt)"
    )
    
    parser.add_argument(
        "--window-title",
        type=str,
        default="诛仙世界",
        help="游戏窗口标题 (默认: 诛仙世界)"
    )
    
    parser.add_argument(
        "--no-gui",
        action="store_true",
        help="无GUI模式（仅后端运行）"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="启用调试模式"
    )
    
    return parser.parse_args()


def initialize_components(args, progress_callback=None):
    """初始化所有组件
    
    Args:
        args: 命令行参数
        progress_callback: 进度回调函数 callback(step, total, message)
    
    Returns:
        组件字典
    """
    logger.info("Initializing components...")
    
    total_steps = 15
    current_step = 0
    
    def update_progress(message):
        nonlocal current_step
        current_step += 1
        logger.info("[%d/%d] %s", current_step, total_steps, message)
        if progress_callback:
            progress_callback(current_step, total_steps, message)
    
    # 1. 配置管理器
    update_progress("Loading configuration...")
    config_manager = ConfigManager(config_dir=args.config_dir)
    config = config_manager.get_current_config()
    
    # 2. 错误处理器
    update_progress("Initializing error handler...")
    error_handler = get_error_handler()
    
    # 3. 资源管理器
    update_progress("Starting resource monitor...")
    resource_manager = get_resource_manager()
    resource_manager.start_monitoring()
    
    # 4. 屏幕捕获
    update_progress("Initializing screen capture...")
    screen_capture = ScreenCapture()
    
    # 尝试查找游戏窗口
    try:
        screen_capture.find_game_window(args.window_title)
        logger.info("Game window found: %s", args.window_title)
    except Exception as e:
        logger.warning("Game window not found: %s", e)
        logger.info("You can set capture region manually later")
    
    # 5. AI检测器
    update_progress("Loading YOLO model...")
    try:
        skill_detector = SkillDetector(model_path=args.model_path)
    except Exception as e:
        logger.error("Failed to load YOLO model: %s", e)
        logger.warning("Using default model path, you may need to train a model first")
        skill_detector = SkillDetector(model_path="yolo11n.pt")
    
    # 6. CD识别器
    update_progress("Initializing CD recognizer...")
    cooldown_recognizer = CooldownRecognizer(use_angle_method=True)
    
    # 7. Buff层数识别器
    update_progress("Initializing OCR engine...")
    buff_count_recognizer = BuffCountRecognizer(ocr_engine="paddleocr")
    
    # 8. 特殊状态检测器
    update_progress("Initializing special state detector...")
    special_state_detector = SpecialStateDetector()
    
    # 9. 游戏状态管理器
    update_progress("Initializing game state manager...")
    game_state_manager = GameStateManager(history_duration=10.0)
    
    # 10. 状态跟踪器
    update_progress("Initializing state tracker...")
    state_tracker = StateTracker(
        screen_capture=screen_capture,
        skill_detector=skill_detector,
        cooldown_recognizer=cooldown_recognizer,
        buff_count_recognizer=buff_count_recognizer,
        special_state_detector=special_state_detector,
        game_state_manager=game_state_manager,
        target_fps=20.0
    )
    
    # 11. 输入模拟器
    update_progress("Initializing input simulator...")
    input_simulator = InputSimulator(
        enable_randomization=True,
        randomization_variance=0.02
    )
    
    # 12. 条件评估器
    update_progress("Initializing condition evaluator...")
    condition_evaluator = ConditionEvaluator(game_state_manager)
    
    # 13. 动作执行器
    update_progress("Initializing action executor...")
    action_executor = ActionExecutor(input_simulator)
    
    # 14. 宏引擎
    update_progress("Initializing macro engine...")
    macro_engine = MacroEngine(
        condition_evaluator=condition_evaluator,
        action_executor=action_executor,
        game_state_manager=game_state_manager,
        evaluation_frequency=20.0
    )
    
    # 15. 模型训练器
    update_progress("Initializing model trainer...")
    model_trainer = ModelTrainer(
        screen_capture=screen_capture,
        data_dir="training_data",
        model_dir="models"
    )
    
    # 注册资源清理回调
    resource_manager.register_cleanup_callback(lambda: state_tracker.stop())
    resource_manager.register_cleanup_callback(lambda: macro_engine.stop())
    resource_manager.register_cleanup_callback(lambda: action_executor.stop())
    resource_manager.register_cleanup_callback(lambda: resource_manager.stop_monitoring())
    
    logger.info("All components initialized successfully")
    
    return {
        "config_manager": config_manager,
        "error_handler": error_handler,
        "resource_manager": resource_manager,
        "screen_capture": screen_capture,
        "skill_detector": skill_detector,
        "cooldown_recognizer": cooldown_recognizer,
        "buff_count_recognizer": buff_count_recognizer,
        "special_state_detector": special_state_detector,
        "game_state_manager": game_state_manager,
        "state_tracker": state_tracker,
        "input_simulator": input_simulator,
        "condition_evaluator": condition_evaluator,
        "action_executor": action_executor,
        "macro_engine": macro_engine,
        "model_trainer": model_trainer,
    }


def run_gui_mode(components, splash=None):
    """运行GUI模式
    
    Args:
        components: 组件字典
        splash: 启动画面（可选）
    """
    logger.info("Starting GUI mode...")
    
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv)
        app.setApplicationName("游戏技能监控宏工具")
        app.setOrganizationName("GameMacro")
        app.setApplicationVersion("1.0.0")
    
    # 设置应用样式
    app.setStyle("Fusion")
    
    try:
        # 创建主窗口
        main_window = MainWindow(
            state_tracker=components["state_tracker"],
            macro_engine=components["macro_engine"],
            game_state_manager=components["game_state_manager"],
            config_manager=components["config_manager"]
        )
        
        # 关闭启动画面
        if splash:
            splash.finish(main_window)
        
        main_window.show()
        
        logger.info("Main window displayed")
        
        # 运行应用
        exit_code = app.exec()
        
        # 清理资源
        logger.info("Application closing, cleaning up resources...")
        components["resource_manager"].cleanup()
        
        logger.info("Application closed successfully")
        sys.exit(exit_code)
    
    except Exception as e:
        logger.error("Error in GUI mode: %s", e, exc_info=True)
        QMessageBox.critical(
            None,
            "启动错误",
            f"启动GUI时发生错误:\n{str(e)}\n\n请查看日志文件获取详细信息。"
        )
        components["resource_manager"].cleanup()
        sys.exit(1)


def run_no_gui_mode(components):
    """运行无GUI模式（仅后端）
    
    Args:
        components: 组件字典
    """
    logger.info("Starting no-GUI mode...")
    
    try:
        # 启动状态跟踪器
        components["state_tracker"].start()
        
        # 启动宏引擎
        components["macro_engine"].start()
        
        logger.info("System running in background. Press Ctrl+C to stop.")
        
        # 保持运行
        import time
        while True:
            time.sleep(1)
    
    except KeyboardInterrupt:
        logger.info("Received interrupt signal, stopping...")
    
    finally:
        # 清理资源
        logger.info("Cleaning up resources...")
        components["resource_manager"].cleanup()


def main():
    """主函数"""
    global _components
    
    # 注册信号处理器（用于优雅关闭）
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 解析命令行参数
    args = parse_arguments()
    
    # 设置日志级别
    if args.debug:
        import logging
        logging.getLogger().setLevel(logging.DEBUG)
        logger.info("Debug mode enabled")
    
    # 打印启动信息
    logger.info("=" * 60)
    logger.info("游戏技能监控宏工具 v1.0.0")
    logger.info("基于 YOLO26 AI 检测的游戏宏工具")
    logger.info("=" * 60)
    logger.info("Config directory: %s", args.config_dir)
    logger.info("Model path: %s", args.model_path)
    logger.info("Window title: %s", args.window_title)
    logger.info("GUI mode: %s", "No" if args.no_gui else "Yes")
    logger.info("=" * 60)
    
    try:
        # GUI模式：显示启动画面
        if not args.no_gui:
            app = QApplication(sys.argv)
            app.setApplicationName("游戏技能监控宏工具")
            app.setOrganizationName("GameMacro")
            app.setApplicationVersion("1.0.0")
            app.setStyle("Fusion")
            
            splash = SplashScreen()
            splash.show()
            app.processEvents()
            
            # 初始化组件（带进度回调）
            def progress_callback(step, total, message):
                splash.show_progress(step, total, message)
                app.processEvents()
            
            _components = initialize_components(args, progress_callback)
            
            # 运行GUI（会在创建主窗口后关闭启动画面）
            run_gui_mode(_components, splash)
        else:
            # 无GUI模式：直接初始化
            _components = initialize_components(args)
            run_no_gui_mode(_components)
    
    except KeyboardInterrupt:
        logger.info("Received keyboard interrupt")
        if _components:
            _components["resource_manager"].cleanup()
        sys.exit(0)
    
    except Exception as e:
        logger.error("Fatal error: %s", e, exc_info=True)
        if _components:
            try:
                _components["resource_manager"].cleanup()
            except:
                pass
        sys.exit(1)


if __name__ == "__main__":
    main()
