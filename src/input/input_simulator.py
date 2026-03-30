"""输入模拟器 - 模拟键盘鼠标输入"""

import time
import random
from typing import Optional
from pynput.keyboard import Controller as KeyboardController, Key
from pynput.mouse import Controller as MouseController, Button

from src.logger import get_logger

logger = get_logger(__name__)


class InputSimulator:
    """输入模拟器
    
    使用pynput库模拟键盘和鼠标输入：
    - 按键按下和释放
    - 鼠标点击
    - 精确延迟
    - 随机化延迟（模拟人类行为）
    - 输入事件日志记录
    """
    
    def __init__(
        self,
        enable_randomization: bool = True,
        randomization_variance: float = 0.02
    ):
        """初始化输入模拟器
        
        Args:
            enable_randomization: 是否启用随机化
            randomization_variance: 随机化方差（秒），用于高斯分布
        """
        self.keyboard = KeyboardController()
        self.mouse = MouseController()
        
        self.enable_randomization = enable_randomization
        self.randomization_variance = randomization_variance
        
        # 输入事件日志
        self._event_log = []
        self._max_log_size = 1000
        
        logger.info(
            "InputSimulator initialized (randomization: %s, variance: %.3fs)",
            enable_randomization,
            randomization_variance
        )
    
    def press_key(self, key: str, duration_ms: int = 50):
        """按下按键并保持指定时长
        
        Args:
            key: 按键名称（例如 'a', 'space', 'ctrl', 'f1'）
            duration_ms: 按键保持时长（毫秒）
        """
        try:
            # 解析按键
            parsed_key = self._parse_key(key)
            
            # 按下
            self.keyboard.press(parsed_key)
            self._log_event("key_press", key, duration_ms)
            
            # 保持时长（带随机化）
            actual_duration = self._apply_randomization(duration_ms / 1000.0)
            time.sleep(actual_duration)
            
            # 释放
            self.keyboard.release(parsed_key)
            self._log_event("key_release", key)
            
            logger.debug("Pressed key '%s' for %.1fms", key, actual_duration * 1000)
        
        except Exception as e:
            logger.error("Failed to press key '%s': %s", key, e)
    
    def release_key(self, key: str):
        """释放按键
        
        Args:
            key: 按键名称
        """
        try:
            parsed_key = self._parse_key(key)
            self.keyboard.release(parsed_key)
            self._log_event("key_release", key)
            
            logger.debug("Released key '%s'", key)
        
        except Exception as e:
            logger.error("Failed to release key '%s': %s", key, e)
    
    def click_mouse(
        self,
        x: int,
        y: int,
        button: str = "left",
        click_count: int = 1
    ):
        """鼠标点击指定坐标
        
        Args:
            x: X坐标
            y: Y坐标
            button: 鼠标按钮（'left', 'right', 'middle'）
            click_count: 点击次数
        """
        try:
            # 移动鼠标
            self.mouse.position = (x, y)
            
            # 解析按钮
            mouse_button = self._parse_mouse_button(button)
            
            # 点击
            for _ in range(click_count):
                self.mouse.click(mouse_button)
                self._log_event("mouse_click", f"{button} at ({x}, {y})")
                
                # 多次点击时添加间隔
                if click_count > 1:
                    time.sleep(self._apply_randomization(0.05))
            
            logger.debug("Clicked %s button at (%d, %d) x%d", button, x, y, click_count)
        
        except Exception as e:
            logger.error("Failed to click mouse at (%d, %d): %s", x, y, e)
    
    def delay(self, milliseconds: float):
        """精确延迟
        
        Args:
            milliseconds: 延迟时长（毫秒）
        """
        actual_delay = self._apply_randomization(milliseconds / 1000.0)
        time.sleep(actual_delay)
        self._log_event("delay", f"{actual_delay * 1000:.1f}ms")
        
        logger.debug("Delayed %.1fms", actual_delay * 1000)
    
    def set_randomization(self, enable: bool, variance: Optional[float] = None):
        """配置随机化参数
        
        Args:
            enable: 是否启用随机化
            variance: 随机化方差（秒），None表示保持当前值
        """
        self.enable_randomization = enable
        if variance is not None:
            self.randomization_variance = variance
        
        logger.info(
            "Randomization updated (enabled: %s, variance: %.3fs)",
            enable,
            self.randomization_variance
        )
    
    def _apply_randomization(self, base_time: float) -> float:
        """应用随机化到时间值
        
        使用高斯分布模拟人类行为的不确定性
        
        Args:
            base_time: 基础时间（秒）
        
        Returns:
            随机化后的时间（秒）
        """
        if not self.enable_randomization:
            return base_time
        
        # 高斯分布：均值=base_time，标准差=variance
        randomized = random.gauss(base_time, self.randomization_variance)
        
        # 确保不为负数
        return max(0.001, randomized)
    
    def _parse_key(self, key_str: str):
        """解析按键字符串
        
        Args:
            key_str: 按键字符串
        
        Returns:
            pynput Key对象或字符
        """
        # 特殊按键映射
        special_keys = {
            "space": Key.space,
            "enter": Key.enter,
            "tab": Key.tab,
            "esc": Key.esc,
            "escape": Key.esc,
            "backspace": Key.backspace,
            "delete": Key.delete,
            "shift": Key.shift,
            "ctrl": Key.ctrl,
            "alt": Key.alt,
            "cmd": Key.cmd,
            "up": Key.up,
            "down": Key.down,
            "left": Key.left,
            "right": Key.right,
            "home": Key.home,
            "end": Key.end,
            "page_up": Key.page_up,
            "page_down": Key.page_down,
        }
        
        # 功能键 F1-F12
        for i in range(1, 13):
            special_keys[f"f{i}"] = getattr(Key, f"f{i}")
        
        key_lower = key_str.lower()
        
        if key_lower in special_keys:
            return special_keys[key_lower]
        
        # 普通字符键
        if len(key_str) == 1:
            return key_str
        
        logger.warning("Unknown key: %s, treating as literal", key_str)
        return key_str
    
    def _parse_mouse_button(self, button_str: str) -> Button:
        """解析鼠标按钮字符串
        
        Args:
            button_str: 按钮字符串
        
        Returns:
            pynput Button对象
        """
        button_map = {
            "left": Button.left,
            "right": Button.right,
            "middle": Button.middle,
        }
        
        button_lower = button_str.lower()
        if button_lower in button_map:
            return button_map[button_lower]
        
        logger.warning("Unknown mouse button: %s, using left", button_str)
        return Button.left
    
    def _log_event(self, event_type: str, details: str, duration: Optional[int] = None):
        """记录输入事件
        
        Args:
            event_type: 事件类型
            details: 事件详情
            duration: 持续时间（可选）
        """
        event = {
            "timestamp": time.time(),
            "type": event_type,
            "details": details
        }
        
        if duration is not None:
            event["duration_ms"] = duration
        
        self._event_log.append(event)
        
        # 限制日志大小
        if len(self._event_log) > self._max_log_size:
            self._event_log = self._event_log[-self._max_log_size:]
    
    def get_event_log(self, count: Optional[int] = None):
        """获取输入事件日志
        
        Args:
            count: 返回最近N条记录，None表示全部
        
        Returns:
            事件日志列表
        """
        if count is None:
            return self._event_log.copy()
        return self._event_log[-count:]
    
    def clear_event_log(self):
        """清空事件日志"""
        self._event_log.clear()
        logger.debug("Event log cleared")
