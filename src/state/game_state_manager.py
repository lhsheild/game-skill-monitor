"""游戏状态管理器 - 管理和查询游戏技能状态"""

import time
import threading
from collections import deque
from typing import Dict, Optional, List, Callable
from dataclasses import replace

from src.models.game_state import GameState, SkillInfo
from src.models.skill_state import SkillState, SpecialState
from src.models.detection import Detection, BoundingBox
from src.logger import get_logger

logger = get_logger(__name__)


class GameStateManager:
    """游戏状态管理器
    
    负责：
    - 存储和更新当前游戏状态（技能状态、CD、Buff层数、特殊状态）
    - 提供线程安全的状态查询接口
    - 维护状态历史记录（过去10秒）
    - 触发状态变更事件通知
    """
    
    def __init__(self, history_duration: float = 10.0):
        """初始化游戏状态管理器
        
        Args:
            history_duration: 历史记录保留时长（秒）
        """
        self.history_duration = history_duration
        
        # 当前状态
        self._current_state = GameState(timestamp=time.time())
        
        # 状态历史（循环缓冲区）
        self._state_history: deque[GameState] = deque(maxlen=1000)  # 假设10秒内最多1000个快照
        
        # 线程锁（保证线程安全）
        self._lock = threading.RLock()
        
        # 状态变更事件监听器
        # key: 事件类型, value: 回调函数列表
        self._listeners: Dict[str, List[Callable]] = {
            "state_changed": [],
            "cooldown_changed": [],
            "buff_changed": [],
            "special_state_changed": []
        }
        
        logger.info("GameStateManager initialized with history duration: %.1fs", history_duration)
    
    def update_skill_state(
        self,
        skill_id: str,
        state: Optional[SkillState] = None,
        cooldown_progress: Optional[float] = None,
        buff_count: Optional[int] = None,
        special_state: Optional[SpecialState] = None,
        position: Optional[BoundingBox] = None
    ):
        """更新技能状态
        
        Args:
            skill_id: 技能唯一标识
            state: 技能状态
            cooldown_progress: CD进度 [0, 1]
            buff_count: Buff层数
            special_state: 特殊状态
            position: 屏幕位置
        """
        with self._lock:
            current_time = time.time()
            
            # 获取或创建技能信息
            if skill_id not in self._current_state.skills:
                self._current_state.skills[skill_id] = SkillInfo(
                    state=SkillState.UNKNOWN,
                    cooldown_progress=None,
                    buff_count=None,
                    special_state=SpecialState.NORMAL,
                    last_used=None,
                    position=None
                )
            
            skill_info = self._current_state.skills[skill_id]
            old_state = skill_info.state
            old_cooldown = skill_info.cooldown_progress
            old_buff = skill_info.buff_count
            old_special = skill_info.special_state
            
            # 更新字段
            if state is not None:
                skill_info.state = state
            if cooldown_progress is not None:
                skill_info.cooldown_progress = cooldown_progress
            if buff_count is not None:
                skill_info.buff_count = buff_count
            if special_state is not None:
                skill_info.special_state = special_state
            if position is not None:
                skill_info.position = position
            
            # 检测技能使用（从CD状态变为READY或从READY变为COOLDOWN）
            if old_state == SkillState.READY and skill_info.state == SkillState.COOLDOWN:
                skill_info.last_used = current_time
            
            # 更新时间戳
            self._current_state.timestamp = current_time
            
            # 触发事件
            if state is not None and old_state != state:
                self._notify_listeners("state_changed", skill_id, old_state, state)
            if cooldown_progress is not None and old_cooldown != cooldown_progress:
                self._notify_listeners("cooldown_changed", skill_id, old_cooldown, cooldown_progress)
            if buff_count is not None and old_buff != buff_count:
                self._notify_listeners("buff_changed", skill_id, old_buff, buff_count)
            if special_state is not None and old_special != special_state:
                self._notify_listeners("special_state_changed", skill_id, old_special, special_state)
    
    def update_from_detection(self, detection: Detection):
        """从检测结果更新状态
        
        Args:
            detection: 检测结果对象
        """
        self.update_skill_state(
            skill_id=detection.skill_id,
            state=detection.state,
            cooldown_progress=detection.cooldown_progress,
            buff_count=detection.buff_count,
            special_state=detection.special_state,
            position=detection.bbox
        )
    
    def get_skill_state(self, skill_id: str) -> Optional[SkillState]:
        """查询技能状态
        
        Args:
            skill_id: 技能ID
        
        Returns:
            技能状态，如果不存在返回None
        """
        with self._lock:
            if skill_id in self._current_state.skills:
                return self._current_state.skills[skill_id].state
            return None
    
    def get_cooldown(self, skill_id: str) -> Optional[float]:
        """查询技能CD进度
        
        Args:
            skill_id: 技能ID
        
        Returns:
            CD进度 [0, 1]，如果不存在返回None
        """
        with self._lock:
            if skill_id in self._current_state.skills:
                return self._current_state.skills[skill_id].cooldown_progress
            return None
    
    def get_buff_count(self, skill_id: str) -> Optional[int]:
        """查询Buff层数
        
        Args:
            skill_id: 技能ID
        
        Returns:
            Buff层数，如果不存在返回None
        """
        with self._lock:
            if skill_id in self._current_state.skills:
                return self._current_state.skills[skill_id].buff_count
            return None
    
    def get_special_state(self, skill_id: str) -> Optional[SpecialState]:
        """查询特殊状态
        
        Args:
            skill_id: 技能ID
        
        Returns:
            特殊状态，如果不存在返回None
        """
        with self._lock:
            if skill_id in self._current_state.skills:
                return self._current_state.skills[skill_id].special_state
            return None
    
    def get_skill_info(self, skill_id: str) -> Optional[SkillInfo]:
        """查询完整技能信息
        
        Args:
            skill_id: 技能ID
        
        Returns:
            技能信息，如果不存在返回None
        """
        with self._lock:
            if skill_id in self._current_state.skills:
                # 返回副本，避免外部修改
                return replace(self._current_state.skills[skill_id])
            return None
    
    def get_state_snapshot(self) -> GameState:
        """获取当前完整状态快照
        
        Returns:
            当前游戏状态的深拷贝
        """
        with self._lock:
            # 创建深拷贝
            snapshot = GameState(
                timestamp=self._current_state.timestamp,
                skills={
                    skill_id: replace(skill_info)
                    for skill_id, skill_info in self._current_state.skills.items()
                },
                custom_elements=self._current_state.custom_elements.copy()
            )
            return snapshot
    
    def save_snapshot(self):
        """保存当前状态到历史记录
        
        应该定期调用（例如每100ms）以维护历史记录
        """
        with self._lock:
            snapshot = self.get_state_snapshot()
            self._state_history.append(snapshot)
            
            # 清理过期历史
            current_time = time.time()
            cutoff_time = current_time - self.history_duration
            
            # 从队列前端移除过期快照
            while self._state_history and self._state_history[0].timestamp < cutoff_time:
                self._state_history.popleft()
    
    def get_history(
        self,
        duration: Optional[float] = None,
        skill_id: Optional[str] = None
    ) -> List[GameState]:
        """获取历史状态
        
        Args:
            duration: 查询时长（秒），默认为全部历史
            skill_id: 只返回包含指定技能的快照，None表示返回所有
        
        Returns:
            历史状态列表（按时间升序）
        """
        with self._lock:
            current_time = time.time()
            cutoff_time = current_time - (duration if duration else self.history_duration)
            
            # 过滤历史记录
            history = []
            for snapshot in self._state_history:
                if snapshot.timestamp >= cutoff_time:
                    if skill_id is None or skill_id in snapshot.skills:
                        history.append(snapshot)
            
            return history
    
    def add_listener(self, event_type: str, callback: Callable):
        """添加状态变更事件监听器
        
        Args:
            event_type: 事件类型（state_changed, cooldown_changed, buff_changed, special_state_changed）
            callback: 回调函数，签名为 callback(skill_id, old_value, new_value)
        """
        with self._lock:
            if event_type in self._listeners:
                self._listeners[event_type].append(callback)
                logger.debug("Added listener for event: %s", event_type)
            else:
                logger.warning("Unknown event type: %s", event_type)
    
    def remove_listener(self, event_type: str, callback: Callable):
        """移除状态变更事件监听器
        
        Args:
            event_type: 事件类型
            callback: 回调函数
        """
        with self._lock:
            if event_type in self._listeners and callback in self._listeners[event_type]:
                self._listeners[event_type].remove(callback)
                logger.debug("Removed listener for event: %s", event_type)
    
    def _notify_listeners(self, event_type: str, skill_id: str, old_value, new_value):
        """通知监听器（内部方法）
        
        Args:
            event_type: 事件类型
            skill_id: 技能ID
            old_value: 旧值
            new_value: 新值
        """
        if event_type in self._listeners:
            for callback in self._listeners[event_type]:
                try:
                    callback(skill_id, old_value, new_value)
                except Exception as e:
                    logger.error("Error in listener callback: %s", e, exc_info=True)
    
    def clear_skill(self, skill_id: str):
        """清除指定技能的状态
        
        Args:
            skill_id: 技能ID
        """
        with self._lock:
            if skill_id in self._current_state.skills:
                del self._current_state.skills[skill_id]
                logger.debug("Cleared skill state: %s", skill_id)
    
    def clear_all(self):
        """清除所有状态"""
        with self._lock:
            self._current_state.skills.clear()
            self._current_state.custom_elements.clear()
            self._state_history.clear()
            logger.info("Cleared all game state")
    
    def get_all_skill_ids(self) -> List[str]:
        """获取所有已知技能ID
        
        Returns:
            技能ID列表
        """
        with self._lock:
            return list(self._current_state.skills.keys())
