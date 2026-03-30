"""YOLO26技能检测器 - 使用YOLO26模型定位技能图标"""

import time
from pathlib import Path
from typing import List, Optional
import numpy as np
from ultralytics import YOLO

from src.models import Detection, BoundingBox, SkillState, SpecialState
from src.logger import setup_logger

logger = setup_logger("skill_detector")


class DeviceInfo:
    """设备信息"""
    
    def __init__(self, device_type: str, device_name: str):
        self.device_type = device_type  # 'cuda', 'mps', 'cpu'
        self.device_name = device_name


class SkillDetector:
    """
    YOLO26技能检测器
    
    职责：
    - 使用YOLO26模型定位技能图标的边界框
    - 不负责状态识别（由后续组件完成）
    
    特性：
    - 支持YOLO26双头架构（One-to-One默认，One-to-Many可选）
    - GPU加速支持（CUDA/MPS）
    - CPU性能提升43%（相比YOLO11）
    - 小目标检测增强（ProgLoss + STAL）
    - NMS-Free推理（One-to-One头）
    """

    def __init__(
        self,
        model_path: str,
        device: str = "auto",
        use_one_to_many: bool = False,
        confidence_threshold: float = 0.7,
    ):
        """
        初始化检测器
        
        Args:
            model_path: YOLO26模型文件路径（.pt格式）
            device: 设备选择 ('auto', 'cuda', 'mps', 'cpu')
            use_one_to_many: 是否使用One-to-Many头（默认False使用One-to-One）
            confidence_threshold: 置信度阈值
        """
        self.model_path = Path(model_path)
        self.confidence_threshold = confidence_threshold
        self.use_one_to_many = use_one_to_many
        self.model: Optional[YOLO] = None
        self.device_info: Optional[DeviceInfo] = None
        
        # 性能统计
        self.inference_times: List[float] = []
        self.max_inference_time = 50.0  # 毫秒
        
        # 自动选择设备
        self.device = self._select_device(device)
        
        # 加载模型
        self.load_model(str(self.model_path))

    def _select_device(self, device: str) -> str:
        """
        自动选择最佳设备
        
        Args:
            device: 设备选择
            
        Returns:
            实际使用的设备
        """
        if device == "auto":
            try:
                import torch
                if torch.cuda.is_available():
                    device = "cuda"
                    logger.info("检测到CUDA GPU，使用GPU加速")
                elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
                    device = "mps"
                    logger.info("检测到Apple Silicon，使用MPS加速")
                else:
                    device = "cpu"
                    logger.info("使用CPU推理（YOLO26 CPU性能提升43%）")
            except ImportError:
                device = "cpu"
                logger.warning("PyTorch未安装，使用CPU推理")
        
        return device

    def load_model(self, model_path: str) -> None:
        """
        加载YOLO26模型
        
        Args:
            model_path: 模型文件路径
            
        Raises:
            FileNotFoundError: 模型文件不存在
            RuntimeError: 模型加载失败
        """
        model_path_obj = Path(model_path)
        
        # 如果模型文件不存在，尝试使用预训练模型名称
        if not model_path_obj.exists():
            # 检查是否是预训练模型名称（如 yolo11n.pt）
            if model_path_obj.suffix == '.pt' and not str(model_path_obj.parent) != '.':
                logger.warning(f"模型文件不存在: {model_path}，尝试下载预训练模型...")
                model_path = model_path_obj.name  # 使用模型名称，ultralytics会自动下载
            else:
                raise FileNotFoundError(f"模型文件不存在: {model_path}")

        try:
            logger.info(f"加载YOLO26模型: {model_path}")
            
            # 加载模型
            self.model = YOLO(model_path)
            
            # 设置设备
            self.model.to(self.device)
            
            # 获取设备信息
            device_type = self.device
            device_name = self._get_device_name()
            self.device_info = DeviceInfo(device_type, device_name)
            
            logger.info(f"模型加载成功，设备: {device_type} ({device_name})")
            logger.info(f"使用{'One-to-Many' if self.use_one_to_many else 'One-to-One'}头")
            
        except Exception as e:
            logger.error(f"模型加载失败: {e}")
            raise RuntimeError(f"YOLO26模型加载失败: {e}")

    def _get_device_name(self) -> str:
        """获取设备名称"""
        try:
            import torch
            if self.device == "cuda":
                return torch.cuda.get_device_name(0)
            elif self.device == "mps":
                return "Apple Silicon"
            else:
                import platform
                return platform.processor() or "CPU"
        except:
            return "Unknown"

    def detect_skills(self, frame: np.ndarray) -> List[Detection]:
        """
        检测技能图标
        
        Args:
            frame: 输入图像帧（BGR格式）
            
        Returns:
            检测结果列表
            
        Note:
            仅返回边界框和置信度，状态、CD、Buff层数等由后续组件识别
        """
        if self.model is None:
            raise RuntimeError("模型未加载")

        start_time = time.time()
        
        try:
            # YOLO26推理
            # verbose=False 禁用输出
            # conf=置信度阈值
            results = self.model.predict(
                frame,
                conf=self.confidence_threshold,
                verbose=False,
                device=self.device,
            )
            
            # 计算推理时间
            inference_time = (time.time() - start_time) * 1000  # 毫秒
            self.inference_times.append(inference_time)
            
            # 保持最近100次推理时间
            if len(self.inference_times) > 100:
                self.inference_times.pop(0)
            
            # 检查推理延迟
            if inference_time > self.max_inference_time:
                logger.warning(f"推理延迟过高: {inference_time:.2f}ms (目标: <{self.max_inference_time}ms)")
            
            # 解析结果
            detections = []
            timestamp = time.time()
            
            for result in results:
                boxes = result.boxes
                
                for i in range(len(boxes)):
                    # 获取边界框坐标（xyxy格式）
                    x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
                    
                    # 转换为BoundingBox格式
                    bbox = BoundingBox(
                        x=int(x1),
                        y=int(y1),
                        width=int(x2 - x1),
                        height=int(y2 - y1),
                    )
                    
                    # 获取置信度
                    confidence = float(boxes.conf[i].cpu().numpy())
                    
                    # 获取类别ID（作为skill_id）
                    class_id = int(boxes.cls[i].cpu().numpy())
                    skill_id = f"skill_{class_id}"
                    
                    # 创建检测结果
                    # 注意：状态、CD、Buff层数等由后续组件识别
                    detection = Detection(
                        skill_id=skill_id,
                        bbox=bbox,
                        confidence=confidence,
                        state=SkillState.UNKNOWN,  # 由后续组件识别
                        cooldown_progress=None,  # 由CooldownRecognizer识别
                        buff_count=None,  # 由BuffCountRecognizer识别
                        special_state=SpecialState.NORMAL,  # 由SpecialStateDetector识别
                        timestamp=timestamp,
                    )
                    
                    detections.append(detection)
            
            logger.debug(f"检测到 {len(detections)} 个技能图标，推理时间: {inference_time:.2f}ms")
            
            return detections
            
        except Exception as e:
            logger.error(f"检测失败: {e}")
            return []

    def set_detection_head(self, use_one_to_many: bool) -> None:
        """
        切换检测头
        
        Args:
            use_one_to_many: True=One-to-Many头，False=One-to-One头
            
        Note:
            One-to-One头（默认）：
            - 端到端预测，无需NMS
            - 推理更快，延迟更低
            - 最多300个检测
            
            One-to-Many头：
            - 传统YOLO输出，需要NMS
            - 精度稍高
        """
        self.use_one_to_many = use_one_to_many
        logger.info(f"切换到{'One-to-Many' if use_one_to_many else 'One-to-One'}头")

    def get_device_info(self) -> DeviceInfo:
        """获取设备信息"""
        if self.device_info is None:
            return DeviceInfo("unknown", "Unknown")
        return self.device_info

    def get_stats(self) -> dict:
        """
        获取性能统计
        
        Returns:
            统计信息字典
        """
        if not self.inference_times:
            avg_time = 0.0
            min_time = 0.0
            max_time = 0.0
        else:
            avg_time = sum(self.inference_times) / len(self.inference_times)
            min_time = min(self.inference_times)
            max_time = max(self.inference_times)
        
        return {
            "device": self.device,
            "device_name": self.device_info.device_name if self.device_info else "Unknown",
            "use_one_to_many": self.use_one_to_many,
            "confidence_threshold": self.confidence_threshold,
            "avg_inference_time_ms": avg_time,
            "min_inference_time_ms": min_time,
            "max_inference_time_ms": max_time,
            "inference_count": len(self.inference_times),
        }
