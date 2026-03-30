"""宏脚本数据模型"""

import json
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Dict, List, Optional, Any


class ConditionType(Enum):
    """条件类型枚举"""

    SKILL_READY = "skill_ready"
    SKILL_COOLDOWN = "skill_cooldown"
    CD_LESS_THAN = "cd_less_than"
    CD_GREATER_THAN = "cd_greater_than"
    TIME_ELAPSED = "time_elapsed"
    SKILL_SEQUENCE = "skill_sequence"
    CUSTOM_ELEMENT = "custom_element"
    COMPOSITE = "composite"  # 复合条件


class LogicalOperator(Enum):
    """逻辑运算符枚举"""

    AND = "and"
    OR = "or"
    NOT = "not"


class ComparisonOperator(Enum):
    """比较运算符枚举"""

    LESS_THAN = "<"
    GREATER_THAN = ">"
    LESS_EQUAL = "<="
    GREATER_EQUAL = ">="
    EQUAL = "=="
    NOT_EQUAL = "!="


@dataclass
class Condition:
    """条件"""

    type: ConditionType
    operator: Optional[LogicalOperator] = None  # None表示叶子节点
    sub_conditions: Optional[List["Condition"]] = None  # 子条件（用于复合条件）

    # 叶子条件参数
    skill_id: Optional[str] = None
    comparison: Optional[ComparisonOperator] = None
    value: Optional[Any] = None


class ActionType(Enum):
    """动作类型枚举"""

    KEY_PRESS = "key_press"  # 参数: key, duration_ms
    KEY_RELEASE = "key_release"  # 参数: key
    MOUSE_CLICK = "mouse_click"  # 参数: x, y, button
    DELAY = "delay"  # 参数: milliseconds
    SEQUENCE = "sequence"  # 参数: actions (嵌套动作列表)
    LOOP = "loop"  # 参数: actions, count


@dataclass
class Action:
    """动作"""

    type: ActionType
    parameters: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MacroScript:
    """宏脚本"""

    id: str  # 脚本唯一ID
    name: str  # 脚本名称
    enabled: bool  # 是否启用
    priority: int  # 优先级（数字越大越优先）
    conditions: Condition  # 触发条件（根节点）
    actions: List[Action]  # 动作序列
    cooldown_ms: int = 0  # 脚本自身冷却时间
    last_executed: Optional[float] = None  # 上次执行时间


    def to_dict(self) -> Dict[str, Any]:
        """序列化为字典
        
        Returns:
            字典表示
        """
        return {
            "id": self.id,
            "name": self.name,
            "enabled": self.enabled,
            "priority": self.priority,
            "conditions": _condition_to_dict(self.conditions),
            "actions": [_action_to_dict(action) for action in self.actions],
            "cooldown_ms": self.cooldown_ms,
            "last_executed": self.last_executed
        }
    
    def to_json(self) -> str:
        """序列化为JSON字符串
        
        Returns:
            JSON字符串
        """
        return json.dumps(self.to_dict(), indent=2, ensure_ascii=False)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MacroScript":
        """从字典反序列化
        
        Args:
            data: 字典数据
        
        Returns:
            MacroScript对象
        """
        return cls(
            id=data["id"],
            name=data["name"],
            enabled=data["enabled"],
            priority=data["priority"],
            conditions=_condition_from_dict(data["conditions"]),
            actions=[_action_from_dict(action) for action in data["actions"]],
            cooldown_ms=data.get("cooldown_ms", 0),
            last_executed=data.get("last_executed")
        )
    
    @classmethod
    def from_json(cls, json_str: str) -> "MacroScript":
        """从JSON字符串反序列化
        
        Args:
            json_str: JSON字符串
        
        Returns:
            MacroScript对象
        """
        data = json.loads(json_str)
        return cls.from_dict(data)


def _condition_to_dict(condition: Condition) -> Dict[str, Any]:
    """条件序列化为字典（内部辅助函数）"""
    result = {
        "type": condition.type.value
    }
    
    if condition.operator:
        result["operator"] = condition.operator.value
    
    if condition.sub_conditions:
        result["sub_conditions"] = [_condition_to_dict(c) for c in condition.sub_conditions]
    
    if condition.skill_id:
        result["skill_id"] = condition.skill_id
    
    if condition.comparison:
        result["comparison"] = condition.comparison.value
    
    if condition.value is not None:
        result["value"] = condition.value
    
    return result


def _condition_from_dict(data: Dict[str, Any]) -> Condition:
    """从字典反序列化条件（内部辅助函数）"""
    return Condition(
        type=ConditionType(data["type"]),
        operator=LogicalOperator(data["operator"]) if "operator" in data else None,
        sub_conditions=[_condition_from_dict(c) for c in data.get("sub_conditions", [])],
        skill_id=data.get("skill_id"),
        comparison=ComparisonOperator(data["comparison"]) if "comparison" in data else None,
        value=data.get("value")
    )


def _action_to_dict(action: Action) -> Dict[str, Any]:
    """动作序列化为字典（内部辅助函数）"""
    return {
        "type": action.type.value,
        "parameters": action.parameters
    }


def _action_from_dict(data: Dict[str, Any]) -> Action:
    """从字典反序列化动作（内部辅助函数）"""
    return Action(
        type=ActionType(data["type"]),
        parameters=data.get("parameters", {})
    )
