"""条件评估器 - 评估宏脚本的触发条件"""

import time
from typing import Dict, Optional, Any, List
from collections import deque

from src.models.macro_script import (
    Condition,
    ConditionType,
    LogicalOperator,
    ComparisonOperator
)
from src.state import GameStateManager
from src.models.skill_state import SkillState
from src.logger import get_logger

logger = get_logger(__name__)


class ConditionEvaluator:
    """条件评估器
    
    负责：
    - 递归评估条件树（支持AND/OR/NOT逻辑运算符）
    - 支持所有条件类型（技能就绪、CD比较、时间条件、序列条件等）
    - 管理时间条件的计时器
    - 管理序列条件的状态机
    - 条件评估结果缓存优化
    """
    
    def __init__(self, game_state_manager: GameStateManager):
        """初始化条件评估器
        
        Args:
            game_state_manager: 游戏状态管理器
        """
        self.game_state_manager = game_state_manager
        
        # 时间条件计时器
        # key: (script_id, condition_id), value: start_time
        self._timers: Dict[tuple, float] = {}
        
        # 序列条件状态机
        # key: (script_id, condition_id), value: deque of (skill_id, timestamp)
        self._sequences: Dict[tuple, deque] = {}
        
        # 条件评估缓存（避免重复评估）
        # key: (condition_hash, timestamp), value: result
        self._cache: Dict[tuple, bool] = {}
        self._cache_ttl = 0.05  # 缓存有效期50ms
        
        logger.info("ConditionEvaluator initialized")
    
    def evaluate(
        self,
        condition: Condition,
        script_id: str,
        condition_id: Optional[str] = None
    ) -> bool:
        """评估条件
        
        Args:
            condition: 条件对象
            script_id: 脚本ID（用于计时器和状态机管理）
            condition_id: 条件ID（用于计时器和状态机管理）
        
        Returns:
            条件是否满足
        """
        if condition_id is None:
            condition_id = "root"
        
        # 检查缓存
        cache_key = (id(condition), int(time.time() * 20))  # 50ms精度
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        # 评估条件
        result = self._evaluate_internal(condition, script_id, condition_id)
        
        # 缓存结果
        self._cache[cache_key] = result
        
        # 清理过期缓存
        self._cleanup_cache()
        
        return result
    
    def _evaluate_internal(
        self,
        condition: Condition,
        script_id: str,
        condition_id: str
    ) -> bool:
        """内部评估方法（递归）"""
        # 复合条件（有逻辑运算符）
        if condition.operator:
            return self._evaluate_composite(condition, script_id, condition_id)
        
        # 叶子条件
        return self._evaluate_leaf(condition, script_id, condition_id)
    
    def _evaluate_composite(
        self,
        condition: Condition,
        script_id: str,
        condition_id: str
    ) -> bool:
        """评估复合条件（AND/OR/NOT）"""
        if not condition.sub_conditions:
            logger.warning("Composite condition has no sub-conditions")
            return False
        
        operator = condition.operator
        
        if operator == LogicalOperator.AND:
            # 所有子条件都必须满足
            for i, sub_cond in enumerate(condition.sub_conditions):
                sub_id = f"{condition_id}.and.{i}"
                if not self._evaluate_internal(sub_cond, script_id, sub_id):
                    return False
            return True
        
        elif operator == LogicalOperator.OR:
            # 至少一个子条件满足
            for i, sub_cond in enumerate(condition.sub_conditions):
                sub_id = f"{condition_id}.or.{i}"
                if self._evaluate_internal(sub_cond, script_id, sub_id):
                    return True
            return False
        
        elif operator == LogicalOperator.NOT:
            # 取反第一个子条件
            sub_id = f"{condition_id}.not"
            return not self._evaluate_internal(condition.sub_conditions[0], script_id, sub_id)
        
        else:
            logger.error("Unknown logical operator: %s", operator)
            return False
    
    def _evaluate_leaf(
        self,
        condition: Condition,
        script_id: str,
        condition_id: str
    ) -> bool:
        """评估叶子条件"""
        cond_type = condition.type
        
        if cond_type == ConditionType.SKILL_READY:
            return self._evaluate_skill_ready(condition)
        
        elif cond_type == ConditionType.SKILL_COOLDOWN:
            return self._evaluate_skill_cooldown(condition)
        
        elif cond_type == ConditionType.CD_LESS_THAN:
            return self._evaluate_cd_comparison(condition, ComparisonOperator.LESS_THAN)
        
        elif cond_type == ConditionType.CD_GREATER_THAN:
            return self._evaluate_cd_comparison(condition, ComparisonOperator.GREATER_THAN)
        
        elif cond_type == ConditionType.TIME_ELAPSED:
            return self._evaluate_time_elapsed(condition, script_id, condition_id)
        
        elif cond_type == ConditionType.SKILL_SEQUENCE:
            return self._evaluate_skill_sequence(condition, script_id, condition_id)
        
        elif cond_type == ConditionType.CUSTOM_ELEMENT:
            return self._evaluate_custom_element(condition)
        
        else:
            logger.error("Unknown condition type: %s", cond_type)
            return False
    
    def _evaluate_skill_ready(self, condition: Condition) -> bool:
        """评估技能就绪条件"""
        if not condition.skill_id:
            return False
        
        state = self.game_state_manager.get_skill_state(condition.skill_id)
        return state == SkillState.READY
    
    def _evaluate_skill_cooldown(self, condition: Condition) -> bool:
        """评估技能冷却条件"""
        if not condition.skill_id:
            return False
        
        state = self.game_state_manager.get_skill_state(condition.skill_id)
        return state == SkillState.COOLDOWN
    
    def _evaluate_cd_comparison(
        self,
        condition: Condition,
        comparison: ComparisonOperator
    ) -> bool:
        """评估CD比较条件"""
        if not condition.skill_id or condition.value is None:
            return False
        
        cd_progress = self.game_state_manager.get_cooldown(condition.skill_id)
        if cd_progress is None:
            return False
        
        threshold = float(condition.value)
        
        if comparison == ComparisonOperator.LESS_THAN:
            return cd_progress < threshold
        elif comparison == ComparisonOperator.GREATER_THAN:
            return cd_progress > threshold
        elif comparison == ComparisonOperator.LESS_EQUAL:
            return cd_progress <= threshold
        elif comparison == ComparisonOperator.GREATER_EQUAL:
            return cd_progress >= threshold
        elif comparison == ComparisonOperator.EQUAL:
            return abs(cd_progress - threshold) < 0.01
        elif comparison == ComparisonOperator.NOT_EQUAL:
            return abs(cd_progress - threshold) >= 0.01
        
        return False
    
    def _evaluate_time_elapsed(
        self,
        condition: Condition,
        script_id: str,
        condition_id: str
    ) -> bool:
        """评估时间流逝条件
        
        检查从计时器启动到现在是否已经过了指定时间
        """
        if condition.value is None:
            return False
        
        timer_key = (script_id, condition_id)
        elapsed_threshold = float(condition.value)  # 秒
        
        # 如果计时器不存在，启动计时器
        if timer_key not in self._timers:
            self._timers[timer_key] = time.time()
            return False
        
        # 检查是否已经过了指定时间
        elapsed = time.time() - self._timers[timer_key]
        if elapsed >= elapsed_threshold:
            # 重置计时器（用于下次触发）
            self._timers[timer_key] = time.time()
            return True
        
        return False
    
    def _evaluate_skill_sequence(
        self,
        condition: Condition,
        script_id: str,
        condition_id: str
    ) -> bool:
        """评估技能序列条件
        
        检查技能是否按照指定顺序使用
        condition.value 应该是技能ID列表，例如 ["skill1", "skill2", "skill3"]
        """
        if condition.value is None or not isinstance(condition.value, list):
            return False
        
        sequence_key = (script_id, condition_id)
        expected_sequence: List[str] = condition.value
        
        # 初始化序列状态机
        if sequence_key not in self._sequences:
            self._sequences[sequence_key] = deque(maxlen=len(expected_sequence))
        
        sequence_state = self._sequences[sequence_key]
        
        # 检查所有技能的使用情况
        for skill_id in self.game_state_manager.get_all_skill_ids():
            skill_info = self.game_state_manager.get_skill_info(skill_id)
            if skill_info and skill_info.last_used:
                # 检查是否是新的使用记录
                if not sequence_state or skill_info.last_used > sequence_state[-1][1]:
                    sequence_state.append((skill_id, skill_info.last_used))
        
        # 检查序列是否匹配
        if len(sequence_state) < len(expected_sequence):
            return False
        
        # 获取最近的N个技能使用记录
        recent_skills = [skill_id for skill_id, _ in list(sequence_state)[-len(expected_sequence):]]
        
        # 检查是否匹配期望序列
        if recent_skills == expected_sequence:
            # 清空状态机（用于下次触发）
            sequence_state.clear()
            return True
        
        return False
    
    def _evaluate_custom_element(self, condition: Condition) -> bool:
        """评估自定义元素条件
        
        检查自定义元素的状态（由用户训练的特殊元素）
        """
        # TODO: 实现自定义元素状态检查
        # 需要从GameState.custom_elements中查询
        logger.warning("Custom element condition not yet implemented")
        return False
    
    def reset_timer(self, script_id: str, condition_id: str):
        """重置计时器
        
        Args:
            script_id: 脚本ID
            condition_id: 条件ID
        """
        timer_key = (script_id, condition_id)
        if timer_key in self._timers:
            del self._timers[timer_key]
    
    def reset_sequence(self, script_id: str, condition_id: str):
        """重置序列状态机
        
        Args:
            script_id: 脚本ID
            condition_id: 条件ID
        """
        sequence_key = (script_id, condition_id)
        if sequence_key in self._sequences:
            self._sequences[sequence_key].clear()
    
    def reset_all(self):
        """重置所有计时器和状态机"""
        self._timers.clear()
        self._sequences.clear()
        self._cache.clear()
        logger.info("Reset all timers and sequences")
    
    def _cleanup_cache(self):
        """清理过期缓存"""
        # 简单策略：当缓存超过1000项时清空
        if len(self._cache) > 1000:
            self._cache.clear()
    
    def parse_condition(self, condition_str: str) -> Optional[Condition]:
        """解析条件字符串（简单DSL）
        
        示例：
        - "skill_ready:skill1"
        - "cd_less_than:skill1:0.5"
        - "time_elapsed:5.0"
        
        Args:
            condition_str: 条件字符串
        
        Returns:
            Condition对象，解析失败返回None
        """
        try:
            parts = condition_str.split(":")
            cond_type_str = parts[0]
            
            if cond_type_str == "skill_ready":
                return Condition(
                    type=ConditionType.SKILL_READY,
                    skill_id=parts[1]
                )
            
            elif cond_type_str == "skill_cooldown":
                return Condition(
                    type=ConditionType.SKILL_COOLDOWN,
                    skill_id=parts[1]
                )
            
            elif cond_type_str == "cd_less_than":
                return Condition(
                    type=ConditionType.CD_LESS_THAN,
                    skill_id=parts[1],
                    value=float(parts[2])
                )
            
            elif cond_type_str == "cd_greater_than":
                return Condition(
                    type=ConditionType.CD_GREATER_THAN,
                    skill_id=parts[1],
                    value=float(parts[2])
                )
            
            elif cond_type_str == "time_elapsed":
                return Condition(
                    type=ConditionType.TIME_ELAPSED,
                    value=float(parts[1])
                )
            
            else:
                logger.error("Unknown condition type in string: %s", cond_type_str)
                return None
        
        except Exception as e:
            logger.error("Failed to parse condition string '%s': %s", condition_str, e)
            return None
