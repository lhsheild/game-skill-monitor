"""动作执行器 - 执行宏脚本的动作序列"""

import time
from typing import List, Optional
from queue import Queue, Empty
import threading

from src.models.macro_script import Action, ActionType
from src.input import InputSimulator
from src.logger import get_logger

logger = get_logger(__name__)


class ActionExecutor:
    """动作执行器
    
    负责：
    - 执行单个动作（按键、鼠标点击、延迟）
    - 执行动作序列（按顺序执行）
    - 支持嵌套动作（SEQUENCE, LOOP）
    - 动作队列管理
    - 精确时序控制（毫秒级）
    - 动作执行日志
    - 错误恢复机制
    """
    
    def __init__(self, input_simulator: InputSimulator):
        """初始化动作执行器
        
        Args:
            input_simulator: 输入模拟器
        """
        self.input_simulator = input_simulator
        
        # 动作队列
        self._action_queue: Queue = Queue()
        
        # 执行线程
        self._executor_thread: Optional[threading.Thread] = None
        self._running = False
        
        # 执行日志
        self._execution_log = []
        self._max_log_size = 1000
        
        logger.info("ActionExecutor initialized")
    
    def start(self):
        """启动动作执行器"""
        if self._running:
            logger.warning("ActionExecutor is already running")
            return
        
        self._running = True
        self._executor_thread = threading.Thread(target=self._execution_loop, daemon=True)
        self._executor_thread.start()
        
        logger.info("ActionExecutor started")
    
    def stop(self):
        """停止动作执行器"""
        if not self._running:
            return
        
        self._running = False
        
        # 等待线程结束
        if self._executor_thread:
            self._executor_thread.join(timeout=2.0)
        
        logger.info("ActionExecutor stopped")
    
    def execute(self, action: Action, script_id: Optional[str] = None) -> bool:
        """执行单个动作（同步）
        
        Args:
            action: 动作对象
            script_id: 脚本ID（用于日志）
        
        Returns:
            是否执行成功
        """
        start_time = time.time()
        
        try:
            self._execute_internal(action)
            
            # 记录日志
            execution_time = (time.time() - start_time) * 1000
            self._log_execution(script_id, action, execution_time, success=True)
            
            return True
        
        except Exception as e:
            logger.error("Failed to execute action %s: %s", action.type, e, exc_info=True)
            self._log_execution(script_id, action, 0, success=False, error=str(e))
            return False
    
    def execute_sequence(
        self,
        actions: List[Action],
        script_id: Optional[str] = None
    ) -> bool:
        """执行动作序列（同步，按顺序执行）
        
        Args:
            actions: 动作列表
            script_id: 脚本ID（用于日志）
        
        Returns:
            是否全部执行成功
        """
        logger.debug("Executing action sequence with %d actions", len(actions))
        
        for i, action in enumerate(actions):
            success = self.execute(action, script_id)
            if not success:
                logger.warning("Action %d/%d failed, stopping sequence", i + 1, len(actions))
                return False
        
        return True
    
    def queue_action(self, action: Action, script_id: Optional[str] = None):
        """将动作加入队列（异步执行）
        
        Args:
            action: 动作对象
            script_id: 脚本ID
        """
        self._action_queue.put((action, script_id))
        logger.debug("Action queued: %s", action.type)
    
    def queue_sequence(self, actions: List[Action], script_id: Optional[str] = None):
        """将动作序列加入队列（异步执行）
        
        Args:
            actions: 动作列表
            script_id: 脚本ID
        """
        for action in actions:
            self.queue_action(action, script_id)
    
    def _execution_loop(self):
        """动作执行循环（在独立线程中运行）"""
        while self._running:
            try:
                # 从队列获取动作（超时0.1秒）
                action, script_id = self._action_queue.get(timeout=0.1)
                
                # 执行动作
                self.execute(action, script_id)
                
                # 标记任务完成
                self._action_queue.task_done()
            
            except Empty:
                # 队列为空，继续等待
                continue
            
            except Exception as e:
                logger.error("Error in execution loop: %s", e, exc_info=True)
    
    def _execute_internal(self, action: Action):
        """内部执行方法（递归处理嵌套动作）
        
        Args:
            action: 动作对象
        """
        action_type = action.type
        params = action.parameters
        
        if action_type == ActionType.KEY_PRESS:
            # 按键按下
            key = params.get("key")
            duration_ms = params.get("duration_ms", 50)
            
            if not key:
                raise ValueError("KEY_PRESS action missing 'key' parameter")
            
            self.input_simulator.press_key(key, duration_ms)
        
        elif action_type == ActionType.KEY_RELEASE:
            # 按键释放
            key = params.get("key")
            
            if not key:
                raise ValueError("KEY_RELEASE action missing 'key' parameter")
            
            self.input_simulator.release_key(key)
        
        elif action_type == ActionType.MOUSE_CLICK:
            # 鼠标点击
            x = params.get("x")
            y = params.get("y")
            button = params.get("button", "left")
            click_count = params.get("click_count", 1)
            
            if x is None or y is None:
                raise ValueError("MOUSE_CLICK action missing 'x' or 'y' parameter")
            
            self.input_simulator.click_mouse(x, y, button, click_count)
        
        elif action_type == ActionType.DELAY:
            # 延迟
            milliseconds = params.get("milliseconds")
            
            if milliseconds is None:
                raise ValueError("DELAY action missing 'milliseconds' parameter")
            
            self.input_simulator.delay(milliseconds)
        
        elif action_type == ActionType.SEQUENCE:
            # 嵌套动作序列
            nested_actions = params.get("actions")
            
            if not nested_actions:
                raise ValueError("SEQUENCE action missing 'actions' parameter")
            
            # 递归执行嵌套动作
            for nested_action_dict in nested_actions:
                # 如果是字典，转换为Action对象
                if isinstance(nested_action_dict, dict):
                    nested_action = Action(
                        type=ActionType(nested_action_dict["type"]),
                        parameters=nested_action_dict.get("parameters", {})
                    )
                else:
                    nested_action = nested_action_dict
                
                self._execute_internal(nested_action)
        
        elif action_type == ActionType.LOOP:
            # 循环动作
            loop_actions = params.get("actions")
            count = params.get("count", 1)
            
            if not loop_actions:
                raise ValueError("LOOP action missing 'actions' parameter")
            
            # 执行循环
            for i in range(count):
                for loop_action_dict in loop_actions:
                    # 如果是字典，转换为Action对象
                    if isinstance(loop_action_dict, dict):
                        loop_action = Action(
                            type=ActionType(loop_action_dict["type"]),
                            parameters=loop_action_dict.get("parameters", {})
                        )
                    else:
                        loop_action = loop_action_dict
                    
                    self._execute_internal(loop_action)
        
        else:
            raise ValueError(f"Unknown action type: {action_type}")
    
    def _log_execution(
        self,
        script_id: Optional[str],
        action: Action,
        execution_time_ms: float,
        success: bool,
        error: Optional[str] = None
    ):
        """记录动作执行日志
        
        Args:
            script_id: 脚本ID
            action: 动作对象
            execution_time_ms: 执行时间（毫秒）
            success: 是否成功
            error: 错误信息（可选）
        """
        log_entry = {
            "timestamp": time.time(),
            "script_id": script_id,
            "action_type": action.type.value,
            "parameters": action.parameters,
            "execution_time_ms": execution_time_ms,
            "success": success
        }
        
        if error:
            log_entry["error"] = error
        
        self._execution_log.append(log_entry)
        
        # 限制日志大小
        if len(self._execution_log) > self._max_log_size:
            self._execution_log = self._execution_log[-self._max_log_size:]
    
    def get_execution_log(self, count: Optional[int] = None):
        """获取执行日志
        
        Args:
            count: 返回最近N条记录，None表示全部
        
        Returns:
            执行日志列表
        """
        if count is None:
            return self._execution_log.copy()
        return self._execution_log[-count:]
    
    def clear_execution_log(self):
        """清空执行日志"""
        self._execution_log.clear()
        logger.debug("Execution log cleared")
    
    def get_queue_size(self) -> int:
        """获取队列中待执行的动作数量
        
        Returns:
            队列大小
        """
        return self._action_queue.qsize()
    
    def clear_queue(self):
        """清空动作队列"""
        while not self._action_queue.empty():
            try:
                self._action_queue.get_nowait()
                self._action_queue.task_done()
            except Empty:
                break
        
        logger.info("Action queue cleared")
