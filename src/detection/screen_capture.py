"""屏幕捕获模块 - 使用mss库实现高性能屏幕捕获"""

import time
import threading
from typing import Optional, Callable
import numpy as np
import mss
import mss.tools

from src.models import Region
from src.logger import setup_logger

logger = setup_logger("screen_capture")


class ScreenCapture:
    """
    屏幕捕获类 - 负责捕获游戏窗口画面
    
    特性：
    - 跨平台支持（Windows/Linux/macOS）
    - 高性能（20+ FPS）
    - 支持指定区域捕获
    - 异步捕获线程
    - 自动检测窗口状态
    """

    def __init__(self):
        self.sct = mss.mss()
        self.capture_region: Optional[Region] = None
        self.is_capturing = False
        self.capture_thread: Optional[threading.Thread] = None
        self.fps = 20
        self.frame_callback: Optional[Callable[[np.ndarray], None]] = None
        
        # 性能统计
        self.frame_count = 0
        self.last_fps_check = time.time()
        self.actual_fps = 0.0
        
        # 错误处理
        self.consecutive_failures = 0
        self.max_failures = 10

    def find_game_window(self, window_title: str) -> Optional[dict]:
        """
        查找游戏窗口
        
        Args:
            window_title: 窗口标题
            
        Returns:
            窗口信息字典，如果未找到返回None
            
        Note:
            mss库不直接支持窗口查找，需要配合平台特定API
            这里返回None表示需要手动设置捕获区域
        """
        logger.warning(f"mss库不支持窗口查找，请手动设置捕获区域")
        return None

    def set_capture_region(self, region: Region) -> None:
        """
        设置捕获区域
        
        Args:
            region: 屏幕区域
        """
        self.capture_region = region
        logger.info(f"设置捕获区域: {region}")

    def capture_frame(self) -> np.ndarray:
        """
        捕获单帧画面
        
        Returns:
            numpy数组格式的图像（BGR格式）
            
        Raises:
            RuntimeError: 如果捕获失败
        """
        if self.capture_region is None:
            # 如果没有设置区域，捕获主显示器
            monitor = self.sct.monitors[1]  # 主显示器
        else:
            monitor = {
                "left": self.capture_region.left,
                "top": self.capture_region.top,
                "width": self.capture_region.width,
                "height": self.capture_region.height,
            }

        try:
            start_time = time.time()
            
            # 捕获屏幕
            screenshot = self.sct.grab(monitor)
            
            # 转换为numpy数组（BGRA格式）
            img = np.array(screenshot)
            
            # 转换为BGR格式（OpenCV标准格式）
            img_bgr = img[:, :, :3]  # 去掉Alpha通道
            
            # 检查捕获延迟
            capture_time = (time.time() - start_time) * 1000  # 转换为毫秒
            if capture_time > 30:
                logger.warning(f"捕获延迟过高: {capture_time:.2f}ms")
            
            # 重置失败计数
            self.consecutive_failures = 0
            
            return img_bgr
            
        except Exception as e:
            self.consecutive_failures += 1
            logger.error(f"捕获失败 ({self.consecutive_failures}/{self.max_failures}): {e}")
            
            if self.consecutive_failures >= self.max_failures:
                logger.error("连续捕获失败次数过多，暂停捕获")
                self.stop_capture()
                
            raise RuntimeError(f"屏幕捕获失败: {e}")

    def is_window_visible(self) -> bool:
        """
        检测窗口是否可见
        
        Returns:
            窗口是否可见
            
        Note:
            mss库无法直接检测窗口状态，始终返回True
            实际应用中需要配合平台特定API
        """
        return True

    def start_capture(self, fps: int = 20, callback: Optional[Callable[[np.ndarray], None]] = None) -> None:
        """
        启动异步捕获线程
        
        Args:
            fps: 目标帧率
            callback: 帧回调函数，接收numpy数组
        """
        if self.is_capturing:
            logger.warning("捕获已在运行中")
            return

        self.fps = fps
        self.frame_callback = callback
        self.is_capturing = True
        self.consecutive_failures = 0
        
        self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.capture_thread.start()
        
        logger.info(f"启动屏幕捕获，目标帧率: {fps} FPS")

    def stop_capture(self) -> None:
        """停止捕获线程"""
        if not self.is_capturing:
            return

        self.is_capturing = False
        
        if self.capture_thread:
            self.capture_thread.join(timeout=2.0)
            
        logger.info(f"停止屏幕捕获，实际帧率: {self.actual_fps:.2f} FPS")

    def _capture_loop(self) -> None:
        """捕获循环（在独立线程中运行）"""
        frame_interval = 1.0 / self.fps
        
        while self.is_capturing:
            loop_start = time.time()
            
            try:
                # 捕获帧
                frame = self.capture_frame()
                
                # 调用回调函数
                if self.frame_callback:
                    self.frame_callback(frame)
                
                # 更新帧计数
                self.frame_count += 1
                
                # 计算实际FPS（每秒更新一次）
                current_time = time.time()
                if current_time - self.last_fps_check >= 1.0:
                    self.actual_fps = self.frame_count / (current_time - self.last_fps_check)
                    self.frame_count = 0
                    self.last_fps_check = current_time
                    
                    # 检查帧率是否达标
                    if self.actual_fps < self.fps * 0.8:  # 低于目标80%
                        logger.warning(f"实际帧率过低: {self.actual_fps:.2f} FPS (目标: {self.fps} FPS)")
                
            except RuntimeError as e:
                logger.error(f"捕获循环错误: {e}")
                if self.consecutive_failures >= self.max_failures:
                    break
            except Exception as e:
                logger.error(f"捕获循环未知错误: {e}")
                break
            
            # 控制帧率
            elapsed = time.time() - loop_start
            sleep_time = frame_interval - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    def get_stats(self) -> dict:
        """
        获取性能统计
        
        Returns:
            统计信息字典
        """
        return {
            "is_capturing": self.is_capturing,
            "target_fps": self.fps,
            "actual_fps": self.actual_fps,
            "consecutive_failures": self.consecutive_failures,
        }

    def __del__(self):
        """析构函数 - 确保资源释放"""
        self.stop_capture()
        if hasattr(self, 'sct'):
            self.sct.close()
 