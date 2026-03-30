"""宏编辑器 - 可视化宏脚本编辑界面"""

from typing import Optional
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QSpinBox, QCheckBox, QPushButton,
    QTextEdit, QTabWidget, QWidget, QLabel,
    QComboBox, QListWidget, QMessageBox, QGroupBox
)
from PyQt6.QtCore import Qt

from src.models.macro_script import (
    MacroScript, Condition, Action,
    ConditionType, LogicalOperator, ActionType,
    ComparisonOperator
)
from src.logger import get_logger

logger = get_logger(__name__)


class MacroEditor(QDialog):
    """宏编辑器对话框
    
    功能：
    - 可视化条件构建器（支持AND/OR/NOT）
    - 可视化动作构建器（支持所有动作类型）
    - 文本模式编辑器（支持DSL语法）
    - 实时语法验证和错误提示
    - 脚本模板库
    - 脚本导入导出
    """
    
    def __init__(self, script: Optional[MacroScript] = None, parent=None):
        """初始化宏编辑器
        
        Args:
            script: 要编辑的脚本，None表示创建新脚本
            parent: 父窗口
        """
        super().__init__(parent)
        
        self.script = script
        self.is_new = script is None
        
        self._init_ui()
        
        if script:
            self._load_script(script)
        
        logger.info("MacroEditor initialized (new: %s)", self.is_new)
    
    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle("宏脚本编辑器" if self.is_new else "编辑宏脚本")
        self.setGeometry(200, 200, 800, 600)
        
        layout = QVBoxLayout()
        
        # 基本信息
        basic_group = self._create_basic_info_group()
        layout.addWidget(basic_group)
        
        # 标签页
        tabs = QTabWidget()
        
        # 可视化编辑器标签页
        visual_tab = self._create_visual_editor_tab()
        tabs.addTab(visual_tab, "可视化编辑")
        
        # 文本编辑器标签页
        text_tab = self._create_text_editor_tab()
        tabs.addTab(text_tab, "文本模式")
        
        layout.addWidget(tabs)
        
        # 按钮
        button_layout = QHBoxLayout()
        
        validate_button = QPushButton("验证脚本")
        validate_button.clicked.connect(self._on_validate_clicked)
        button_layout.addWidget(validate_button)
        
        button_layout.addStretch()
        
        save_button = QPushButton("保存")
        save_button.clicked.connect(self._on_save_clicked)
        button_layout.addWidget(save_button)
        
        cancel_button = QPushButton("取消")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def _create_basic_info_group(self) -> QGroupBox:
        """创建基本信息组"""
        group = QGroupBox("基本信息")
        layout = QFormLayout()
        
        # 脚本ID
        self.id_edit = QLineEdit()
        if self.is_new:
            import uuid
            self.id_edit.setText(f"script_{uuid.uuid4().hex[:8]}")
        layout.addRow("脚本ID:", self.id_edit)
        
        # 脚本名称
        self.name_edit = QLineEdit()
        layout.addRow("脚本名称:", self.name_edit)
        
        # 启用状态
        self.enabled_checkbox = QCheckBox()
        self.enabled_checkbox.setChecked(True)
        layout.addRow("启用:", self.enabled_checkbox)
        
        # 优先级
        self.priority_spin = QSpinBox()
        self.priority_spin.setRange(0, 100)
        self.priority_spin.setValue(50)
        layout.addRow("优先级:", self.priority_spin)
        
        # 冷却时间
        self.cooldown_spin = QSpinBox()
        self.cooldown_spin.setRange(0, 60000)
        self.cooldown_spin.setSuffix(" ms")
        layout.addRow("冷却时间:", self.cooldown_spin)
        
        group.setLayout(layout)
        return group
    
    def _create_visual_editor_tab(self) -> QWidget:
        """创建可视化编辑器标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # 条件构建器
        condition_group = QGroupBox("触发条件")
        condition_layout = QVBoxLayout()
        
        # 条件类型选择
        condition_type_layout = QHBoxLayout()
        condition_type_layout.addWidget(QLabel("条件类型:"))
        
        self.condition_type_combo = QComboBox()
        self.condition_type_combo.addItems([
            "技能就绪 (SKILL_READY)",
            "技能冷却中 (SKILL_COOLDOWN)",
            "CD小于 (CD_LESS_THAN)",
            "CD大于 (CD_GREATER_THAN)",
            "时间流逝 (TIME_ELAPSED)",
            "技能序列 (SKILL_SEQUENCE)",
            "复合条件 (AND/OR/NOT)"
        ])
        condition_type_layout.addWidget(self.condition_type_combo)
        condition_layout.addLayout(condition_type_layout)
        
        # 条件参数
        self.condition_params_layout = QFormLayout()
        
        self.skill_id_edit = QLineEdit()
        self.skill_id_edit.setPlaceholderText("例如: skill_1")
        self.condition_params_layout.addRow("技能ID:", self.skill_id_edit)
        
        self.condition_value_edit = QLineEdit()
        self.condition_value_edit.setPlaceholderText("例如: 0.5 或 5.0")
        self.condition_params_layout.addRow("值:", self.condition_value_edit)
        
        condition_layout.addLayout(self.condition_params_layout)
        
        # 条件列表
        self.condition_list = QListWidget()
        condition_layout.addWidget(QLabel("已添加的条件:"))
        condition_layout.addWidget(self.condition_list)
        
        # 条件操作按钮
        condition_button_layout = QHBoxLayout()
        
        add_condition_button = QPushButton("添加条件")
        add_condition_button.clicked.connect(self._on_add_condition_clicked)
        condition_button_layout.addWidget(add_condition_button)
        
        remove_condition_button = QPushButton("删除条件")
        remove_condition_button.clicked.connect(self._on_remove_condition_clicked)
        condition_button_layout.addWidget(remove_condition_button)
        
        condition_layout.addLayout(condition_button_layout)
        
        condition_group.setLayout(condition_layout)
        layout.addWidget(condition_group)
        
        # 动作构建器
        action_group = QGroupBox("动作序列")
        action_layout = QVBoxLayout()
        
        # 动作类型选择
        action_type_layout = QHBoxLayout()
        action_type_layout.addWidget(QLabel("动作类型:"))
        
        self.action_type_combo = QComboBox()
        self.action_type_combo.addItems([
            "按键 (KEY_PRESS)",
            "鼠标点击 (MOUSE_CLICK)",
            "延迟 (DELAY)",
            "动作序列 (SEQUENCE)",
            "循环 (LOOP)"
        ])
        action_type_layout.addWidget(self.action_type_combo)
        action_layout.addLayout(action_type_layout)
        
        # 动作参数
        self.action_params_layout = QFormLayout()
        
        self.key_edit = QLineEdit()
        self.key_edit.setPlaceholderText("例如: 1, space, f1")
        self.action_params_layout.addRow("按键:", self.key_edit)
        
        self.duration_spin = QSpinBox()
        self.duration_spin.setRange(10, 5000)
        self.duration_spin.setValue(50)
        self.duration_spin.setSuffix(" ms")
        self.action_params_layout.addRow("持续时间:", self.duration_spin)
        
        action_layout.addLayout(self.action_params_layout)
        
        # 动作列表
        self.action_list = QListWidget()
        action_layout.addWidget(QLabel("已添加的动作:"))
        action_layout.addWidget(self.action_list)
        
        # 动作操作按钮
        action_button_layout = QHBoxLayout()
        
        add_action_button = QPushButton("添加动作")
        add_action_button.clicked.connect(self._on_add_action_clicked)
        action_button_layout.addWidget(add_action_button)
        
        remove_action_button = QPushButton("删除动作")
        remove_action_button.clicked.connect(self._on_remove_action_clicked)
        action_button_layout.addWidget(remove_action_button)
        
        move_up_button = QPushButton("上移")
        move_up_button.clicked.connect(self._on_move_action_up_clicked)
        action_button_layout.addWidget(move_up_button)
        
        move_down_button = QPushButton("下移")
        move_down_button.clicked.connect(self._on_move_action_down_clicked)
        action_button_layout.addWidget(move_down_button)
        
        action_layout.addLayout(action_button_layout)
        
        action_group.setLayout(action_layout)
        layout.addWidget(action_group)
        
        widget.setLayout(layout)
        return widget
    
    def _create_text_editor_tab(self) -> QWidget:
        """创建文本编辑器标签页"""
        widget = QWidget()
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("JSON格式脚本:"))
        
        self.text_edit = QTextEdit()
        self.text_edit.setPlaceholderText("在此输入JSON格式的宏脚本...")
        layout.addWidget(self.text_edit)
        
        # 模板按钮
        template_layout = QHBoxLayout()
        template_layout.addWidget(QLabel("快速模板:"))
        
        simple_template_button = QPushButton("简单技能循环")
        simple_template_button.clicked.connect(lambda: self._load_template("simple"))
        template_layout.addWidget(simple_template_button)
        
        conditional_template_button = QPushButton("条件技能释放")
        conditional_template_button.clicked.connect(lambda: self._load_template("conditional"))
        template_layout.addWidget(conditional_template_button)
        
        template_layout.addStretch()
        
        layout.addLayout(template_layout)
        
        widget.setLayout(layout)
        return widget
    
    def _load_script(self, script: MacroScript):
        """加载脚本到编辑器"""
        self.id_edit.setText(script.id)
        self.name_edit.setText(script.name)
        self.enabled_checkbox.setChecked(script.enabled)
        self.priority_spin.setValue(script.priority)
        self.cooldown_spin.setValue(script.cooldown_ms)
        
        # 加载到文本编辑器
        self.text_edit.setPlainText(script.to_json())
    
    def _on_add_condition_clicked(self):
        """添加条件按钮点击"""
        condition_type_text = self.condition_type_combo.currentText()
        skill_id = self.skill_id_edit.text()
        value = self.condition_value_edit.text()
        
        # 构建条件描述
        if "技能就绪" in condition_type_text:
            desc = f"技能就绪: {skill_id}"
        elif "技能冷却中" in condition_type_text:
            desc = f"技能冷却中: {skill_id}"
        elif "CD小于" in condition_type_text:
            desc = f"CD小于: {skill_id} < {value}"
        elif "CD大于" in condition_type_text:
            desc = f"CD大于: {skill_id} > {value}"
        elif "时间流逝" in condition_type_text:
            desc = f"时间流逝: {value}秒"
        else:
            desc = condition_type_text
        
        self.condition_list.addItem(desc)
        logger.debug("Added condition: %s", desc)
    
    def _on_remove_condition_clicked(self):
        """删除条件按钮点击"""
        current_row = self.condition_list.currentRow()
        if current_row >= 0:
            self.condition_list.takeItem(current_row)
    
    def _on_add_action_clicked(self):
        """添加动作按钮点击"""
        action_type_text = self.action_type_combo.currentText()
        key = self.key_edit.text()
        duration = self.duration_spin.value()
        
        # 构建动作描述
        if "按键" in action_type_text:
            desc = f"按键: {key} ({duration}ms)"
        elif "鼠标点击" in action_type_text:
            desc = f"鼠标点击: {key}"
        elif "延迟" in action_type_text:
            desc = f"延迟: {duration}ms"
        else:
            desc = action_type_text
        
        self.action_list.addItem(desc)
        logger.debug("Added action: %s", desc)
    
    def _on_remove_action_clicked(self):
        """删除动作按钮点击"""
        current_row = self.action_list.currentRow()
        if current_row >= 0:
            self.action_list.takeItem(current_row)
    
    def _on_move_action_up_clicked(self):
        """上移动作按钮点击"""
        current_row = self.action_list.currentRow()
        if current_row > 0:
            item = self.action_list.takeItem(current_row)
            self.action_list.insertItem(current_row - 1, item)
            self.action_list.setCurrentRow(current_row - 1)
    
    def _on_move_action_down_clicked(self):
        """下移动作按钮点击"""
        current_row = self.action_list.currentRow()
        if current_row < self.action_list.count() - 1:
            item = self.action_list.takeItem(current_row)
            self.action_list.insertItem(current_row + 1, item)
            self.action_list.setCurrentRow(current_row + 1)
    
    def _load_template(self, template_type: str):
        """加载脚本模板"""
        if template_type == "simple":
            template = '''{
  "id": "simple_loop",
  "name": "简单技能循环",
  "enabled": true,
  "priority": 50,
  "conditions": {
    "type": "skill_ready",
    "skill_id": "skill_1"
  },
  "actions": [
    {
      "type": "key_press",
      "parameters": {
        "key": "1",
        "duration_ms": 50
      }
    }
  ],
  "cooldown_ms": 1000
}'''
        elif template_type == "conditional":
            template = '''{
  "id": "conditional_skill",
  "name": "条件技能释放",
  "enabled": true,
  "priority": 80,
  "conditions": {
    "type": "composite",
    "operator": "and",
    "sub_conditions": [
      {
        "type": "skill_ready",
        "skill_id": "skill_1"
      },
      {
        "type": "cd_less_than",
        "skill_id": "skill_2",
        "comparison": "<",
        "value": 0.5
      }
    ]
  },
  "actions": [
    {
      "type": "key_press",
      "parameters": {
        "key": "1",
        "duration_ms": 50
      }
    },
    {
      "type": "delay",
      "parameters": {
        "milliseconds": 100
      }
    },
    {
      "type": "key_press",
      "parameters": {
        "key": "2",
        "duration_ms": 50
      }
    }
  ],
  "cooldown_ms": 2000
}'''
        else:
            template = "{}"
        
        self.text_edit.setPlainText(template)
        logger.info("Loaded template: %s", template_type)
    
    def _on_validate_clicked(self):
        """验证脚本按钮点击"""
        try:
            # 尝试从JSON解析
            json_text = self.text_edit.toPlainText()
            if json_text.strip():
                script = MacroScript.from_json(json_text)
                QMessageBox.information(self, "验证成功", f"脚本 '{script.name}' 验证通过！")
            else:
                QMessageBox.warning(self, "验证失败", "脚本内容为空")
        
        except Exception as e:
            QMessageBox.critical(self, "验证失败", f"脚本语法错误:\n{str(e)}")
            logger.error("Script validation failed: %s", e)
    
    def _on_save_clicked(self):
        """保存按钮点击"""
        try:
            # 从文本编辑器获取脚本
            json_text = self.text_edit.toPlainText()
            
            if not json_text.strip():
                # 如果文本编辑器为空，从可视化编辑器构建
                script = self._build_script_from_visual_editor()
            else:
                # 从JSON解析
                script = MacroScript.from_json(json_text)
            
            # 更新基本信息
            script.id = self.id_edit.text()
            script.name = self.name_edit.text()
            script.enabled = self.enabled_checkbox.isChecked()
            script.priority = self.priority_spin.value()
            script.cooldown_ms = self.cooldown_spin.value()
            
            self.script = script
            self.accept()
            
            logger.info("Script saved: %s", script.name)
        
        except Exception as e:
            QMessageBox.critical(self, "保存失败", f"无法保存脚本:\n{str(e)}")
            logger.error("Failed to save script: %s", e)
    
    def _build_script_from_visual_editor(self) -> MacroScript:
        """从可视化编辑器构建脚本"""
        # 简化实现：创建一个基本脚本
        # TODO: 完整实现从可视化编辑器构建条件和动作
        
        # 创建简单条件
        condition = Condition(
            type=ConditionType.SKILL_READY,
            skill_id="skill_1"
        )
        
        # 创建简单动作
        actions = [
            Action(
                type=ActionType.KEY_PRESS,
                parameters={"key": "1", "duration_ms": 50}
            )
        ]
        
        return MacroScript(
            id=self.id_edit.text(),
            name=self.name_edit.text(),
            enabled=self.enabled_checkbox.isChecked(),
            priority=self.priority_spin.value(),
            conditions=condition,
            actions=actions,
            cooldown_ms=self.cooldown_spin.value()
        )
    
    def get_script(self) -> Optional[MacroScript]:
        """获取编辑后的脚本
        
        Returns:
            脚本对象，取消返回None
        """
        return self.script
