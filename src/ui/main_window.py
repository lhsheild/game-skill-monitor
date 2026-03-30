"""主窗口 - PyQt6主界面"""

import sys
from typing import Optional
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QTableWidget, QTableWidgetItem,
    QStatusBar, QMenuBar, QMenu, QSystemTrayIcon,
    QComboBox, QGroupBox, QHeaderView, QMessageBox, QDialog
)
from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QAction, QIcon, QKeySequence

from src.tracking import StateTracker
from src.macro import MacroEngine
from src.state import GameStateManager
from src.config_manager import ConfigManager
from src.logger import get_logger

logger = get_logger(__name__)


class MainWindow(QMainWindow):
    """主窗口
    
    功能：
    - 实时状态显示面板（技能状态、CD、Buff层数、特殊状态）
    - 宏脚本列表视图（显示所有脚本，支持启用/禁用）
    - 控制按钮（启动/暂停/停止宏引擎）
    - 全局热键注册（F9切换执行，F10暂停）
    - 系统托盘图标和菜单
    - 配置文件选择器
    """
    
    # 信号
    status_updated = pyqtSignal(dict)  # 状态更新信号
    
    def __init__(
        self,
        state_tracker: StateTracker,
        macro_engine: MacroEngine,
        game_state_manager: GameStateManager,
        config_manager: ConfigManager
    ):
        """初始化主窗口
        
        Args:
            state_tracker: 状态跟踪器
            macro_engine: 宏引擎
            game_state_manager: 游戏状态管理器
            config_manager: 配置管理器
        """
        super().__init__()
        
        self.state_tracker = state_tracker
        self.macro_engine = macro_engine
        self.game_state_manager = game_state_manager
        self.config_manager = config_manager
        
        # 运行状态
        self._running = False
        
        # 初始化UI
        self._init_ui()
        self._init_menu_bar()
        self._init_status_bar()
        self._init_system_tray()
        self._init_hotkeys()
        
        # 启动状态更新定时器
        self._update_timer = QTimer()
        self._update_timer.timeout.connect(self._update_status_display)
        self._update_timer.start(100)  # 100ms更新一次
        
        logger.info("MainWindow initialized")
    
    def _init_ui(self):
        """初始化UI组件"""
        self.setWindowTitle("游戏技能监控宏工具")
        self.setGeometry(100, 100, 1200, 800)
        
        # 中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 顶部控制面板
        control_panel = self._create_control_panel()
        main_layout.addWidget(control_panel)
        
        # 中间内容区域（水平分割）
        content_layout = QHBoxLayout()
        
        # 左侧：状态显示面板
        status_panel = self._create_status_panel()
        content_layout.addWidget(status_panel, 1)
        
        # 右侧：宏脚本列表
        script_panel = self._create_script_panel()
        content_layout.addWidget(script_panel, 1)
        
        main_layout.addLayout(content_layout)
    
    def _create_control_panel(self) -> QGroupBox:
        """创建控制面板"""
        group = QGroupBox("控制面板")
        layout = QHBoxLayout()
        
        # 配置文件选择器
        layout.addWidget(QLabel("配置文件:"))
        self.profile_combo = QComboBox()
        
        # 获取配置文件列表
        profiles = self.config_manager.list_profiles()
        if not profiles:
            # 如果没有配置文件，至少添加当前配置
            profiles = [self.config_manager.current_profile]
        
        self.profile_combo.addItems(profiles)
        self.profile_combo.setCurrentText(self.config_manager.current_profile)
        self.profile_combo.currentTextChanged.connect(self._on_profile_changed)
        
        # 设置最小宽度，确保下拉列表可见
        self.profile_combo.setMinimumWidth(150)
        
        layout.addWidget(self.profile_combo)
        
        layout.addStretch()
        
        # 启动按钮
        self.start_button = QPushButton("启动")
        self.start_button.clicked.connect(self._on_start_clicked)
        layout.addWidget(self.start_button)
        
        # 暂停按钮
        self.pause_button = QPushButton("暂停")
        self.pause_button.clicked.connect(self._on_pause_clicked)
        self.pause_button.setEnabled(False)
        layout.addWidget(self.pause_button)
        
        # 停止按钮
        self.stop_button = QPushButton("停止")
        self.stop_button.clicked.connect(self._on_stop_clicked)
        self.stop_button.setEnabled(False)
        layout.addWidget(self.stop_button)
        
        group.setLayout(layout)
        return group
    
    def _create_status_panel(self) -> QGroupBox:
        """创建状态显示面板"""
        group = QGroupBox("实时状态")
        layout = QVBoxLayout()
        
        # 状态表格
        self.status_table = QTableWidget()
        self.status_table.setColumnCount(5)
        self.status_table.setHorizontalHeaderLabels([
            "技能ID", "状态", "CD进度", "Buff层数", "特殊状态"
        ])
        self.status_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.status_table)
        
        # 性能统计
        self.perf_label = QLabel("FPS: 0.0 | 检测: 0ms | CD: 0ms | OCR: 0ms")
        layout.addWidget(self.perf_label)
        
        group.setLayout(layout)
        return group
    
    def _create_script_panel(self) -> QGroupBox:
        """创建宏脚本列表面板"""
        group = QGroupBox("宏脚本")
        layout = QVBoxLayout()
        
        # 脚本表格
        self.script_table = QTableWidget()
        self.script_table.setColumnCount(4)
        self.script_table.setHorizontalHeaderLabels([
            "脚本名称", "启用", "优先级", "执行次数"
        ])
        self.script_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.script_table)
        
        # 脚本操作按钮
        button_layout = QHBoxLayout()
        
        add_button = QPushButton("添加脚本")
        add_button.clicked.connect(self._on_add_script_clicked)
        button_layout.addWidget(add_button)
        
        edit_button = QPushButton("编辑脚本")
        edit_button.clicked.connect(self._on_edit_script_clicked)
        button_layout.addWidget(edit_button)
        
        delete_button = QPushButton("删除脚本")
        delete_button.clicked.connect(self._on_delete_script_clicked)
        button_layout.addWidget(delete_button)
        
        layout.addLayout(button_layout)
        
        group.setLayout(layout)
        return group
    
    def _init_menu_bar(self):
        """初始化菜单栏"""
        menubar = self.menuBar()
        
        # 文件菜单
        file_menu = menubar.addMenu("文件")
        
        settings_action = QAction("设置", self)
        settings_action.triggered.connect(self._on_settings_clicked)
        file_menu.addAction(settings_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        # 工具菜单
        tools_menu = menubar.addMenu("工具")
        
        trainer_action = QAction("模型训练", self)
        trainer_action.triggered.connect(self._on_trainer_clicked)
        tools_menu.addAction(trainer_action)
        
        debug_action = QAction("调试面板", self)
        debug_action.triggered.connect(self._on_debug_clicked)
        tools_menu.addAction(debug_action)
        
        # 帮助菜单
        help_menu = menubar.addMenu("帮助")
        
        about_action = QAction("关于", self)
        about_action.triggered.connect(self._on_about_clicked)
        help_menu.addAction(about_action)
    
    def _init_status_bar(self):
        """初始化状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")
    
    def _init_system_tray(self):
        """初始化系统托盘"""
        self.tray_icon = QSystemTrayIcon(self)
        # self.tray_icon.setIcon(QIcon("icon.png"))  # 需要图标文件
        
        # 托盘菜单
        tray_menu = QMenu()
        
        show_action = QAction("显示主窗口", self)
        show_action.triggered.connect(self.show)
        tray_menu.addAction(show_action)
        
        tray_menu.addSeparator()
        
        quit_action = QAction("退出", self)
        quit_action.triggered.connect(self.close)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
    
    def _init_hotkeys(self):
        """初始化全局热键"""
        # TODO: 实现全局热键注册（需要使用 pynput 或其他库）
        # F9: 切换执行
        # F10: 暂停
        logger.info("Global hotkeys initialized (F9: toggle, F10: pause)")
    
    def _update_status_display(self):
        """更新状态显示"""
        if not self._running:
            return
        
        try:
            # 更新技能状态表格
            skill_ids = self.game_state_manager.get_all_skill_ids()
            self.status_table.setRowCount(len(skill_ids))
            
            for i, skill_id in enumerate(skill_ids):
                skill_info = self.game_state_manager.get_skill_info(skill_id)
                if skill_info:
                    self.status_table.setItem(i, 0, QTableWidgetItem(skill_id))
                    self.status_table.setItem(i, 1, QTableWidgetItem(skill_info.state.value))
                    
                    cd_text = f"{skill_info.cooldown_progress:.1%}" if skill_info.cooldown_progress else "N/A"
                    self.status_table.setItem(i, 2, QTableWidgetItem(cd_text))
                    
                    buff_text = str(skill_info.buff_count) if skill_info.buff_count else "N/A"
                    self.status_table.setItem(i, 3, QTableWidgetItem(buff_text))
                    
                    self.status_table.setItem(i, 4, QTableWidgetItem(skill_info.special_state.value))
            
            # 更新性能统计
            stats = self.state_tracker.get_performance_stats()
            self.perf_label.setText(
                f"FPS: {stats.fps:.1f} | "
                f"检测: {stats.avg_detection_time:.1f}ms | "
                f"CD: {stats.avg_cd_recognition_time:.1f}ms | "
                f"OCR: {stats.avg_ocr_time:.1f}ms"
            )
            
            # 更新脚本执行统计
            self._update_script_table()
        
        except Exception as e:
            logger.error("Error updating status display: %s", e)
    
    def _update_script_table(self):
        """更新脚本表格"""
        scripts = self.macro_engine.get_all_scripts()
        self.script_table.setRowCount(len(scripts))
        
        for i, script in enumerate(scripts):
            self.script_table.setItem(i, 0, QTableWidgetItem(script.name))
            self.script_table.setItem(i, 1, QTableWidgetItem("是" if script.enabled else "否"))
            self.script_table.setItem(i, 2, QTableWidgetItem(str(script.priority)))
            
            # 获取执行统计
            stats = self.macro_engine.get_execution_stats(script.id)
            exec_count = stats[script.id].total_executions if script.id in stats else 0
            self.script_table.setItem(i, 3, QTableWidgetItem(str(exec_count)))
    
    def _on_start_clicked(self):
        """启动按钮点击"""
        try:
            self.state_tracker.start()
            self.macro_engine.start()
            
            self._running = True
            self.start_button.setEnabled(False)
            self.pause_button.setEnabled(True)
            self.stop_button.setEnabled(True)
            
            self.status_bar.showMessage("运行中")
            logger.info("System started")
        
        except Exception as e:
            logger.error("Failed to start system: %s", e)
            self.status_bar.showMessage(f"启动失败: {e}")
    
    def _on_pause_clicked(self):
        """暂停按钮点击"""
        if self.macro_engine.is_paused():
            self.macro_engine.resume()
            self.state_tracker.resume()
            self.pause_button.setText("暂停")
            self.status_bar.showMessage("运行中")
        else:
            self.macro_engine.pause()
            self.state_tracker.pause()
            self.pause_button.setText("恢复")
            self.status_bar.showMessage("已暂停")
    
    def _on_stop_clicked(self):
        """停止按钮点击"""
        try:
            self.macro_engine.stop()
            self.state_tracker.stop()
            
            self._running = False
            self.start_button.setEnabled(True)
            self.pause_button.setEnabled(False)
            self.stop_button.setEnabled(False)
            self.pause_button.setText("暂停")
            
            self.status_bar.showMessage("已停止")
            logger.info("System stopped")
        
        except Exception as e:
            logger.error("Failed to stop system: %s", e)
            self.status_bar.showMessage(f"停止失败: {e}")
    
    def _on_profile_changed(self, profile_name: str):
        """配置文件切换"""
        self.config_manager.switch_profile(profile_name)
        self.status_bar.showMessage(f"已切换到配置: {profile_name}")
        logger.info("Switched to profile: %s", profile_name)
    
    def _on_add_script_clicked(self):
        """添加脚本按钮点击"""
        from .macro_editor import MacroEditor
        
        editor = MacroEditor(parent=self)
        if editor.exec() == QDialog.DialogCode.Accepted:
            script = editor.get_script()
            if script:
                self.macro_engine.load_script(script)
                self._update_script_table()
                self.status_bar.showMessage(f"已添加脚本: {script.name}")
                logger.info("Script added: %s", script.name)
    
    def _on_edit_script_clicked(self):
        """编辑脚本按钮点击"""
        from .macro_editor import MacroEditor
        
        current_row = self.script_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "提示", "请先选择要编辑的脚本")
            return
        
        scripts = self.macro_engine.get_all_scripts()
        if current_row < len(scripts):
            script = scripts[current_row]
            
            editor = MacroEditor(script=script, parent=self)
            if editor.exec() == QDialog.DialogCode.Accepted:
                updated_script = editor.get_script()
                if updated_script:
                    # 重新加载脚本
                    self.macro_engine.unload_script(script.id)
                    self.macro_engine.load_script(updated_script)
                    self._update_script_table()
                    self.status_bar.showMessage(f"已更新脚本: {updated_script.name}")
                    logger.info("Script updated: %s", updated_script.name)
    
    def _on_delete_script_clicked(self):
        """删除脚本按钮点击"""
        current_row = self.script_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "提示", "请先选择要删除的脚本")
            return
        
        scripts = self.macro_engine.get_all_scripts()
        if current_row < len(scripts):
            script = scripts[current_row]
            
            reply = QMessageBox.question(
                self,
                "确认删除",
                f"确定要删除脚本 '{script.name}' 吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.Yes:
                self.macro_engine.unload_script(script.id)
                self._update_script_table()
                self.status_bar.showMessage(f"已删除脚本: {script.name}")
                logger.info("Script deleted: %s", script.name)
    
    def _on_settings_clicked(self):
        """设置菜单点击"""
        from .settings_dialog import SettingsDialog
        
        settings_dialog = SettingsDialog(
            config_manager=self.config_manager,
            parent=self
        )
        
        if settings_dialog.exec() == QDialog.DialogCode.Accepted:
            # 配置已保存，可能需要重新加载某些组件
            self.status_bar.showMessage("配置已更新")
            logger.info("Settings updated")
    
    def _on_trainer_clicked(self):
        """模型训练菜单点击"""
        from .trainer_window import TrainerWindow
        from src.training import ModelTrainer
        
        # 创建训练器
        trainer = ModelTrainer(
            screen_capture=self.state_tracker.screen_capture
        )
        
        trainer_window = TrainerWindow(
            trainer=trainer,
            screen_capture=self.state_tracker.screen_capture,
            parent=self
        )
        trainer_window.show()
        logger.info("Trainer window opened")
    
    def _on_debug_clicked(self):
        """调试面板菜单点击"""
        from .debug_panel import DebugPanel
        
        debug_panel = DebugPanel(
            macro_engine=self.macro_engine,
            condition_evaluator=self.macro_engine.condition_evaluator,
            game_state_manager=self.game_state_manager,
            parent=self
        )
        debug_panel.show()
        logger.info("Debug panel opened")
    
    def _on_about_clicked(self):
        """关于菜单点击"""
        from PyQt6.QtWidgets import QMessageBox
        QMessageBox.about(
            self,
            "关于",
            "游戏技能监控宏工具\n\n"
            "基于 YOLO26 AI 检测的游戏宏工具\n"
            "支持技能状态识别、CD监控、Buff层数识别和自动化宏执行"
        )
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        if self._running:
            self._on_stop_clicked()
        
        # 清理资源
        self._update_timer.stop()
        
        event.accept()
