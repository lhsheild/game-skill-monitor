"""资源管理器 - 监控和管理系统资源"""

import time
import psutil
import threading
from typing import Optional, Callable
from dataclasses import dataclass

from src.logger import get_logger

logger = get_logger(__name__)


@dataclass
class ResourceUsage:
    """资源使用情况"""
    
    cpu_percent: float  # CPU使用率（%）
    memory_mb: float    # 内存使用量（MB）
    memory_percent: float  # 内存使用率（%）
    timestamp: float


class ResourceManager:
    """资源管理器
    
    功能：
    - 监控CPU和内存使用
    - 资源超限时的降级策略（降低帧率）
    - 资源释放机制（内存、文件句柄、线程）
    - 确保终止时2秒内释放所有资源
    """
    
    def __init__(
        self,
        cpu_limit: float = 80.0,
        memory_limit_mb: float = 1024.0,
        monitor_interval: float = 1.0
    ):
        """初始化资源管理器
        
        Args:
            cpu_limit: CPU使用率限制（%）
            memory_limit_mb: 内存使用限制（MB）
            monitor_interval: 监控间隔（秒）
        """
        self.cpu_limit = cpu_limit
        self.memory_limit_mb = memory_limit_mb
        self.monitor_interval = monitor_interval
        
        # 当前进程
        self._process = psutil.Process()
        
        # 监控线程
        self._monitor_thread: Optional[threading.Thread] = None
        self._monitoring = False
        
        # 资源使用历史
        self._usage_history: list[ResourceUsage] = []
        self._max_history_size = 60  # 保留60秒历史
        
        # 降级状态
        self._degraded = False
        
        # 资源超限回调
        self._resource_limit_callbacks: list[Callable] = []
        
        # 需要清理的资源
        self._cleanup_callbacks: list[Callable] = []
        
        logger.info(
            "ResourceManager initialized (CPU limit: %.1f%%, Memory limit: %.1f MB)",
            cpu_limit,
            memory_limit_mb
        )
    
    def start_monitoring(self):
        """启动资源监控"""
        if self._monitoring:
            logger.warning("Resource monitoring is already running")
            return
        
        self._monitoring = True
        self._monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
        
        logger.info("Resource monitoring started")
    
    def stop_monitoring(self):
        """停止资源监控"""
        if not self._monitoring:
            return
        
        self._monitoring = False
        
        if self._monitor_thread:
            self._monitor_thread.join(timeout=2.0)
        
        logger.info("Resource monitoring stopped")
    
    def _monitor_loop(self):
        """资源监控循环"""
        while self._monitoring:
            try:
                # 获取资源使用情况
                usage = self.get_current_usage()
                
                # 添加到历史
                self._usage_history.append(usage)
                if len(self._usage_history) > self._max_history_size:
                    self._usage_history.pop(0)
                
                # 检查是否超限
                self._check_resource_limits(usage)
            
            except Exception as e:
                logger.error("Error in resource monitoring loop: %s", e, exc_info=True)
            
            time.sleep(self.monitor_interval)
    
    def get_current_usage(self) -> ResourceUsage:
        """获取当前资源使用情况
        
        Returns:
            资源使用情况
        """
        # CPU使用率（进程）
        cpu_percent = self._process.cpu_percent(interval=0.1)
        
        # 内存使用
        memory_info = self._process.memory_info()
        memory_mb = memory_info.rss / (1024 * 1024)  # 转换为MB
        
        # 内存使用率（相对于系统总内存）
        memory_percent = self._process.memory_percent()
        
        return ResourceUsage(
            cpu_percent=cpu_percent,
            memory_mb=memory_mb,
            memory_percent=memory_percent,
            timestamp=time.time()
        )
    
    def _check_resource_limits(self, usage: ResourceUsage):
        """检查资源限制
        
        Args:
            usage: 资源使用情况
        """
        cpu_exceeded = usage.cpu_percent > self.cpu_limit
        memory_exceeded = usage.memory_mb > self.memory_limit_mb
        
        if cpu_exceeded or memory_exceeded:
            if not self._degraded:
                # 首次超限，进入降级模式
                self._degraded = True
                
                logger.warning(
                    "Resource limit exceeded (CPU: %.1f%%, Memory: %.1f MB), entering degraded mode",
                    usage.cpu_percent,
                    usage.memory_mb
                )
                
                # 触发降级回调
                self._trigger_resource_limit_callbacks(usage)
        else:
            if self._degraded:
                # 资源恢复正常，退出降级模式
                self._degraded = False
                
                logger.info(
                    "Resource usage back to normal (CPU: %.1f%%, Memory: %.1f MB)",
                    usage.cpu_percent,
                    usage.memory_mb
                )
    
    def is_degraded(self) -> bool:
        """检查是否处于降级模式
        
        Returns:
            是否降级
        """
        return self._degraded
    
    def register_resource_limit_callback(self, callback: Callable):
        """注册资源超限回调
        
        Args:
            callback: 回调函数，签名为 callback(usage: ResourceUsage)
        """
        self._resource_limit_callbacks.append(callback)
        logger.debug("Registered resource limit callback")
    
    def _trigger_resource_limit_callbacks(self, usage: ResourceUsage):
        """触发资源超限回调
        
        Args:
            usage: 资源使用情况
        """
        for callback in self._resource_limit_callbacks:
            try:
                callback(usage)
            except Exception as e:
                logger.error("Error in resource limit callback: %s", e, exc_info=True)
    
    def register_cleanup_callback(self, callback: Callable):
        """注册资源清理回调
        
        Args:
            callback: 清理回调函数，签名为 callback()
        """
        self._cleanup_callbacks.append(callback)
        logger.debug("Registered cleanup callback")
    
    def cleanup(self):
        """清理所有资源
        
        确保在2秒内完成清理
        """
        logger.info("Starting resource cleanup...")
        cleanup_start = time.time()
        
        # 停止监控
        self.stop_monitoring()
        
        # 执行所有清理回调
        for i, callback in enumerate(self._cleanup_callbacks):
            try:
                logger.debug("Executing cleanup callback %d/%d", i + 1, len(self._cleanup_callbacks))
                callback()
            except Exception as e:
                logger.error("Error in cleanup callback %d: %s", i + 1, e, exc_info=True)
        
        # 清空历史
        self._usage_history.clear()
        
        cleanup_time = time.time() - cleanup_start
        logger.info("Resource cleanup completed in %.3f seconds", cleanup_time)
        
        if cleanup_time > 2.0:
            logger.warning("Cleanup took longer than 2 seconds (%.3f s)", cleanup_time)
    
    def get_usage_history(self, duration: Optional[float] = None) -> list[ResourceUsage]:
        """获取资源使用历史
        
        Args:
            duration: 查询时长（秒），None表示全部历史
        
        Returns:
            资源使用历史列表
        """
        if duration is None:
            return self._usage_history.copy()
        
        current_time = time.time()
        cutoff_time = current_time - duration
        
        return [
            usage for usage in self._usage_history
            if usage.timestamp >= cutoff_time
        ]
    
    def get_average_usage(self, duration: Optional[float] = None) -> Optional[ResourceUsage]:
        """获取平均资源使用情况
        
        Args:
            duration: 统计时长（秒），None表示全部历史
        
        Returns:
            平均资源使用情况，无数据返回None
        """
        history = self.get_usage_history(duration)
        
        if not history:
            return None
        
        avg_cpu = sum(u.cpu_percent for u in history) / len(history)
        avg_memory_mb = sum(u.memory_mb for u in history) / len(history)
        avg_memory_percent = sum(u.memory_percent for u in history) / len(history)
        
        return ResourceUsage(
            cpu_percent=avg_cpu,
            memory_mb=avg_memory_mb,
            memory_percent=avg_memory_percent,
            timestamp=time.time()
        )
    
    def set_limits(self, cpu_limit: Optional[float] = None, memory_limit_mb: Optional[float] = None):
        """设置资源限制
        
        Args:
            cpu_limit: CPU使用率限制（%），None表示保持当前值
            memory_limit_mb: 内存使用限制（MB），None表示保持当前值
        """
        if cpu_limit is not None:
            self.cpu_limit = cpu_limit
        if memory_limit_mb is not None:
            self.memory_limit_mb = memory_limit_mb
        
        logger.info(
            "Resource limits updated (CPU: %.1f%%, Memory: %.1f MB)",
            self.cpu_limit,
            self.memory_limit_mb
        )
    
    def force_garbage_collection(self):
        """强制垃圾回收"""
        import gc
        
        logger.debug("Forcing garbage collection...")
        collected = gc.collect()
        logger.debug("Garbage collection completed, collected %d objects", collected)


# 全局资源管理器实例
_global_resource_manager: Optional[ResourceManager] = None


def get_resource_manager() -> ResourceManager:
    """获取全局资源管理器实例
    
    Returns:
        资源管理器实例
    """
    global _global_resource_manager
    if _global_resource_manager is None:
        _global_resource_manager = ResourceManager()
    return _global_resource_manager
