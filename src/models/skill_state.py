"""技能状态枚举类型"""

from enum import Enum


class SkillState(Enum):
    """技能状态枚举"""

    READY = "ready"  # 技能可用
    COOLDOWN = "cooldown"  # 冷却中
    UNAVAILABLE = "unavailable"  # 不可用（如蓝量不足）
    UNKNOWN = "unknown"  # 未知状态


class SpecialState(Enum):
    """特殊状态枚举"""

    NORMAL = "normal"  # 正常状态
    HIGHLIGHTED = "highlighted"  # 高亮（技能可用/强化）
    BLINKING = "blinking"  # 闪烁（特殊触发条件）
    GLOWING = "glowing"  # 发光（能量充满）
    COLOR_SHIFTED = "color_shifted"  # 颜色变化（状态改变）
