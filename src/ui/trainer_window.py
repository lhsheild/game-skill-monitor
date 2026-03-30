"""模型训练窗口 - 训练自定义YOLO26模型的UI"""

from typing import Optional
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox,
    QPushButton, QLabel, QTableWidget, QTableWidgetItem,
    QProgressBar, QTextEdit, QHeaderView, QMessageBox,
    QFileDialog, QSpinBox, QCheckBox, QLineEdit
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

from src.training import ModelTrainer
from src.detection import ScreenCapture
from src.logger import get_logger

logger = get_logger(__name__)


class TrainingThread(QThread):
    """训练线程"""
    
    progress_updated = pyqtSignal(int, int, str)  # epoch, total_epochs, message
    training_completed = pyqtSignal(str)  # model_path
    training_failed = pyqtSignal(str)  # error_message
    
    def __init__(
        self,
        trainer: ModelTrainer,
        dataset_name: str,
        epochs: int,
        batch_size: int,
        img_size: int,
        augment: bool
    ):
        super().__init__()
        self.trainer = trainer
        self.dataset_name = dataset_name
        self.epochs = epochs
        self.batch_size = batch_size
        self.img_size = img_size
        self.augment = augment
    
    def run(self):
        """运行训练"""
        try:
            model_path = self.trainer.train_model(
                dataset_name=self.dataset_name,
                epochs=self.epochs,
                batch_size=self.batch_size,
                img_size=self.img_size,
                augment=self.augment
            )
            
            if model_path:
                self.training_completed.emit(model_path)
            else:
                self.training_failed.emit("训练失败，请查看日志")
        
        except Exception as e:
            self.training_failed.emit(str(e))


