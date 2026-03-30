"""
游戏宏工具 - 核心数据模型

包含所有系统使用的数据类和枚举类型。
"""

from .skill_state import SkillState, SpecialState
from .detection import Detection, BoundingBox
from .region import Region
from .game_state import GameState, SkillInfo
from .macro_script import (
    MacroScript,
    Condition,
    ConditionType,
    LogicalOperator,
    ComparisonOperator,
    Action,
    ActionType,
)
from .config import Config
from .training_data import TrainingData, TrainingSample
from .execution_stats import ExecutionStats

__all__ = [
    # 枚举类型
    "SkillState",
    "SpecialState",
    "ConditionType",
    "LogicalOperator",
    "ComparisonOperator",
    "ActionType",
    # 检测相关
    "Detection",
    "BoundingBox",
    "Region",
    # 游戏状态
    "GameState",
    "SkillInfo",
    # 宏脚本
    "MacroScript",
    "Condition",
    "Action",
    # 配置
    "Config",
    # 训练数据
    "TrainingData",
    "TrainingSample",
    # 统计
    "ExecutionStats",
]
