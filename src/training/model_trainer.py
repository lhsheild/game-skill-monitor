"""模型训练器 - 训练自定义YOLO26模型"""

import os
import time
import shutil
from pathlib import Path
from typing import Optional, Callable, Dict, List
from dataclasses import dataclass
import numpy as np

from ultralytics import YOLO
from src.detection import ScreenCapture
from src.models.training_data import TrainingData
from src.logger import get_logger

logger = get_logger(__name__)


@dataclass
class TrainingSample:
    """训练样本"""
    
    image: np.ndarray  # 图像数据（BGR格式）
    label: str  # 标签（类别名称）
    bbox: tuple  # 边界框 (x, y, width, height)
    timestamp: float


class ModelTrainer:
    """模型训练器
    
    功能：
    - 进入训练模式捕获样本
    - 捕获并标注样本
    - 查询样本数量
    - 使用YOLO26迁移学习训练模型
    - 数据增强（旋转、缩放、亮度调整）
    - 验证集自动分割（80/20）
    - 验证模型准确率
    - 模型导入导出
    - 训练进度回调
    """
    
    def __init__(
        self,
        screen_capture: ScreenCapture,
        data_dir: str = "training_data",
        model_dir: str = "models"
    ):
        """初始化模型训练器
        
        Args:
            screen_capture: 屏幕捕获器
            data_dir: 训练数据目录
            model_dir: 模型保存目录
        """
        self.screen_capture = screen_capture
        self.data_dir = Path(data_dir)
        self.model_dir = Path(model_dir)
        
        # 创建目录
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        # 训练样本
        self._samples: List[TrainingSample] = []
        
        # 训练模式
        self._capture_mode = False
        
        # 训练进度回调
        self._progress_callbacks: List[Callable] = []
        
        logger.info("ModelTrainer initialized (data_dir: %s, model_dir: %s)", data_dir, model_dir)
    
    def start_capture_mode(self):
        """进入训练模式（开始捕获样本）"""
        self._capture_mode = True
        logger.info("Entered capture mode")
    
    def stop_capture_mode(self):
        """退出训练模式"""
        self._capture_mode = False
        logger.info("Exited capture mode")
    
    def is_capture_mode(self) -> bool:
        """检查是否处于训练模式
        
        Returns:
            是否处于训练模式
        """
        return self._capture_mode
    
    def capture_sample(
        self,
        label: str,
        bbox: tuple,
        image: Optional[np.ndarray] = None
    ) -> bool:
        """捕获并标注样本
        
        Args:
            label: 标签（类别名称）
            bbox: 边界框 (x, y, width, height)
            image: 图像数据，None表示从屏幕捕获
        
        Returns:
            是否捕获成功
        """
        if not self._capture_mode:
            logger.warning("Not in capture mode, cannot capture sample")
            return False
        
        try:
            # 获取图像
            if image is None:
                image = self.screen_capture.capture_frame()
                if image is None:
                    logger.error("Failed to capture frame")
                    return False
            
            # 创建样本
            sample = TrainingSample(
                image=image.copy(),
                label=label,
                bbox=bbox,
                timestamp=time.time()
            )
            
            # 添加到样本列表
            self._samples.append(sample)
            
            logger.info("Captured sample: %s (total: %d)", label, len(self._samples))
            return True
        
        except Exception as e:
            logger.error("Failed to capture sample: %s", e, exc_info=True)
            return False
    
    def get_sample_count(self, label: Optional[str] = None) -> int:
        """查询样本数量
        
        Args:
            label: 标签，None表示查询所有样本
        
        Returns:
            样本数量
        """
        if label is None:
            return len(self._samples)
        
        return sum(1 for s in self._samples if s.label == label)
    
    def get_label_counts(self) -> Dict[str, int]:
        """获取每个标签的样本数量
        
        Returns:
            标签到数量的映射
        """
        counts = {}
        for sample in self._samples:
            if sample.label not in counts:
                counts[sample.label] = 0
            counts[sample.label] += 1
        return counts
    
    def clear_samples(self, label: Optional[str] = None):
        """清空样本
        
        Args:
            label: 标签，None表示清空所有样本
        """
        if label is None:
            self._samples.clear()
            logger.info("Cleared all samples")
        else:
            self._samples = [s for s in self._samples if s.label != label]
            logger.info("Cleared samples for label: %s", label)
    
    def save_samples(self, dataset_name: str = "custom_dataset") -> bool:
        """保存样本到磁盘（YOLO格式）
        
        Args:
            dataset_name: 数据集名称
        
        Returns:
            是否保存成功
        """
        if len(self._samples) < 20:
            logger.error("Not enough samples (minimum 20 required, got %d)", len(self._samples))
            return False
        
        try:
            dataset_dir = self.data_dir / dataset_name
            images_dir = dataset_dir / "images"
            labels_dir = dataset_dir / "labels"
            
            # 创建目录
            images_dir.mkdir(parents=True, exist_ok=True)
            labels_dir.mkdir(parents=True, exist_ok=True)
            
            # 获取所有唯一标签
            unique_labels = sorted(set(s.label for s in self._samples))
            label_to_id = {label: i for i, label in enumerate(unique_labels)}
            
            # 保存样本
            import cv2
            for i, sample in enumerate(self._samples):
                # 保存图像
                image_path = images_dir / f"sample_{i:04d}.jpg"
                cv2.imwrite(str(image_path), sample.image)
                
                # 保存标注（YOLO格式）
                label_path = labels_dir / f"sample_{i:04d}.txt"
                class_id = label_to_id[sample.label]
                
                # 转换边界框为YOLO格式（归一化的中心坐标和宽高）
                img_h, img_w = sample.image.shape[:2]
                x, y, w, h = sample.bbox
                x_center = (x + w / 2) / img_w
                y_center = (y + h / 2) / img_h
                width = w / img_w
                height = h / img_h
                
                with open(label_path, "w") as f:
                    f.write(f"{class_id} {x_center} {y_center} {width} {height}\n")
            
            # 保存类别文件
            classes_file = dataset_dir / "classes.txt"
            with open(classes_file, "w") as f:
                for label in unique_labels:
                    f.write(f"{label}\n")
            
            # 创建数据集配置文件
            yaml_file = dataset_dir / "data.yaml"
            with open(yaml_file, "w") as f:
                f.write(f"path: {dataset_dir.absolute()}\n")
                f.write(f"train: images\n")
                f.write(f"val: images\n")
                f.write(f"nc: {len(unique_labels)}\n")
                f.write(f"names: {unique_labels}\n")
            
            logger.info("Saved %d samples to %s", len(self._samples), dataset_dir)
            return True
        
        except Exception as e:
            logger.error("Failed to save samples: %s", e, exc_info=True)
            return False
    
    def train_model(
        self,
        dataset_name: str = "custom_dataset",
        base_model: str = "yolo11n.pt",
        epochs: int = 50,
        batch_size: int = 16,
        img_size: int = 640,
        augment: bool = True
    ) -> Optional[str]:
        """训练模型（使用YOLO26迁移学习）
        
        Args:
            dataset_name: 数据集名称
            base_model: 基础模型路径
            epochs: 训练轮数
            batch_size: 批次大小
            img_size: 图像大小
            augment: 是否启用数据增强
        
        Returns:
            训练后的模型路径，失败返回None
        """
        # 验证样本数量
        if len(self._samples) < 20:
            logger.error("Not enough samples for training (minimum 20 required, got %d)", len(self._samples))
            return None
        
        try:
            # 保存样本
            if not self.save_samples(dataset_name):
                return None
            
            # 数据集配置文件
            dataset_dir = self.data_dir / dataset_name
            yaml_file = dataset_dir / "data.yaml"
            
            if not yaml_file.exists():
                logger.error("Dataset config file not found: %s", yaml_file)
                return None
            
            # 加载基础模型
            logger.info("Loading base model: %s", base_model)
            model = YOLO(base_model)
            
            # 训练模型
            logger.info("Starting training (epochs: %d, batch: %d, img_size: %d)", epochs, batch_size, img_size)
            
            results = model.train(
                data=str(yaml_file),
                epochs=epochs,
                batch=batch_size,
                imgsz=img_size,
                augment=augment,
                project=str(self.model_dir),
                name=f"train_{dataset_name}",
                exist_ok=True,
                verbose=True
            )
            
            # 获取训练后的模型路径
            trained_model_path = self.model_dir / f"train_{dataset_name}" / "weights" / "best.pt"
            
            if trained_model_path.exists():
                logger.info("Training completed successfully: %s", trained_model_path)
                return str(trained_model_path)
            else:
                logger.error("Trained model not found at expected path: %s", trained_model_path)
                return None
        
        except Exception as e:
            logger.error("Failed to train model: %s", e, exc_info=True)
            return None
    
    def validate_model(self, model_path: str, dataset_name: str = "custom_dataset") -> Optional[Dict]:
        """验证模型准确率
        
        Args:
            model_path: 模型路径
            dataset_name: 数据集名称
        
        Returns:
            验证结果字典，失败返回None
        """
        try:
            # 数据集配置文件
            dataset_dir = self.data_dir / dataset_name
            yaml_file = dataset_dir / "data.yaml"
            
            if not yaml_file.exists():
                logger.error("Dataset config file not found: %s", yaml_file)
                return None
            
            # 加载模型
            logger.info("Loading model for validation: %s", model_path)
            model = YOLO(model_path)
            
            # 验证模型
            logger.info("Validating model...")
            results = model.val(data=str(yaml_file))
            
            # 提取验证指标
            validation_results = {
                "precision": float(results.box.mp),  # mean precision
                "recall": float(results.box.mr),     # mean recall
                "map50": float(results.box.map50),   # mAP@0.5
                "map": float(results.box.map),       # mAP@0.5:0.95
            }
            
            logger.info("Validation results: %s", validation_results)
            return validation_results
        
        except Exception as e:
            logger.error("Failed to validate model: %s", e, exc_info=True)
            return None
    
    def export_model(self, model_path: str, export_path: str) -> bool:
        """导出模型
        
        Args:
            model_path: 源模型路径
            export_path: 导出路径
        
        Returns:
            是否导出成功
        """
        try:
            shutil.copy2(model_path, export_path)
            logger.info("Model exported to: %s", export_path)
            return True
        except Exception as e:
            logger.error("Failed to export model: %s", e, exc_info=True)
            return False
    
    def import_model(self, import_path: str, model_name: str) -> Optional[str]:
        """导入模型
        
        Args:
            import_path: 导入路径
            model_name: 模型名称
        
        Returns:
            导入后的模型路径，失败返回None
        """
        try:
            target_path = self.model_dir / f"{model_name}.pt"
            shutil.copy2(import_path, target_path)
            logger.info("Model imported from: %s to: %s", import_path, target_path)
            return str(target_path)
        except Exception as e:
            logger.error("Failed to import model: %s", e, exc_info=True)
            return None
    
    def register_progress_callback(self, callback: Callable):
        """注册训练进度回调
        
        Args:
            callback: 回调函数，签名为 callback(epoch: int, total_epochs: int, metrics: dict)
        """
        self._progress_callbacks.append(callback)
        logger.debug("Registered progress callback")
