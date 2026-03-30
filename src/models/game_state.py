"""游戏状态数据模型"""

from dataclasses import dataclass, field
from typing import Dict, Optional

from .skill_state import SkillState, SpecialState
from .detection import BoundingBox


@dataclass
class SkillInfo:
    """技能信息"""

    state: SkillState
    cooldown_progress: Optional[float] = None  # CD进度 [0, 1]
    buff_count: Optional[int] = None  # Buff层数
    special_state: SpecialState = SpecialState.NORMAL  # 特殊状态
    last_used: Optional[float] = None  # 上次使用时间戳
    position: Optional[BoundingBox] = None  # 屏幕位置


@dataclass
class GameState:
    """游戏状态"""

    timestamp: float  # 状态时间戳
    skills: Dict[str, SkillInfo] = field(default_factory=dict)  # 技能ID -> 技能信息
    custom_elements: Dict[str, any] = field(default_factory=dict)  # 自定义元素状态