class TrainerWindow(QDialog):
    """模型训练窗口
    
    功能：
    - 样本捕获模式（点击捕获并标注）
    - 样本列表显示（显示每个类别的样本数量）
    - 训练按钮和进度条
    - 验证结果显示（准确率、混淆矩阵）
    - 模型导入导出功能
    """
    
    def __init__(
        self,
        trainer: ModelTrainer,
        screen_capture: ScreenCapture,
        parent=None
    ):
        """初始化训练窗口
        
        Args:
            trainer: 模型训练器
            screen_capture: 屏幕捕获器
            parent: 父窗口
        """
        super().__init__(parent)
        
        self.trainer = trainer
        self.screen_capture = screen_capture
        
        # 训练线程
        self._training_thread: Optional[TrainingThread] = None
        
        # 初始化UI
        self._init_ui()
        
        logger.info("TrainerWindow initialized")
    
    def _init_ui(self):
        """初始化UI组件"""
        self.setWindowTitle("模型训练")
        self.setGeometry(200, 200, 1000, 700)
        
        # 主布局
        main_layout = QVBoxLayout(self)
        
        # 样本捕获面板
        capture_panel = self._create_capture_panel()
        main_layout.addWidget(capture_panel)
        
        # 样本列表面板
        sample_panel = self._create_sample_panel()
        main_layout.addWidget(sample_panel)
        
        # 训练配置面板
        config_panel = self._create_config_panel()
        main_layout.addWidget(config_panel)
        
        # 训练进度面板
        progress_panel = self._create_progress_panel()
        main_layout.addWidget(progress_panel)
        
        # 验证结果面板
        validation_panel = self._create_validation_panel()
        main_layout.addWidget(validation_panel)
        
        # 模型管理面板
        model_panel = self._create_model_panel()
        main_layout.addWidget(model_panel)
    
    def _create_capture_panel(self) -> QGroupBox:
        """创建样本捕获面板"""
        group = QGroupBox("样本捕获")
        layout = QHBoxLayout()
        
        # 标签输入
        layout.addWidget(QLabel("标签:"))
        self.label_input = QLineEdit()
        self.label_input.setPlaceholderText("输入技能名称或类别")
        layout.addWidget(self.label_input)
        
        # 捕获模式按钮
        self.capture_mode_button = QPushButton("进入捕获模式")
        self.capture_mode_button.clicked.connect(self._on_capture_mode_clicked)
        layout.addWidget(self.capture_mode_button)
        
        # 捕获按钮
        self.capture_button = QPushButton("捕获样本")
        self.capture_button.clicked.connect(self._on_capture_clicked)
        self.capture_button.setEnabled(False)
        layout.addWidget(self.capture_button)
        
        # 清空样本按钮
        clear_button = QPushButton("清空样本")
        clear_button.clicked.connect(self._on_clear_samples_clicked)
        layout.addWidget(clear_button)
        
        group.setLayout(layout)
        return group
    
    def _create_sample_panel(self) -> QGroupBox:
        """创建样本列表面板"""
        group = QGroupBox("样本统计")
        layout = QVBoxLayout()
        
        # 样本表格
        self.sample_table = QTableWidget()
        self.sample_table.setColumnCount(2)
        self.sample_table.setHorizontalHeaderLabels(["标签", "样本数量"])
        self.sample_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.sample_table)
        
        # 总样本数
        self.total_samples_label = QLabel("总样本数: 0")
        layout.addWidget(self.total_samples_label)
        
        group.setLayout(layout)
        return group
    
    def _create_config_panel(self) -> QGroupBox:
        """创建训练配置面板"""
        group = QGroupBox("训练配置")
        layout = QHBoxLayout()
        
        # 数据集名称
        layout.addWidget(QLabel("数据集名称:"))
        self.dataset_name_input = QLineEdit("custom_dataset")
        layout.addWidget(self.dataset_name_input)
        
        # 训练轮数
        layout.addWidget(QLabel("训练轮数:"))
        self.epochs_spinbox = QSpinBox()
        self.epochs_spinbox.setRange(10, 500)
        self.epochs_spinbox.setValue(50)
        layout.addWidget(self.epochs_spinbox)
        
        # 批次大小
        layout.addWidget(QLabel("批次大小:"))
        self.batch_spinbox = QSpinBox()
        self.batch_spinbox.setRange(1, 64)
        self.batch_spinbox.setValue(16)
        layout.addWidget(self.batch_spinbox)
        
        # 图像大小
        layout.addWidget(QLabel("图像大小:"))
        self.imgsize_spinbox = QSpinBox()
        self.imgsize_spinbox.setRange(320, 1280)
        self.imgsize_spinbox.setValue(640)
        self.imgsize_spinbox.setSingleStep(32)
        layout.addWidget(self.imgsize_spinbox)
        
        # 数据增强
        self.augment_checkbox = QCheckBox("启用数据增强")
        self.augment_checkbox.setChecked(True)
        layout.addWidget(self.augment_checkbox)
        
        group.setLayout(layout)
        return group
    
    def _create_progress_panel(self) -> QGroupBox:
        """创建训练进度面板"""
        group = QGroupBox("训练进度")
        layout = QVBoxLayout()
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)
        
        # 训练按钮
        button_layout = QHBoxLayout()
        
        self.train_button = QPushButton("开始训练")
        self.train_button.clicked.connect(self._on_train_clicked)
        button_layout.addWidget(self.train_button)
        
        self.stop_train_button = QPushButton("停止训练")
        self.stop_train_button.clicked.connect(self._on_stop_train_clicked)
        self.stop_train_button.setEnabled(False)
        button_layout.addWidget(self.stop_train_button)
        
        layout.addLayout(button_layout)
        
        # 训练日志
        self.train_log = QTextEdit()
        self.train_log.setReadOnly(True)
        self.train_log.setMaximumHeight(150)
        layout.addWidget(self.train_log)
        
        group.setLayout(layout)
        return group
    
    def _create_validation_panel(self) -> QGroupBox:
        """创建验证结果面板"""
        group = QGroupBox("验证结果")
        layout = QVBoxLayout()
        
        # 验证结果表格
        self.validation_table = QTableWidget()
        self.validation_table.setColumnCount(2)
        self.validation_table.setHorizontalHeaderLabels(["指标", "值"])
        self.validation_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.validation_table.setRowCount(4)
        
        # 初始化指标行
        metrics = ["Precision", "Recall", "mAP@0.5", "mAP@0.5:0.95"]
        for i, metric in enumerate(metrics):
            self.validation_table.setItem(i, 0, QTableWidgetItem(metric))
            self.validation_table.setItem(i, 1, QTableWidgetItem("N/A"))
        
        layout.addWidget(self.validation_table)
        
        # 验证按钮
        self.validate_button = QPushButton("验证模型")
        self.validate_button.clicked.connect(self._on_validate_clicked)
        self.validate_button.setEnabled(False)
        layout.addWidget(self.validate_button)
        
        group.setLayout(layout)
        return group
    
    def _create_model_panel(self) -> QGroupBox:
        """创建模型管理面板"""
        group = QGroupBox("模型管理")
        layout = QHBoxLayout()
        
        # 当前模型路径
        layout.addWidget(QLabel("当前模型:"))
        self.model_path_label = QLabel("未训练")
        layout.addWidget(self.model_path_label)
        
        layout.addStretch()
        
        # 导出模型按钮
        export_button = QPushButton("导出模型")
        export_button.clicked.connect(self._on_export_clicked)
        layout.addWidget(export_button)
        
        # 导入模型按钮
        import_button = QPushButton("导入模型")
        import_button.clicked.connect(self._on_import_clicked)
        layout.addWidget(import_button)
        
        group.setLayout(layout)
        return group
    
    def _update_sample_table(self):
        """更新样本表格"""
        label_counts = self.trainer.get_label_counts()
        
        self.sample_table.setRowCount(len(label_counts))
        
        for i, (label, count) in enumerate(sorted(label_counts.items())):
            self.sample_table.setItem(i, 0, QTableWidgetItem(label))
            self.sample_table.setItem(i, 1, QTableWidgetItem(str(count)))
        
        # 更新总样本数
        total = self.trainer.get_sample_count()
        self.total_samples_label.setText(f"总样本数: {total}")
    
    def _on_capture_mode_clicked(self):
        """捕获模式按钮点击"""
        if self.trainer.is_capture_mode():
            # 退出捕获模式
            self.trainer.stop_capture_mode()
            self.capture_mode_button.setText("进入捕获模式")
            self.capture_button.setEnabled(False)
            logger.info("Exited capture mode")
        else:
            # 进入捕获模式
            self.trainer.start_capture_mode()
            self.capture_mode_button.setText("退出捕获模式")
            self.capture_button.setEnabled(True)
            logger.info("Entered capture mode")
    
    def _on_capture_clicked(self):
        """捕获按钮点击"""
        label = self.label_input.text().strip()
        
        if not label:
            QMessageBox.warning(self, "提示", "请输入标签名称")
            return
        
        # TODO: 实现边界框选择（可以使用鼠标框选）
        # 这里简化为捕获整个屏幕
        frame = self.screen_capture.capture_frame()
        if frame is None:
            QMessageBox.warning(self, "错误", "无法捕获屏幕")
            return
        
        # 使用整个图像作为边界框
        h, w = frame.shape[:2]
        bbox = (0, 0, w, h)
        
        success = self.trainer.capture_sample(label, bbox, frame)
        
        if success:
            self._update_sample_table()
            self.train_log.append(f"已捕获样本: {label}")
            logger.info("Captured sample: %s", label)
        else:
            QMessageBox.warning(self, "错误", "捕获样本失败")
    
    def _on_clear_samples_clicked(self):
        """清空样本按钮点击"""
        reply = QMessageBox.question(
            self,
            "确认清空",
            "确定要清空所有样本吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.trainer.clear_samples()
            self._update_sample_table()
            self.train_log.append("已清空所有样本")
            logger.info("Cleared all samples")
    
    def _on_train_clicked(self):
        """训练按钮点击"""
        # 检查样本数量
        total_samples = self.trainer.get_sample_count()
        if total_samples < 20:
            QMessageBox.warning(
                self,
                "样本不足",
                f"训练至少需要20个样本，当前只有{total_samples}个样本"
            )
            return
        
        # 获取训练配置
        dataset_name = self.dataset_name_input.text().strip()
        epochs = self.epochs_spinbox.value()
        batch_size = self.batch_spinbox.value()
        img_size = self.imgsize_spinbox.value()
        augment = self.augment_checkbox.isChecked()
        
        # 禁用训练按钮
        self.train_button.setEnabled(False)
        self.stop_train_button.setEnabled(True)
        self.progress_bar.setValue(0)
        
        # 创建训练线程
        self._training_thread = TrainingThread(
            self.trainer,
            dataset_name,
            epochs,
            batch_size,
            img_size,
            augment
        )
        
        # 连接信号
        self._training_thread.progress_updated.connect(self._on_training_progress)
        self._training_thread.training_completed.connect(self._on_training_completed)
        self._training_thread.training_failed.connect(self._on_training_failed)
        
        # 启动训练
        self._training_thread.start()
        self.train_log.append(f"开始训练 (轮数: {epochs}, 批次: {batch_size}, 图像大小: {img_size})")
        logger.info("Training started")
    
    def _on_stop_train_clicked(self):
        """停止训练按钮点击"""
        if self._training_thread and self._training_thread.isRunning():
            self._training_thread.terminate()
            self._training_thread.wait()
            self.train_log.append("训练已停止")
            logger.info("Training stopped")
        
        self.train_button.setEnabled(True)
        self.stop_train_button.setEnabled(False)
    
    def _on_training_progress(self, epoch: int, total_epochs: int, message: str):
        """训练进度更新"""
        progress = int((epoch / total_epochs) * 100)
        self.progress_bar.setValue(progress)
        self.train_log.append(message)
    
    def _on_training_completed(self, model_path: str):
        """训练完成"""
        self.progress_bar.setValue(100)
        self.train_log.append(f"训练完成！模型保存至: {model_path}")
        self.model_path_label.setText(model_path)
        self.validate_button.setEnabled(True)
        
        self.train_button.setEnabled(True)
        self.stop_train_button.setEnabled(False)
        
        QMessageBox.information(self, "训练完成", f"模型已保存至:\n{model_path}")
        logger.info("Training completed: %s", model_path)
    
    def _on_training_failed(self, error_message: str):
        """训练失败"""
        self.train_log.append(f"训练失败: {error_message}")
        
        self.train_button.setEnabled(True)
        self.stop_train_button.setEnabled(False)
        
        QMessageBox.critical(self, "训练失败", error_message)
        logger.error("Training failed: %s", error_message)
    
    def _on_validate_clicked(self):
        """验证按钮点击"""
        model_path = self.model_path_label.text()
        if model_path == "未训练":
            QMessageBox.warning(self, "提示", "请先训练模型")
            return
        
        dataset_name = self.dataset_name_input.text().strip()
        
        # 验证模型
        self.train_log.append("开始验证模型...")
        results = self.trainer.validate_model(model_path, dataset_name)
        
        if results:
            # 更新验证结果表格
            self.validation_table.setItem(0, 1, QTableWidgetItem(f"{results['precision']:.4f}"))
            self.validation_table.setItem(1, 1, QTableWidgetItem(f"{results['recall']:.4f}"))
            self.validation_table.setItem(2, 1, QTableWidgetItem(f"{results['map50']:.4f}"))
            self.validation_table.setItem(3, 1, QTableWidgetItem(f"{results['map']:.4f}"))
            
            self.train_log.append("验证完成")
            logger.info("Validation completed: %s", results)
        else:
            QMessageBox.warning(self, "验证失败", "模型验证失败，请查看日志")
    
    def _on_export_clicked(self):
        """导出模型按钮点击"""
        model_path = self.model_path_label.text()
        if model_path == "未训练":
            QMessageBox.warning(self, "提示", "请先训练模型")
            return
        
        # 选择导出路径
        export_path, _ = QFileDialog.getSaveFileName(
            self,
            "导出模型",
            "",
            "PyTorch Model (*.pt)"
        )
        
        if export_path:
            success = self.trainer.export_model(model_path, export_path)
            if success:
                QMessageBox.information(self, "导出成功", f"模型已导出至:\n{export_path}")
                logger.info("Model exported to: %s", export_path)
            else:
                QMessageBox.critical(self, "导出失败", "模型导出失败")
    
    def _on_import_clicked(self):
        """导入模型按钮点击"""
        # 选择导入文件
        import_path, _ = QFileDialog.getOpenFileName(
            self,
            "导入模型",
            "",
            "PyTorch Model (*.pt)"
        )
        
        if import_path:
            model_name = "imported_model"
            result_path = self.trainer.import_model(import_path, model_name)
            
            if result_path:
                self.model_path_label.setText(result_path)
                self.validate_button.setEnabled(True)
                QMessageBox.information(self, "导入成功", f"模型已导入至:\n{result_path}")
                logger.info("Model imported from: %s", import_path)
            else:
                QMessageBox.critical(self, "导入失败", "模型导入失败")
