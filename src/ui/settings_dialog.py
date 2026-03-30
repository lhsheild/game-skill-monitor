"""配置对话框 - 系统配置界面"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget,
    QWidget, QGroupBox, QLabel, QLineEdit, QSpinBox,
    QDoubleSpinBox, QCheckBox, QComboBox, QPushButton,
    QFormLayout, QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt

from src.config_manager import ConfigManager
from src.models import Config
from src.logger import get_logger

logger = get_logger(__name__)


class SettingsDialog(QDialog):
    """配置对话框
    
    功能：
    - 捕获配置（FPS、捕获区域、窗口标题）
    - 检测配置（模型路径、置信度、GPU开关、YOLO版本、双头架构）
    - CD识别配置（识别方法、遮罩阈值、内存读取开关及风险警告）
    - Buff层数识别配置（OCR引擎、置信度阈值）
    - 特殊状态检测配置（启用开关、闪烁检测帧数、高亮阈值）
    - 宏引擎配置（评估频率、最大动作延迟）
    - 输入随机化配置（启用开关、延迟方差）
    - 性能配置（CPU限制、内存限制）
    - 热键配置（自定义热键绑定）
    - 配置文件管理（创建、切换、删除）
    """
    
    def __init__(self, config_manager: ConfigManager, parent=None):
        """初始化配置对话框
        
        Args:
            config_manager: 配置管理器
            parent: 父窗口
        """
        super().__init__(parent)
        
        self.config_manager = config_manager
        self.config = config_manager.get_current_config()
        
        # 初始化UI
        self._init_ui()
        
        # 加载当前配置
        self._load_config()
        
        logger.info("SettingsDialog initialized")
    
    def _init_ui(self):
        """初始化UI组件"""
        self.setWindowTitle("设置")
        self.setGeometry(250, 250, 800, 600)
        
        # 主布局
        main_layout = QVBoxLayout(self)
        
        # 标签页
        self.tab_widget = QTabWidget()
        
        # 各个配置标签页
        self.tab_widget.addTab(self._create_capture_tab(), "屏幕捕获")
        self.tab_widget.addTab(self._create_detection_tab(), "AI检测")
        self.tab_widget.addTab(self._create_cd_tab(), "CD识别")
        self.tab_widget.addTab(self._create_buff_tab(), "Buff层数")
        self.tab_widget.addTab(self._create_special_state_tab(), "特殊状态")
        self.tab_widget.addTab(self._create_macro_tab(), "宏引擎")
        self.tab_widget.addTab(self._create_input_tab(), "输入模拟")
        self.tab_widget.addTab(self._create_performance_tab(), "性能")
        self.tab_widget.addTab(self._create_hotkey_tab(), "热键")
        self.tab_widget.addTab(self._create_profile_tab(), "配置文件")
        
        main_layout.addWidget(self.tab_widget)
        
        # 底部按钮
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        save_button = QPushButton("保存")
        save_button.clicked.connect(self._on_save_clicked)
        button_layout.addWidget(save_button)
        
        cancel_button = QPushButton("取消")
        cancel_button.clicked.connect(self.reject)
        button_layout.addWidget(cancel_button)
        
        apply_button = QPushButton("应用")
        apply_button.clicked.connect(self._on_apply_clicked)
        button_layout.addWidget(apply_button)
        
        main_layout.addLayout(button_layout)
    
    def _create_capture_tab(self) -> QWidget:
        """创建屏幕捕获配置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # FPS设置
        self.fps_spinbox = QSpinBox()
        self.fps_spinbox.setRange(1, 60)
        self.fps_spinbox.setValue(20)
        layout.addRow("目标FPS:", self.fps_spinbox)
        
        # 窗口标题
        self.window_title_input = QLineEdit()
        self.window_title_input.setPlaceholderText("游戏窗口标题")
        layout.addRow("窗口标题:", self.window_title_input)
        
        # 捕获区域
        region_group = QGroupBox("捕获区域")
        region_layout = QFormLayout()
        
        self.region_x_spinbox = QSpinBox()
        self.region_x_spinbox.setRange(0, 9999)
        region_layout.addRow("X:", self.region_x_spinbox)
        
        self.region_y_spinbox = QSpinBox()
        self.region_y_spinbox.setRange(0, 9999)
        region_layout.addRow("Y:", self.region_y_spinbox)
        
        self.region_width_spinbox = QSpinBox()
        self.region_width_spinbox.setRange(1, 9999)
        region_layout.addRow("宽度:", self.region_width_spinbox)
        
        self.region_height_spinbox = QSpinBox()
        self.region_height_spinbox.setRange(1, 9999)
        region_layout.addRow("高度:", self.region_height_spinbox)
        
        region_group.setLayout(region_layout)
        layout.addRow(region_group)
        
        return widget
    
    def _create_detection_tab(self) -> QWidget:
        """创建AI检测配置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # 模型路径
        model_layout = QHBoxLayout()
        self.model_path_input = QLineEdit()
        self.model_path_input.setPlaceholderText("YOLO模型文件路径")
        model_layout.addWidget(self.model_path_input)
        
        browse_button = QPushButton("浏览...")
        browse_button.clicked.connect(self._on_browse_model_clicked)
        model_layout.addWidget(browse_button)
        
        layout.addRow("模型路径:", model_layout)
        
        # 置信度阈值
        self.confidence_spinbox = QDoubleSpinBox()
        self.confidence_spinbox.setRange(0.1, 1.0)
        self.confidence_spinbox.setSingleStep(0.05)
        self.confidence_spinbox.setValue(0.7)
        layout.addRow("置信度阈值:", self.confidence_spinbox)
        
        # GPU开关
        self.use_gpu_checkbox = QCheckBox("使用GPU加速")
        self.use_gpu_checkbox.setChecked(True)
        layout.addRow("GPU:", self.use_gpu_checkbox)
        
        # YOLO版本选择
        self.yolo_version_combo = QComboBox()
        self.yolo_version_combo.addItems(["YOLO26", "YOLO11"])
        layout.addRow("YOLO版本:", self.yolo_version_combo)
        
        # 双头架构切换
        self.dual_head_combo = QComboBox()
        self.dual_head_combo.addItems(["One-to-One (NMS-Free)", "One-to-Many"])
        layout.addRow("推理架构:", self.dual_head_combo)
        
        return widget
    
    def _create_cd_tab(self) -> QWidget:
        """创建CD识别配置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # 识别方法选择
        self.cd_method_combo = QComboBox()
        self.cd_method_combo.addItems(["OpenCV遮罩分析", "角度计算", "内存读取"])
        self.cd_method_combo.currentTextChanged.connect(self._on_cd_method_changed)
        layout.addRow("识别方法:", self.cd_method_combo)
        
        # 遮罩阈值
        self.mask_threshold_spinbox = QSpinBox()
        self.mask_threshold_spinbox.setRange(0, 255)
        self.mask_threshold_spinbox.setValue(128)
        layout.addRow("遮罩阈值:", self.mask_threshold_spinbox)
        
        # 内存读取开关及风险警告
        self.memory_read_checkbox = QCheckBox("启用内存读取（高风险）")
        self.memory_read_checkbox.stateChanged.connect(self._on_memory_read_changed)
        layout.addRow("内存读取:", self.memory_read_checkbox)
        
        # 风险警告标签
        self.memory_warning_label = QLabel(
            "⚠️ 警告：内存读取可能被游戏反外挂系统检测，导致账号封禁！\n"
            "建议使用图像识别方法。"
        )
        self.memory_warning_label.setStyleSheet("color: red;")
        self.memory_warning_label.setVisible(False)
        layout.addRow(self.memory_warning_label)
        
        return widget
    
    def _create_buff_tab(self) -> QWidget:
        """创建Buff层数识别配置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # OCR引擎选择
        self.ocr_engine_combo = QComboBox()
        self.ocr_engine_combo.addItems(["PaddleOCR", "EasyOCR"])
        layout.addRow("OCR引擎:", self.ocr_engine_combo)
        
        # 置信度阈值
        self.ocr_confidence_spinbox = QDoubleSpinBox()
        self.ocr_confidence_spinbox.setRange(0.1, 1.0)
        self.ocr_confidence_spinbox.setSingleStep(0.05)
        self.ocr_confidence_spinbox.setValue(0.8)
        layout.addRow("置信度阈值:", self.ocr_confidence_spinbox)
        
        return widget
    
    def _create_special_state_tab(self) -> QWidget:
        """创建特殊状态检测配置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # 启用开关
        self.special_state_checkbox = QCheckBox("启用特殊状态检测")
        self.special_state_checkbox.setChecked(True)
        layout.addRow("启用:", self.special_state_checkbox)
        
        # 闪烁检测帧数
        self.blink_frames_spinbox = QSpinBox()
        self.blink_frames_spinbox.setRange(3, 20)
        self.blink_frames_spinbox.setValue(5)
        layout.addRow("闪烁检测帧数:", self.blink_frames_spinbox)
        
        # 高亮阈值
        self.highlight_threshold_spinbox = QSpinBox()
        self.highlight_threshold_spinbox.setRange(0, 255)
        self.highlight_threshold_spinbox.setValue(200)
        layout.addRow("高亮阈值:", self.highlight_threshold_spinbox)
        
        return widget
    
    def _create_macro_tab(self) -> QWidget:
        """创建宏引擎配置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # 评估频率
        self.eval_frequency_spinbox = QDoubleSpinBox()
        self.eval_frequency_spinbox.setRange(1.0, 100.0)
        self.eval_frequency_spinbox.setSingleStep(1.0)
        self.eval_frequency_spinbox.setValue(20.0)
        layout.addRow("评估频率(Hz):", self.eval_frequency_spinbox)
        
        # 最大动作延迟
        self.max_action_delay_spinbox = QSpinBox()
        self.max_action_delay_spinbox.setRange(1, 1000)
        self.max_action_delay_spinbox.setValue(10)
        layout.addRow("最大动作延迟(ms):", self.max_action_delay_spinbox)
        
        return widget
    
    def _create_input_tab(self) -> QWidget:
        """创建输入模拟配置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # 启用随机化
        self.randomization_checkbox = QCheckBox("启用输入随机化")
        self.randomization_checkbox.setChecked(True)
        layout.addRow("随机化:", self.randomization_checkbox)
        
        # 延迟方差
        self.delay_variance_spinbox = QSpinBox()
        self.delay_variance_spinbox.setRange(0, 100)
        self.delay_variance_spinbox.setValue(10)
        layout.addRow("延迟方差(ms):", self.delay_variance_spinbox)
        
        return widget
    
    def _create_performance_tab(self) -> QWidget:
        """创建性能配置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # CPU限制
        self.cpu_limit_spinbox = QSpinBox()
        self.cpu_limit_spinbox.setRange(10, 100)
        self.cpu_limit_spinbox.setValue(80)
        layout.addRow("CPU限制(%):", self.cpu_limit_spinbox)
        
        # 内存限制
        self.memory_limit_spinbox = QSpinBox()
        self.memory_limit_spinbox.setRange(100, 4096)
        self.memory_limit_spinbox.setValue(512)
        layout.addRow("内存限制(MB):", self.memory_limit_spinbox)
        
        return widget
    
    def _create_hotkey_tab(self) -> QWidget:
        """创建热键配置标签页"""
        widget = QWidget()
        layout = QFormLayout(widget)
        
        # 切换执行热键
        self.toggle_hotkey_input = QLineEdit()
        self.toggle_hotkey_input.setPlaceholderText("F9")
        layout.addRow("切换执行:", self.toggle_hotkey_input)
        
        # 暂停热键
        self.pause_hotkey_input = QLineEdit()
        self.pause_hotkey_input.setPlaceholderText("F10")
        layout.addRow("暂停:", self.pause_hotkey_input)
        
        # 停止热键
        self.stop_hotkey_input = QLineEdit()
        self.stop_hotkey_input.setPlaceholderText("F11")
        layout.addRow("停止:", self.stop_hotkey_input)
        
        return widget
    
    def _create_profile_tab(self) -> QWidget:
        """创建配置文件管理标签页"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        
        # 配置文件列表
        profile_group = QGroupBox("配置文件")
        profile_layout = QVBoxLayout()
        
        self.profile_combo = QComboBox()
        self.profile_combo.addItems(self.config_manager.list_profiles())
        self.profile_combo.setCurrentText(self.config_manager.current_profile)
        profile_layout.addWidget(self.profile_combo)
        
        # 配置文件操作按钮
        button_layout = QHBoxLayout()
        
        create_button = QPushButton("新建")
        create_button.clicked.connect(self._on_create_profile_clicked)
        button_layout.addWidget(create_button)
        
        switch_button = QPushButton("切换")
        switch_button.clicked.connect(self._on_switch_profile_clicked)
        button_layout.addWidget(switch_button)
        
        delete_button = QPushButton("删除")
        delete_button.clicked.connect(self._on_delete_profile_clicked)
        button_layout.addWidget(delete_button)
        
        profile_layout.addLayout(button_layout)
        profile_group.setLayout(profile_layout)
        layout.addWidget(profile_group)
        
        layout.addStretch()
        
        return widget
    
    def _load_config(self):
        """从配置对象加载到UI控件"""
        # 屏幕捕获
        self.fps_spinbox.setValue(self.config.capture_fps)
        self.window_title_input.setText(self.config.game_window_title)
        
        # 捕获区域
        if self.config.capture_region:
            self.region_x_spinbox.setValue(self.config.capture_region.left)
            self.region_y_spinbox.setValue(self.config.capture_region.top)
            self.region_width_spinbox.setValue(self.config.capture_region.width)
            self.region_height_spinbox.setValue(self.config.capture_region.height)
        else:
            self.region_x_spinbox.setValue(0)
            self.region_y_spinbox.setValue(0)
            self.region_width_spinbox.setValue(800)
            self.region_height_spinbox.setValue(600)
        
        # AI检测
        self.model_path_input.setText(self.config.model_path)
        self.confidence_spinbox.setValue(self.config.detection_confidence)
        self.use_gpu_checkbox.setChecked(self.config.use_gpu)
        
        # CD识别
        self.mask_threshold_spinbox.setValue(self.config.mask_threshold)
        
        # Buff层数
        self.ocr_confidence_spinbox.setValue(self.config.ocr_confidence_threshold)
        
        # 特殊状态
        self.special_state_checkbox.setChecked(self.config.special_state_enabled)
        self.blink_frames_spinbox.setValue(self.config.blink_detection_frames)
        self.highlight_threshold_spinbox.setValue(self.config.highlight_threshold)
        
        # 宏引擎
        self.eval_frequency_spinbox.setValue(self.config.evaluation_rate_hz)
        self.max_action_delay_spinbox.setValue(self.config.max_action_delay_ms)
        
        # 输入模拟
        self.randomization_checkbox.setChecked(self.config.randomization_enabled)
        self.delay_variance_spinbox.setValue(self.config.delay_variance_ms)
        
        # 性能
        self.cpu_limit_spinbox.setValue(int(self.config.max_cpu_percent))
        self.memory_limit_spinbox.setValue(int(self.config.max_memory_mb))
        
        # 热键
        self.toggle_hotkey_input.setText(self.config.toggle_hotkey)
        self.pause_hotkey_input.setText(self.config.pause_hotkey)
        self.stop_hotkey_input.setText("")  # Config doesn't have stop_hotkey
    
    def _save_config(self):
        """从UI控件保存到配置对象"""
        # 屏幕捕获
        self.config.capture_fps = self.fps_spinbox.value()
        self.config.game_window_title = self.window_title_input.text()
        
        # 捕获区域
        from src.models import Region
        self.config.capture_region = Region(
            left=self.region_x_spinbox.value(),
            top=self.region_y_spinbox.value(),
            width=self.region_width_spinbox.value(),
            height=self.region_height_spinbox.value()
        )
        
        # AI检测
        self.config.model_path = self.model_path_input.text()
        self.config.detection_confidence = self.confidence_spinbox.value()
        self.config.use_gpu = self.use_gpu_checkbox.isChecked()
        
        # CD识别
        self.config.mask_threshold = self.mask_threshold_spinbox.value()
        
        # Buff层数
        self.config.ocr_confidence_threshold = self.ocr_confidence_spinbox.value()
        
        # 特殊状态
        self.config.special_state_enabled = self.special_state_checkbox.isChecked()
        self.config.blink_detection_frames = self.blink_frames_spinbox.value()
        self.config.highlight_threshold = self.highlight_threshold_spinbox.value()
        
        # 宏引擎
        self.config.evaluation_rate_hz = self.eval_frequency_spinbox.value()
        self.config.max_action_delay_ms = self.max_action_delay_spinbox.value()
        
        # 输入模拟
        self.config.randomization_enabled = self.randomization_checkbox.isChecked()
        self.config.delay_variance_ms = self.delay_variance_spinbox.value()
        
        # 性能
        self.config.max_cpu_percent = self.cpu_limit_spinbox.value()
        self.config.max_memory_mb = self.memory_limit_spinbox.value()
        
        # 热键
        self.config.toggle_hotkey = self.toggle_hotkey_input.text()
        self.config.pause_hotkey = self.pause_hotkey_input.text()
        # Note: stop_hotkey not in Config model
    
    def _on_browse_model_clicked(self):
        """浏览模型文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "选择YOLO模型文件",
            "",
            "PyTorch Model (*.pt)"
        )
        
        if file_path:
            self.model_path_input.setText(file_path)
    
    def _on_cd_method_changed(self, method: str):
        """CD识别方法改变"""
        # 根据方法显示/隐藏相关控件
        if method == "内存读取":
            self.memory_warning_label.setVisible(True)
        else:
            self.memory_warning_label.setVisible(False)
    
    def _on_memory_read_changed(self, state):
        """内存读取开关改变"""
        if state == Qt.CheckState.Checked.value:
            # 显示风险警告对话框
            reply = QMessageBox.warning(
                self,
                "风险警告",
                "⚠️ 警告：启用内存读取功能可能被游戏反外挂系统检测，导致账号封禁！\n\n"
                "内存读取功能仅在图像识别方法失效时使用，且默认禁用。\n"
                "使用此功能的风险由您自行承担。\n\n"
                "确定要启用内存读取功能吗？",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No
            )
            
            if reply == QMessageBox.StandardButton.No:
                # 用户取消，恢复复选框状态
                self.memory_read_checkbox.setChecked(False)
            else:
                self.memory_warning_label.setVisible(True)
        else:
            self.memory_warning_label.setVisible(False)
    
    def _on_create_profile_clicked(self):
        """新建配置文件"""
        from PyQt6.QtWidgets import QInputDialog
        
        name, ok = QInputDialog.getText(self, "新建配置文件", "配置文件名称:")
        
        if ok and name:
            success = self.config_manager.create_profile(name)
            if success:
                self.profile_combo.addItem(name)
                QMessageBox.information(self, "成功", f"配置文件 '{name}' 已创建")
            else:
                QMessageBox.critical(self, "失败", "创建配置文件失败")
    
    def _on_switch_profile_clicked(self):
        """切换配置文件"""
        profile_name = self.profile_combo.currentText()
        self.config = self.config_manager.switch_profile(profile_name)
        self._load_config()
        QMessageBox.information(self, "成功", f"已切换到配置文件: {profile_name}")
    
    def _on_delete_profile_clicked(self):
        """删除配置文件"""
        profile_name = self.profile_combo.currentText()
        
        if profile_name == "default":
            QMessageBox.warning(self, "提示", "不能删除默认配置文件")
            return
        
        reply = QMessageBox.question(
            self,
            "确认删除",
            f"确定要删除配置文件 '{profile_name}' 吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            success = self.config_manager.delete_profile(profile_name)
            if success:
                self.profile_combo.removeItem(self.profile_combo.currentIndex())
                QMessageBox.information(self, "成功", f"配置文件 '{profile_name}' 已删除")
            else:
                QMessageBox.critical(self, "失败", "删除配置文件失败")
    
    def _on_save_clicked(self):
        """保存按钮点击"""
        self._save_config()
        self.config_manager.update_config(self.config)
        self.accept()
        logger.info("Settings saved")
    
    def _on_apply_clicked(self):
        """应用按钮点击"""
        self._save_config()
        self.config_manager.update_config(self.config)
        QMessageBox.information(self, "成功", "配置已应用")
        logger.info("Settings applied")
