"""区域数据模型"""

from dataclasses import dataclass


@dataclass
class Region:
    """屏幕区域"""

    left: int
    top: int
    width: int
    height: int
