"""调试面板 - 宏脚本调试和监控界面"""

import time
from typing import Dict, List, Optional
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
    QTableWidget, QTableWidgetItem, QTextEdit, QPlainTextEdit,
    QPushButton, QLabel, QHeaderView, QSplitter,
    QCheckBox, QSpinBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor

from src.macro import MacroEngine, ConditionEvaluator
from src.state import GameStateManager
from src.models.macro_script import MacroScript
from src.logger import get_logger

logger = get_logger(__name__)


class DebugPanel(QDialog):
    """调试面板
    
    功能：
    - 实时条件评估结果显示（高亮满足的条件）
    - 动作执行日志显示（带时间戳）
    - 单步执行模式
    - 执行统计显示（每分钟动作数、成功率）
    - 游戏状态查看器（查看当前和历史状态）
    """
    
    def __init__(
        self,
        macro_engine: MacroEngine,
        condition_evaluator: ConditionEvaluator,
        game_state_manager: GameStateManager,
        parent=None
    ):
        """初始化调试面板
        
        Args:
            macro_engine: 宏引擎
            condition_evaluator: 条件评估器
            game_state_manager: 游戏状态管理器
            parent: 父窗口
        """
        super().__init__(parent)
        
        self.macro_engine = macro_engine
        self.condition_evaluator = condition_evaluator
        self.game_state_manager = game_state_manager
        
        # 单步执行模式
        self._step_mode = False
        self._step_pending = False
        
        # 执行日志缓冲
        self._action_logs: List[str] = []
        self._max_log_lines = 1000
        
        # 初始化UI
        self._init_ui()
        
        # 启动更新定时器
        self._update_timer = QTimer()
        self._update_timer.timeout.connect(self._update_display)
        self._update_timer.start(100)  # 100ms更新一次
        
        logger.info("DebugPanel initialized")
    
    def _init_ui(self):
        """初始化UI组件"""
        self.setWindowTitle("调试面板")
        self.setGeometry(150, 150, 1400, 900)
        
        # 主布局
        main_layout = QVBoxLayout(self)
        
        # 顶部控制面板
        control_panel = self._create_control_panel()
        main_layout.addWidget(control_panel)
        
        # 中间内容区域（垂直分割）
        splitter = QSplitter(Qt.Orientation.Vertical)
        
        # 上半部分：条件评估和执行统计（水平分割）
        top_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 条件评估面板
        condition_panel = self._create_condition_panel()
        top_splitter.addWidget(condition_panel)
        
        # 执行统计面板
        stats_panel = self._create_stats_panel()
        top_splitter.addWidget(stats_panel)
        
        splitter.addWidget(top_splitter)
        
        # 下半部分：动作日志和游戏状态（水平分割）
        bottom_splitter = QSplitter(Qt.Orientation.Horizontal)
        
        # 动作日志面板
        log_panel = self._create_log_panel()
        bottom_splitter.addWidget(log_panel)
        
        # 游戏状态面板
        state_panel = self._create_state_panel()
        bottom_splitter.addWidget(state_panel)
        
        splitter.addWidget(bottom_splitter)
        
        main_layout.addWidget(splitter)
    
    def _create_control_panel(self) -> QGroupBox:
        """创建控制面板"""
        group = QGroupBox("调试控制")
        layout = QHBoxLayout()
        
        # 单步执行模式
        self.step_mode_checkbox = QCheckBox("单步执行模式")
        self.step_mode_checkbox.stateChanged.connect(self._on_step_mode_changed)
        layout.addWidget(self.step_mode_checkbox)
        
        # 单步执行按钮
        self.step_button = QPushButton("执行下一步")
        self.step_button.clicked.connect(self._on_step_clicked)
        self.step_button.setEnabled(False)
        layout.addWidget(self.step_button)
        
        layout.addStretch()
        
        # 清空日志按钮
        clear_log_button = QPushButton("清空日志")
        clear_log_button.clicked.connect(self._on_clear_log_clicked)
        layout.addWidget(clear_log_button)
        
        # 重置统计按钮
        reset_stats_button = QPushButton("重置统计")
        reset_stats_button.clicked.connect(self._on_reset_stats_clicked)
        layout.addWidget(reset_stats_button)
        
        # 刷新频率设置
        layout.addWidget(QLabel("刷新频率(ms):"))
        self.refresh_spinbox = QSpinBox()
        self.refresh_spinbox.setRange(50, 1000)
        self.refresh_spinbox.setValue(100)
        self.refresh_spinbox.setSingleStep(50)
        self.refresh_spinbox.valueChanged.connect(self._on_refresh_rate_changed)
        layout.addWidget(self.refresh_spinbox)
        
        group.setLayout(layout)
        return group
    
    def _create_condition_panel(self) -> QGroupBox:
        """创建条件评估面板"""
        group = QGroupBox("条件评估结果")
        layout = QVBoxLayout()
        
        # 条件表格
        self.condition_table = QTableWidget()
        self.condition_table.setColumnCount(4)
        self.condition_table.setHorizontalHeaderLabels([
            "脚本名称", "条件描述", "评估结果", "最后评估时间"
        ])
        self.condition_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.condition_table)
        
        group.setLayout(layout)
        return group
    
    def _create_stats_panel(self) -> QGroupBox:
        """创建执行统计面板"""
        group = QGroupBox("执行统计")
        layout = QVBoxLayout()
        
        # 统计表格
        self.stats_table = QTableWidget()
        self.stats_table.setColumnCount(5)
        self.stats_table.setHorizontalHeaderLabels([
            "脚本名称", "总执行次数", "成功次数", "成功率", "每分钟动作数"
        ])
        self.stats_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.stats_table)
        
        # 全局统计
        self.global_stats_label = QLabel("全局统计: 总执行 0 次 | 成功率 0.0% | 平均 0.0 动作/分钟")
        layout.addWidget(self.global_stats_label)
        
        group.setLayout(layout)
        return group
    
    def _create_log_panel(self) -> QGroupBox:
        """创建动作日志面板"""
        group = QGroupBox("动作执行日志")
        layout = QVBoxLayout()
        
        # 日志文本框
        self.log_text = QPlainTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumBlockCount(self._max_log_lines)
        layout.addWidget(self.log_text)
        
        group.setLayout(layout)
        return group
    
    def _create_state_panel(self) -> QGroupBox:
        """创建游戏状态面板"""
        group = QGroupBox("游戏状态")
        layout = QVBoxLayout()
        
        # 当前状态表格
        self.state_table = QTableWidget()
        self.state_table.setColumnCount(5)
        self.state_table.setHorizontalHeaderLabels([
            "技能ID", "状态", "CD进度", "Buff层数", "特殊状态"
        ])
        self.state_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.state_table)
        
        # 历史状态按钮
        history_button = QPushButton("查看历史状态")
        history_button.clicked.connect(self._on_view_history_clicked)
        layout.addWidget(history_button)
        
        group.setLayout(layout)
        return group
    
    def _update_display(self):
        """更新显示"""
        try:
            self._update_condition_table()
            self._update_stats_table()
            self._update_state_table()
        except Exception as e:
            logger.error("Error updating debug panel display: %s", e)
    
    def _update_condition_table(self):
        """更新条件评估表格"""
        scripts = self.macro_engine.get_all_scripts()
        self.condition_table.setRowCount(len(scripts))
        
        for i, script in enumerate(scripts):
            # 脚本名称
            self.condition_table.setItem(i, 0, QTableWidgetItem(script.name))
            
            # 条件描述
            condition_desc = self._format_condition(script.conditions)
            self.condition_table.setItem(i, 1, QTableWidgetItem(condition_desc))
            
            # 评估结果
            try:
                result = self.condition_evaluator.evaluate(script.conditions, script.id)
                result_text = "✓ 满足" if result else "✗ 不满足"
                result_item = QTableWidgetItem(result_text)
                
                # 高亮满足的条件
                if result:
                    result_item.setBackground(QColor(144, 238, 144))  # 浅绿色
                else:
                    result_item.setBackground(QColor(255, 182, 193))  # 浅红色
                
                self.condition_table.setItem(i, 2, result_item)
            except Exception as e:
                error_item = QTableWidgetItem(f"错误: {e}")
                error_item.setBackground(QColor(255, 255, 0))  # 黄色
                self.condition_table.setItem(i, 2, error_item)
            
            # 最后评估时间
            last_eval = time.strftime("%H:%M:%S", time.localtime())
            self.condition_table.setItem(i, 3, QTableWidgetItem(last_eval))
    
    def _update_stats_table(self):
        """更新执行统计表格"""
        all_stats = self.macro_engine.get_execution_stats()
        scripts = self.macro_engine.get_all_scripts()
        
        self.stats_table.setRowCount(len(scripts))
        
        total_executions = 0
        total_successful = 0
        total_actions_per_min = 0.0
        
        for i, script in enumerate(scripts):
            # 脚本名称
            self.stats_table.setItem(i, 0, QTableWidgetItem(script.name))
            
            # 获取统计数据
            stats = all_stats.get(script.id)
            if stats:
                # 总执行次数
                self.stats_table.setItem(i, 1, QTableWidgetItem(str(stats.total_executions)))
                
                # 成功次数
                self.stats_table.setItem(i, 2, QTableWidgetItem(str(stats.successful_executions)))
                
                # 成功率
                success_rate = 0.0
                if stats.total_executions > 0:
                    success_rate = (stats.successful_executions / stats.total_executions) * 100
                self.stats_table.setItem(i, 3, QTableWidgetItem(f"{success_rate:.1f}%"))
                
                # 每分钟动作数
                actions_per_min = self._calculate_actions_per_minute(stats)
                self.stats_table.setItem(i, 4, QTableWidgetItem(f"{actions_per_min:.1f}"))
                
                # 累计全局统计
                total_executions += stats.total_executions
                total_successful += stats.successful_executions
                total_actions_per_min += actions_per_min
            else:
                # 无统计数据
                for col in range(1, 5):
                    self.stats_table.setItem(i, col, QTableWidgetItem("0"))
        
        # 更新全局统计
        global_success_rate = 0.0
        if total_executions > 0:
            global_success_rate = (total_successful / total_executions) * 100
        
        self.global_stats_label.setText(
            f"全局统计: 总执行 {total_executions} 次 | "
            f"成功率 {global_success_rate:.1f}% | "
            f"平均 {total_actions_per_min:.1f} 动作/分钟"
        )
    
    def _update_state_table(self):
        """更新游戏状态表格"""
        skill_ids = self.game_state_manager.get_all_skill_ids()
        self.state_table.setRowCount(len(skill_ids))
        
        for i, skill_id in enumerate(skill_ids):
            skill_info = self.game_state_manager.get_skill_info(skill_id)
            if skill_info:
                self.state_table.setItem(i, 0, QTableWidgetItem(skill_id))
                self.state_table.setItem(i, 1, QTableWidgetItem(skill_info.state.value))
                
                cd_text = f"{skill_info.cooldown_progress:.1%}" if skill_info.cooldown_progress else "N/A"
                self.state_table.setItem(i, 2, QTableWidgetItem(cd_text))
                
                buff_text = str(skill_info.buff_count) if skill_info.buff_count else "N/A"
                self.state_table.setItem(i, 3, QTableWidgetItem(buff_text))
                
                self.state_table.setItem(i, 4, QTableWidgetItem(skill_info.special_state.value))
    
    def _format_condition(self, condition) -> str:
        """格式化条件描述
        
        Args:
            condition: 条件对象
        
        Returns:
            条件描述字符串
        """
        if hasattr(condition, 'type'):
            # 叶子条件
            return f"{condition.type.value}"
        elif hasattr(condition, 'operator'):
            # 复合条件
            return f"{condition.operator.value}(...)"
        else:
            return str(condition)
    
    def _calculate_actions_per_minute(self, stats) -> float:
        """计算每分钟动作数
        
        Args:
            stats: 执行统计对象
        
        Returns:
            每分钟动作数
        """
        if stats.last_execution_time is None:
            return 0.0
        
        # 简化计算：假设最近1分钟的执行频率
        # 实际应该基于时间窗口统计
        if stats.total_executions > 0:
            # 粗略估算：基于平均执行时间
            if stats.avg_execution_time_ms > 0:
                executions_per_second = 1000.0 / stats.avg_execution_time_ms
                return executions_per_second * 60.0
        
        return 0.0
    
    def add_action_log(self, log_message: str):
        """添加动作日志
        
        Args:
            log_message: 日志消息
        """
        timestamp = time.strftime("%H:%M:%S.%f")[:-3]
        formatted_log = f"[{timestamp}] {log_message}"
        
        self._action_logs.append(formatted_log)
        
        # 限制日志行数
        if len(self._action_logs) > self._max_log_lines:
            self._action_logs = self._action_logs[-self._max_log_lines:]
        
        # 更新日志显示
        self.log_text.append(formatted_log)
    
    def _on_step_mode_changed(self, state):
        """单步执行模式切换"""
        self._step_mode = (state == Qt.CheckState.Checked.value)
        self.step_button.setEnabled(self._step_mode)
        
        if self._step_mode:
            logger.info("Step mode enabled")
            self.add_action_log("单步执行模式已启用")
        else:
            logger.info("Step mode disabled")
            self.add_action_log("单步执行模式已禁用")
    
    def _on_step_clicked(self):
        """单步执行按钮点击"""
        self._step_pending = True
        self.add_action_log("执行下一步...")
        logger.debug("Step execution triggered")
    
    def _on_clear_log_clicked(self):
        """清空日志按钮点击"""
        self.log_text.clear()
        self._action_logs.clear()
        logger.info("Action logs cleared")
    
    def _on_reset_stats_clicked(self):
        """重置统计按钮点击"""
        self.macro_engine.reset_stats()
        self.add_action_log("执行统计已重置")
        logger.info("Execution stats reset")
    
    def _on_refresh_rate_changed(self, value):
        """刷新频率改变"""
        self._update_timer.setInterval(value)
        logger.info("Refresh rate changed to %d ms", value)
    
    def _on_view_history_clicked(self):
        """查看历史状态按钮点击"""
        # TODO: 实现历史状态查看对话框
        history = self.game_state_manager.get_history(duration_seconds=10)
        self.add_action_log(f"历史状态: 过去10秒有 {len(history)} 条记录")
        logger.info("View history clicked, %d records", len(history))
    
    def is_step_mode_enabled(self) -> bool:
        """检查是否启用单步执行模式"""
        return self._step_mode
    
    def is_step_pending(self) -> bool:
        """检查是否有待执行的单步"""
        return self._step_pending
    
    def clear_step_pending(self):
        """清除待执行的单步标志"""
        self._step_pending = False
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        self._update_timer.stop()
        event.accept()
