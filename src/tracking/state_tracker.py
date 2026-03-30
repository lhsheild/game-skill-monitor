"""状态跟踪器 - 协调所有检测组件并更新游戏状态"""

import time
import threading
import numpy as np
from typing import Optional, Callable, Dict
from dataclasses import dataclass

from src.detection import (
    ScreenCapture,
    SkillDetector,
    CooldownRecognizer,
    BuffCountRecognizer,
    SpecialStateDetector
)
from src.state import GameStateManager
from src.models.detection import Detection, BoundingBox
from src.models.skill_state import SkillState, SpecialState
from src.logger import get_logger

logger = get_logger(__name__)


@dataclass
class PerformanceStats:
    """性能统计"""
    
    fps: float = 0.0  # 实际帧率
    avg_detection_time: float = 0.0  # 平均检测时间（ms）
    avg_cd_recognition_time: float = 0.0  # 平均CD识别时间（ms）
    avg_ocr_time: float = 0.0  # 平均OCR时间（ms）
    avg_special_state_time: float = 0.0  # 平均特殊状态检测时间（ms）
    total_detections: int = 0  # 总检测次数
    failed_detections: int = 0  # 失败次数


class StateTracker:
    """状态跟踪器
    
    协调所有检测组件的主控制器：
    1. 屏幕捕获（ScreenCapture）
    2. AI检测（SkillDetector）
    3. CD识别（CooldownRecognizer）
    4. Buff层数识别（BuffCountRecognizer）
    5. 特殊状态检测（SpecialStateDetector）
    6. 状态管理（GameStateManager）
    
    检测流程：捕获帧 -> YOLO26定位 -> OpenCV识别CD -> OCR识别层数 -> 特殊状态检测 -> 更新状态
    """
    
    def __init__(
        self,
        screen_capture: ScreenCapture,
        skill_detector: SkillDetector,
        cooldown_recognizer: CooldownRecognizer,
        buff_count_recognizer: BuffCountRecognizer,
        special_state_detector: SpecialStateDetector,
        game_state_manager: GameStateManager,
        target_fps: float = 20.0
    ):
        """初始化状态跟踪器
        
        Args:
            screen_capture: 屏幕捕获器
            skill_detector: AI检测器
            cooldown_recognizer: CD识别器
            buff_count_recognizer: Buff层数识别器
            special_state_detector: 特殊状态检测器
            game_state_manager: 游戏状态管理器
            target_fps: 目标帧率
        """
        self.screen_capture = screen_capture
        self.skill_detector = skill_detector
        self.cooldown_recognizer = cooldown_recognizer
        self.buff_count_recognizer = buff_count_recognizer
        self.special_state_detector = special_state_detector
        self.game_state_manager = game_state_manager
        self.target_fps = target_fps
        
        # 运行状态
        self._running = False
        self._paused = False
        self._thread: Optional[threading.Thread] = None
        
        # 性能统计
        self._stats = PerformanceStats()
        self._stats_lock = threading.Lock()
        
        # 时间统计（用于计算平均值）
        self._detection_times = []
        self._cd_times = []
        self._ocr_times = []
        self._special_state_times = []
        self._frame_count = 0
        self._last_fps_update = time.time()
        
        # 错误处理
        self._consecutive_failures = 0
        self._max_consecutive_failures = 10
        
        logger.info("StateTracker initialized with target FPS: %.1f", target_fps)
    
    def start(self):
        """启动状态跟踪"""
        if self._running:
            logger.warning("StateTracker is already running")
            return
        
        self._running = True
        self._paused = False
        self._consecutive_failures = 0
        
        # 启动屏幕捕获
        self.screen_capture.start_capture(self._on_frame_captured)
        
        # 启动主检测线程
        self._thread = threading.Thread(target=self._detection_loop, daemon=True)
        self._thread.start()
        
        logger.info("StateTracker started")
    
    def stop(self):
        """停止状态跟踪"""
        if not self._running:
            return
        
        self._running = False
        
        # 停止屏幕捕获
        self.screen_capture.stop_capture()
        
        # 等待线程结束
        if self._thread:
            self._thread.join(timeout=2.0)
        
        logger.info("StateTracker stopped")
    
    def pause(self):
        """暂停状态跟踪"""
        self._paused = True
        logger.info("StateTracker paused")
    
    def resume(self):
        """恢复状态跟踪"""
        self._paused = False
        logger.info("StateTracker resumed")
    
    def is_running(self) -> bool:
        """检查是否正在运行"""
        return self._running
    
    def is_paused(self) -> bool:
        """检查是否已暂停"""
        return self._paused
    
    def _on_frame_captured(self, frame: np.ndarray):
        """帧捕获回调（由ScreenCapture调用）
        
        Args:
            frame: 捕获的帧（BGR格式）
        """
        # 这个回调由ScreenCapture的异步线程调用
        # 实际处理在_detection_loop中进行
        pass
    
    def _detection_loop(self):
        """主检测循环（在独立线程中运行）"""
        frame_interval = 1.0 / self.target_fps
        
        while self._running:
            loop_start = time.time()
            
            try:
                # 如果暂停，跳过检测
                if self._paused:
                    time.sleep(0.1)
                    continue
                
                # 捕获当前帧
                frame = self.screen_capture.capture_frame()
                if frame is None:
                    self._handle_detection_failure("Failed to capture frame")
                    time.sleep(0.1)
                    continue
                
                # 执行完整检测流程
                self._process_frame(frame)
                
                # 重置失败计数
                self._consecutive_failures = 0
                
                # 更新帧计数和FPS
                self._frame_count += 1
                current_time = time.time()
                if current_time - self._last_fps_update >= 1.0:
                    with self._stats_lock:
                        self._stats.fps = self._frame_count / (current_time - self._last_fps_update)
                    self._frame_count = 0
                    self._last_fps_update = current_time
                
                # 保存状态快照到历史
                self.game_state_manager.save_snapshot()
                
            except Exception as e:
                self._handle_detection_failure(f"Detection loop error: {e}")
                logger.error("Error in detection loop", exc_info=True)
            
            # 控制帧率
            elapsed = time.time() - loop_start
            sleep_time = max(0, frame_interval - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)
    
    def _process_frame(self, frame: np.ndarray):
        """处理单帧图像
        
        完整流程：YOLO26定位 -> OpenCV识别CD -> OCR识别层数 -> 特殊状态检测 -> 更新状态
        
        Args:
            frame: 输入帧（BGR格式）
        """
        # 1. YOLO26 AI检测 - 定位技能图标
        t0 = time.time()
        detections = self.skill_detector.detect_skills(frame)
        detection_time = (time.time() - t0) * 1000
        self._detection_times.append(detection_time)
        
        if not detections:
            # 没有检测到技能图标
            return
        
        # 2. 对每个检测到的技能图标进行后续识别
        for detection in detections:
            try:
                # 提取技能图标区域
                bbox = detection.bbox
                icon_image = frame[
                    bbox.y:bbox.y + bbox.height,
                    bbox.x:bbox.x + bbox.width
                ]
                
                if icon_image.size == 0:
                    continue
                
                # 3. OpenCV CD识别
                t1 = time.time()
                cd_progress = self.cooldown_recognizer.estimate_from_mask(icon_image)
                is_ready = self.cooldown_recognizer.is_skill_ready(icon_image)
                cd_time = (time.time() - t1) * 1000
                self._cd_times.append(cd_time)
                
                # 确定技能状态
                if is_ready:
                    detection.state = SkillState.READY
                    detection.cooldown_progress = 0.0
                elif cd_progress is not None:
                    detection.state = SkillState.COOLDOWN
                    detection.cooldown_progress = cd_progress
                else:
                    detection.state = SkillState.UNKNOWN
                
                # 4. OCR Buff层数识别
                t2 = time.time()
                buff_count = self.buff_count_recognizer.recognize_count(icon_image)
                ocr_time = (time.time() - t2) * 1000
                self._ocr_times.append(ocr_time)
                
                detection.buff_count = buff_count
                
                # 5. 特殊状态检测
                t3 = time.time()
                special_state = self.special_state_detector.get_special_state(
                    icon_image,
                    detection.skill_id
                )
                special_state_time = (time.time() - t3) * 1000
                self._special_state_times.append(special_state_time)
                
                detection.special_state = special_state
                
                # 6. 更新时间戳
                detection.timestamp = time.time()
                
                # 7. 更新游戏状态
                self.game_state_manager.update_from_detection(detection)
                
            except Exception as e:
                logger.error("Error processing detection for skill %s: %s", detection.skill_id, e)
                continue
        
        # 更新性能统计
        self._update_performance_stats()
        
        # 更新总检测次数
        with self._stats_lock:
            self._stats.total_detections += 1
    
    def _update_performance_stats(self):
        """更新性能统计"""
        with self._stats_lock:
            # 计算平均时间（保留最近100次）
            if len(self._detection_times) > 100:
                self._detection_times = self._detection_times[-100:]
            if len(self._cd_times) > 100:
                self._cd_times = self._cd_times[-100:]
            if len(self._ocr_times) > 100:
                self._ocr_times = self._ocr_times[-100:]
            if len(self._special_state_times) > 100:
                self._special_state_times = self._special_state_times[-100:]
            
            if self._detection_times:
                self._stats.avg_detection_time = sum(self._detection_times) / len(self._detection_times)
            if self._cd_times:
                self._stats.avg_cd_recognition_time = sum(self._cd_times) / len(self._cd_times)
            if self._ocr_times:
                self._stats.avg_ocr_time = sum(self._ocr_times) / len(self._ocr_times)
            if self._special_state_times:
                self._stats.avg_special_state_time = sum(self._special_state_times) / len(self._special_state_times)
    
    def _handle_detection_failure(self, error_msg: str):
        """处理检测失败
        
        Args:
            error_msg: 错误消息
        """
        self._consecutive_failures += 1
        
        with self._stats_lock:
            self._stats.failed_detections += 1
        
        logger.warning("Detection failure (%d/%d): %s",
                      self._consecutive_failures,
                      self._max_consecutive_failures,
                      error_msg)
        
        # 连续失败过多时自动暂停
        if self._consecutive_failures >= self._max_consecutive_failures:
            logger.error("Too many consecutive failures, pausing StateTracker")
            self.pause()
    
    def get_performance_stats(self) -> PerformanceStats:
        """获取性能统计
        
        Returns:
            性能统计数据
        """
        with self._stats_lock:
            # 返回副本
            return PerformanceStats(
                fps=self._stats.fps,
                avg_detection_time=self._stats.avg_detection_time,
                avg_cd_recognition_time=self._stats.avg_cd_recognition_time,
                avg_ocr_time=self._stats.avg_ocr_time,
                avg_special_state_time=self._stats.avg_special_state_time,
                total_detections=self._stats.total_detections,
                failed_detections=self._stats.failed_detections
            )
    
    def reset_stats(self):
        """重置性能统计"""
        with self._stats_lock:
            self._stats = PerformanceStats()
            self._detection_times.clear()
            self._cd_times.clear()
            self._ocr_times.clear()
            self._special_state_times.clear()
            self._frame_count = 0
            self._last_fps_update = time.time()
        
        logger.info("Performance stats reset")
