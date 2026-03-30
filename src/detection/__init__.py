"""检测模块"""

from .screen_capture import ScreenCapture
from .skill_detector import SkillDetector, DeviceInfo
from .cooldown_recognizer import CooldownRecognizer
from .buff_count_recognizer import BuffCountRecognizer
from .special_state_detector import SpecialStateDetector

__all__ = [
    "ScreenCapture",
    "SkillDetector",
    "DeviceInfo",
    "CooldownRecognizer",
    "BuffCountRecognizer",
    "SpecialStateDetector",
]
