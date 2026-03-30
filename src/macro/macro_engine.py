"""宏引擎 - 宏脚本执行的主控制器"""

import time
import threading
from typing import Dict, List, Optional
from dataclasses import dataclass

from src.models.macro_script import MacroScript
from src.macro import ConditionEvaluator, ActionExecutor
from src.state import GameStateManager
from src.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ExecutionStats:
    """执行统计"""
    
    script_id: str
    total_executions: int = 0
    successful_executions: int = 0
    failed_executions: int = 0
    last_execution_time: Optional[float] = None
    avg_execution_time_ms: float = 0.0


class MacroEngine:
    """宏引擎
    
    宏脚本执行的主控制器：
    - 脚本管理（加载、卸载）
    - 引擎控制（启动、暂停、停止）
    - 条件评估循环（20 Hz）
    - 动作执行
    - 脚本优先级管理
    - 脚本冷却时间管理
    - 执行统计
    """
    
    def __init__(
        self,
        condition_evaluator: ConditionEvaluator,
        action_executor: ActionExecutor,
        game_state_manager: GameStateManager,
        evaluation_frequency: float = 20.0
    ):
        """初始化宏引擎
        
        Args:
            condition_evaluator: 条件评估器
            action_executor: 动作执行器
            game_state_manager: 游戏状态管理器
            evaluation_frequency: 条件评估频率（Hz）
        """
        self.condition_evaluator = condition_evaluator
        self.action_executor = action_executor
        self.game_state_manager = game_state_manager
        self.evaluation_frequency = evaluation_frequency
        
        # 脚本存储
        self._scripts: Dict[str, MacroScript] = {}
        
        # 运行状态
        self._running = False
        self._paused = False
        self._evaluation_thread: Optional[threading.Thread] = None
        
        # 执行统计
        self._stats: Dict[str, ExecutionStats] = {}
        self._stats_lock = threading.Lock()
        
        # 性能监控
        self._evaluation_count = 0
        self._last_stats_update = time.time()
        self._actual_frequency = 0.0
        
        logger.info("MacroEngine initialized with evaluation frequency: %.1f Hz", evaluation_frequency)
    
    def load_script(self, script: MacroScript):
        """加载宏脚本
        
        Args:
            script: 宏脚本对象
        """
        self._scripts[script.id] = script
        
        # 初始化统计
        with self._stats_lock:
            if script.id not in self._stats:
                self._stats[script.id] = ExecutionStats(script_id=script.id)
        
        logger.info("Loaded script: %s (%s)", script.id, script.name)
    
    def unload_script(self, script_id: str):
        """卸载宏脚本
        
        Args:
            script_id: 脚本ID
        """
        if script_id in self._scripts:
            del self._scripts[script_id]
            logger.info("Unloaded script: %s", script_id)
        else:
            logger.warning("Script not found: %s", script_id)
    
    def get_script(self, script_id: str) -> Optional[MacroScript]:
        """获取脚本
        
        Args:
            script_id: 脚本ID
        
        Returns:
            脚本对象，不存在返回None
        """
        return self._scripts.get(script_id)
    
    def get_all_scripts(self) -> List[MacroScript]:
        """获取所有脚本
        
        Returns:
            脚本列表
        """
        return list(self._scripts.values())
    
    def start(self):
        """启动宏引擎"""
        if self._running:
            logger.warning("MacroEngine is already running")
            return
        
        self._running = True
        self._paused = False
        
        # 启动动作执行器
        self.action_executor.start()
        
        # 启动评估线程
        self._evaluation_thread = threading.Thread(target=self._evaluation_loop, daemon=True)
        self._evaluation_thread.start()
        
        logger.info("MacroEngine started")
    
    def stop(self):
        """停止宏引擎"""
        if not self._running:
            return
        
        self._running = False
        
        # 停止动作执行器
        self.action_executor.stop()
        
        # 等待评估线程结束
        if self._evaluation_thread:
            self._evaluation_thread.join(timeout=2.0)
        
        logger.info("MacroEngine stopped")
    
    def pause(self):
        """暂停宏引擎"""
        self._paused = True
        logger.info("MacroEngine paused")
    
    def resume(self):
        """恢复宏引擎"""
        self._paused = False
        logger.info("MacroEngine resumed")
    
    def is_running(self) -> bool:
        """检查是否正在运行"""
        return self._running
    
    def is_paused(self) -> bool:
        """检查是否已暂停"""
        return self._paused
    
    def _evaluation_loop(self):
        """条件评估循环（在独立线程中运行）"""
        evaluation_interval = 1.0 / self.evaluation_frequency
        
        while self._running:
            loop_start = time.time()
            
            try:
                # 如果暂停，跳过评估
                if self._paused:
                    time.sleep(0.1)
                    continue
                
                # 评估所有启用的脚本
                self._evaluate_and_execute()
                
                # 更新评估计数
                self._evaluation_count += 1
                
                # 更新实际频率（每秒更新一次）
                current_time = time.time()
                if current_time - self._last_stats_update >= 1.0:
                    self._actual_frequency = self._evaluation_count / (current_time - self._last_stats_update)
                    self._evaluation_count = 0
                    self._last_stats_update = current_time
            
            except Exception as e:
                logger.error("Error in evaluation loop: %s", e, exc_info=True)
            
            # 控制评估频率
            elapsed = time.time() - loop_start
            sleep_time = max(0, evaluation_interval - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)
    
    def _evaluate_and_execute(self):
        """评估所有脚本的条件并执行满足条件的脚本"""
        current_time = time.time()
        
        # 获取所有启用的脚本，按优先级排序（高优先级先执行）
        enabled_scripts = [
            script for script in self._scripts.values()
            if script.enabled
        ]
        enabled_scripts.sort(key=lambda s: s.priority, reverse=True)
        
        # 评估每个脚本
        for script in enabled_scripts:
            try:
                # 检查脚本冷却时间
                if script.last_executed is not None and script.cooldown_ms > 0:
                    cooldown_seconds = script.cooldown_ms / 1000.0
                    if current_time - script.last_executed < cooldown_seconds:
                        # 脚本还在冷却中
                        continue
                
                # 评估条件
                condition_met = self.condition_evaluator.evaluate(
                    script.conditions,
                    script.id
                )
                
                if condition_met:
                    # 条件满足，执行动作
                    self._execute_script(script)
            
            except Exception as e:
                logger.error("Error evaluating script %s: %s", script.id, e, exc_info=True)
                self._update_stats(script.id, success=False)
    
    def _execute_script(self, script: MacroScript):
        """执行脚本的动作序列
        
        Args:
            script: 脚本对象
        """
        execution_start = time.time()
        
        logger.debug("Executing script: %s (%s)", script.id, script.name)
        
        try:
            # 执行动作序列
            success = self.action_executor.execute_sequence(script.actions, script.id)
            
            # 更新执行时间
            script.last_executed = time.time()
            
            # 更新统计
            execution_time = (time.time() - execution_start) * 1000
            self._update_stats(script.id, success=success, execution_time_ms=execution_time)
            
            if success:
                logger.info("Script executed successfully: %s", script.id)
            else:
                logger.warning("Script execution failed: %s", script.id)
        
        except Exception as e:
            logger.error("Error executing script %s: %s", script.id, e, exc_info=True)
            self._update_stats(script.id, success=False)
    
    def _update_stats(
        self,
        script_id: str,
        success: bool,
        execution_time_ms: float = 0.0
    ):
        """更新执行统计
        
        Args:
            script_id: 脚本ID
            success: 是否成功
            execution_time_ms: 执行时间（毫秒）
        """
        with self._stats_lock:
            if script_id not in self._stats:
                self._stats[script_id] = ExecutionStats(script_id=script_id)
            
            stats = self._stats[script_id]
            stats.total_executions += 1
            
            if success:
                stats.successful_executions += 1
            else:
                stats.failed_executions += 1
            
            stats.last_execution_time = time.time()
            
            # 更新平均执行时间（移动平均）
            if execution_time_ms > 0:
                if stats.avg_execution_time_ms == 0:
                    stats.avg_execution_time_ms = execution_time_ms
                else:
                    # 指数移动平均
                    alpha = 0.2
                    stats.avg_execution_time_ms = (
                        alpha * execution_time_ms +
                        (1 - alpha) * stats.avg_execution_time_ms
                    )
    
    def get_execution_stats(self, script_id: Optional[str] = None) -> Dict[str, ExecutionStats]:
        """获取执行统计
        
        Args:
            script_id: 脚本ID，None表示返回所有脚本的统计
        
        Returns:
            执行统计字典
        """
        with self._stats_lock:
            if script_id is not None:
                if script_id in self._stats:
                    return {script_id: self._stats[script_id]}
                return {}
            
            # 返回所有统计的副本
            return self._stats.copy()
    
    def reset_stats(self, script_id: Optional[str] = None):
        """重置执行统计
        
        Args:
            script_id: 脚本ID，None表示重置所有统计
        """
        with self._stats_lock:
            if script_id is not None:
                if script_id in self._stats:
                    self._stats[script_id] = ExecutionStats(script_id=script_id)
            else:
                for sid in self._stats:
                    self._stats[sid] = ExecutionStats(script_id=sid)
        
        logger.info("Execution stats reset")
    
    def get_actual_frequency(self) -> float:
        """获取实际评估频率
        
        Returns:
            实际频率（Hz）
        """
        return self._actual_frequency
    
    def set_evaluation_frequency(self, frequency: float):
        """设置评估频率
        
        Args:
            frequency: 新的评估频率（Hz）
        """
        self.evaluation_frequency = frequency
        logger.info("Evaluation frequency set to %.1f Hz", frequency)
