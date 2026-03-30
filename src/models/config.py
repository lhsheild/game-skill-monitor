"""配置数据模型"""

from dataclasses import dataclass
from typing import Optional

from .region import Region


@dataclass
class Config:
    """系统配置"""

    # 捕获配置
    capture_fps: int = 20
    capture_region: Optional[Region] = None
    game_window_title: str = "诛仙世界"

    # 检测配置
    model_path: str = "models/skills.pt"
    detection_confidence: float = 0.7
    use_gpu: bool = True
    yolo_version: str = "yolo26"  # YOLO版本标识
    yolo_use_one_to_many: bool = False  # 是否使用One-to-Many头（默认使用One-to-One）

    # CD识别配置
    cd_recognition_method: str = "mask"  # "mask" 或 "memory"
    memory_read_enabled: bool = False  # 内存读取功能（默认禁用）
    memory_read_warning_shown: bool = False  # 是否已显示风险警告
    mask_threshold: int = 100  # 遮罩二值化阈值

    # Buff层数识别配置
    buff_ocr_enabled: bool = True  # 是否启用Buff层数识别
    ocr_engine: str = "paddleocr"  # OCR引擎：paddleocr 或 easyocr
    ocr_confidence_threshold: float = 0.6  # OCR置信度阈值

    # 特殊状态检测配置
    special_state_enabled: bool = True  # 是否启用特殊状态检测
    blink_detection_frames: int = 5  # 闪烁检测需要的历史帧数
    highlight_threshold: int = 150  # 高亮检测亮度阈值

    # 宏引擎配置
    evaluation_rate_hz: int = 20
    max_action_delay_ms: int = 10

    # 输入随机化配置
    randomization_enabled: bool = True
    delay_variance_ms: int = 10

    # 性能配置
    max_cpu_percent: float = 15.0
    max_memory_mb: int = 500

    # 热键配置
    toggle_hotkey: str = "F9"
    pause_hotkey: str = "F10"

    # 日志配置
    log_level: str = "INFO"
    log_file: str = "logs/macro.log"
