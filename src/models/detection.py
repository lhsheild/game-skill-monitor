"""检测结果数据模型"""

from dataclasses import dataclass
from typing import Optional

from .skill_state import SkillState, SpecialState


@dataclass
class BoundingBox:
    """边界框"""

    x: int  # 左上角X坐标
    y: int  # 左上角Y坐标
    width: int  # 宽度
    height: int  # 高度


@dataclass
class Detection:
    """检测结果"""

    skill_id: str  # 技能唯一标识
    bbox: BoundingBox  # 边界框坐标（YOLO检测）
    confidence: float  # 置信度 [0, 1]
    state: SkillState  # 技能状态（由后续组件识别）
    cooldown_progress: Optional[float] = None  # CD进度 [0, 1]（OpenCV识别）
    buff_count: Optional[int] = None  # Buff层数（OCR识别）
    special_state: SpecialState = SpecialState.NORMAL  # 特殊状态（高亮/闪烁等）
    timestamp: float = 0.0  # 检测时间戳
