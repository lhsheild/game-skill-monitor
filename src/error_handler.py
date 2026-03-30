"""全局错误处理机制"""

import time
import traceback
from enum import Enum
from typing import Optional, Callable, Dict
from dataclasses import dataclass

from src.logger import get_logger

logger = get_logger(__name__)


class ErrorType(Enum):
    """错误类型枚举"""
    
    WINDOW_NOT_FOUND = "window_not_found"
    MODEL_LOAD_FAILED = "model_load_failed"
    CAPTURE_FAILED = "capture_failed"
    GPU_FAILED = "gpu_failed"
    SCRIPT_EXECUTION_FAILED = "script_execution_failed"
    UNKNOWN = "unknown"


@dataclass
class ErrorRecord:
    """错误记录"""
    
    error_type: ErrorType
    message: str
    timestamp: float
    details: Optional[str] = None
    traceback_str: Optional[str] = None


class ErrorHandler:
    """全局错误处理器
    
    功能：
    - 窗口未找到错误处理（显示错误消息，每5秒重试）
    - 模型加载失败错误处理（提示重新安装）
    - 连续捕获失败处理（10次失败后暂停并警告）
    - GPU降级处理（GPU失败时切换到CPU并通知）
    - 脚本执行错误隔离（单个脚本失败不影响其他脚本）
    - 所有错误的日志记录（类型、详细信息、时间戳）
    """
    
    def __init__(self):
        """初始化错误处理器"""
        # 错误记录
        self._error_log: list[ErrorRecord] = []
        self._max_log_size = 1000
        
        # 错误计数器
        self._error_counts: Dict[ErrorType, int] = {}
        
        # 连续失败计数
        self._consecutive_failures: Dict[str, int] = {}
        
        # 错误回调
        self._error_callbacks: Dict[ErrorType, list[Callable]] = {}
        
        # 重试配置
        self._retry_intervals: Dict[ErrorType, float] = {
            ErrorType.WINDOW_NOT_FOUND: 5.0,  # 5秒重试
            ErrorType.CAPTURE_FAILED: 1.0,    # 1秒重试
        }
        
        self._last_retry_time: Dict[ErrorType, float] = {}
        
        logger.info("ErrorHandler initialized")
    
    def handle_window_not_found(self, window_title: str) -> bool:
        """处理窗口未找到错误
        
        Args:
            window_title: 窗口标题
        
        Returns:
            是否应该重试
        """
        error_type = ErrorType.WINDOW_NOT_FOUND
        message = f"Game window not found: {window_title}"
        
        # 记录错误
        self._log_error(error_type, message)
        
        # 检查是否应该重试
        current_time = time.time()
        last_retry = self._last_retry_time.get(error_type, 0)
        retry_interval = self._retry_intervals.get(error_type, 5.0)
        
        if current_time - last_retry >= retry_interval:
            self._last_retry_time[error_type] = current_time
            logger.warning("%s - Will retry in %.1f seconds", message, retry_interval)
            
            # 触发回调
            self._trigger_callbacks(error_type, message)
            
            return True
        
        return False
    
    def handle_model_load_failed(self, model_path: str, error: Exception) -> None:
        """处理模型加载失败错误
        
        Args:
            model_path: 模型路径
            error: 异常对象
        """
        error_type = ErrorType.MODEL_LOAD_FAILED
        message = f"Failed to load model: {model_path}"
        details = str(error)
        traceback_str = traceback.format_exc()
        
        # 记录错误
        self._log_error(error_type, message, details, traceback_str)
        
        # 提示用户
        logger.error("%s - %s", message, details)
        logger.error("Please check if the model file exists and is valid")
        logger.error("You may need to reinstall or retrain the model")
        
        # 触发回调
        self._trigger_callbacks(error_type, message, details)
    
    def handle_capture_failed(self, context: str) -> bool:
        """处理捕获失败错误
        
        Args:
            context: 上下文信息（例如 "screen_capture"）
        
        Returns:
            是否应该继续（False表示应该暂停）
        """
        error_type = ErrorType.CAPTURE_FAILED
        
        # 增加连续失败计数
        if context not in self._consecutive_failures:
            self._consecutive_failures[context] = 0
        self._consecutive_failures[context] += 1
        
        consecutive_count = self._consecutive_failures[context]
        message = f"Capture failed (consecutive: {consecutive_count})"
        
        # 记录错误
        self._log_error(error_type, message, context)
        
        # 检查是否超过阈值
        if consecutive_count >= 10:
            logger.error("Too many consecutive capture failures (%d), pausing system", consecutive_count)
            logger.error("Please check if the game window is visible and accessible")
            
            # 触发回调
            self._trigger_callbacks(error_type, message, context)
            
            return False  # 应该暂停
        
        return True  # 可以继续
    
    def reset_consecutive_failures(self, context: str):
        """重置连续失败计数
        
        Args:
            context: 上下文信息
        """
        if context in self._consecutive_failures:
            self._consecutive_failures[context] = 0
    
    def handle_gpu_failed(self, error: Exception) -> str:
        """处理GPU失败错误
        
        Args:
            error: 异常对象
        
        Returns:
            降级后的设备类型（"cpu"）
        """
        error_type = ErrorType.GPU_FAILED
        message = "GPU initialization or execution failed, falling back to CPU"
        details = str(error)
        traceback_str = traceback.format_exc()
        
        # 记录错误
        self._log_error(error_type, message, details, traceback_str)
        
        # 通知用户
        logger.warning("%s - %s", message, details)
        logger.info("System will continue running on CPU (performance may be reduced)")
        
        # 触发回调
        self._trigger_callbacks(error_type, message, details)
        
        return "cpu"
    
    def handle_script_execution_failed(
        self,
        script_id: str,
        script_name: str,
        error: Exception
    ) -> bool:
        """处理脚本执行失败错误（错误隔离）
        
        Args:
            script_id: 脚本ID
            script_name: 脚本名称
            error: 异常对象
        
        Returns:
            是否应该继续执行其他脚本（True表示隔离成功）
        """
        error_type = ErrorType.SCRIPT_EXECUTION_FAILED
        message = f"Script execution failed: {script_name} ({script_id})"
        details = str(error)
        traceback_str = traceback.format_exc()
        
        # 记录错误
        self._log_error(error_type, message, details, traceback_str)
        
        # 记录脚本错误
        logger.error("%s - %s", message, details)
        logger.info("Error isolated, other scripts will continue to execute")
        
        # 触发回调
        self._trigger_callbacks(error_type, message, details)
        
        return True  # 继续执行其他脚本
    
    def handle_unknown_error(self, context: str, error: Exception):
        """处理未知错误
        
        Args:
            context: 上下文信息
            error: 异常对象
        """
        error_type = ErrorType.UNKNOWN
        message = f"Unknown error in {context}"
        details = str(error)
        traceback_str = traceback.format_exc()
        
        # 记录错误
        self._log_error(error_type, message, details, traceback_str)
        
        logger.error("%s - %s", message, details)
        logger.debug("Traceback: %s", traceback_str)
        
        # 触发回调
        self._trigger_callbacks(error_type, message, details)
    
    def _log_error(
        self,
        error_type: ErrorType,
        message: str,
        details: Optional[str] = None,
        traceback_str: Optional[str] = None
    ):
        """记录错误到日志
        
        Args:
            error_type: 错误类型
            message: 错误消息
            details: 详细信息
            traceback_str: 堆栈跟踪
        """
        # 创建错误记录
        record = ErrorRecord(
            error_type=error_type,
            message=message,
            timestamp=time.time(),
            details=details,
            traceback_str=traceback_str
        )
        
        # 添加到日志
        self._error_log.append(record)
        
        # 限制日志大小
        if len(self._error_log) > self._max_log_size:
            self._error_log = self._error_log[-self._max_log_size:]
        
        # 更新错误计数
        if error_type not in self._error_counts:
            self._error_counts[error_type] = 0
        self._error_counts[error_type] += 1
    
    def register_callback(self, error_type: ErrorType, callback: Callable):
        """注册错误回调
        
        Args:
            error_type: 错误类型
            callback: 回调函数，签名为 callback(message: str, details: Optional[str])
        """
        if error_type not in self._error_callbacks:
            self._error_callbacks[error_type] = []
        self._error_callbacks[error_type].append(callback)
        
        logger.debug("Registered callback for error type: %s", error_type)
    
    def _trigger_callbacks(
        self,
        error_type: ErrorType,
        message: str,
        details: Optional[str] = None
    ):
        """触发错误回调
        
        Args:
            error_type: 错误类型
            message: 错误消息
            details: 详细信息
        """
        if error_type in self._error_callbacks:
            for callback in self._error_callbacks[error_type]:
                try:
                    callback(message, details)
                except Exception as e:
                    logger.error("Error in error callback: %s", e, exc_info=True)
    
    def get_error_log(self, count: Optional[int] = None) -> list[ErrorRecord]:
        """获取错误日志
        
        Args:
            count: 返回最近N条记录，None表示全部
        
        Returns:
            错误记录列表
        """
        if count is None:
            return self._error_log.copy()
        return self._error_log[-count:]
    
    def get_error_counts(self) -> Dict[ErrorType, int]:
        """获取错误计数
        
        Returns:
            错误类型到计数的映射
        """
        return self._error_counts.copy()
    
    def clear_error_log(self):
        """清空错误日志"""
        self._error_log.clear()
        self._error_counts.clear()
        logger.info("Error log cleared")


# 全局错误处理器实例
_global_error_handler: Optional[ErrorHandler] = None


def get_error_handler() -> ErrorHandler:
    """获取全局错误处理器实例
    
    Returns:
        错误处理器实例
    """
    global _global_error_handler
    if _global_error_handler is None:
        _global_error_handler = ErrorHandler()
    return _global_error_handler
