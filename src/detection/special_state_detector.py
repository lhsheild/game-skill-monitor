"""特殊状态检测器 - 检测技能图标的高亮、闪烁、发光等特殊状态"""

import cv2
import numpy as np
from collections import deque
from typing import Optional, Tuple
from src.models.skill_state import SpecialState


class SpecialStateDetector:
    """特殊状态检测器
    
    检测技能图标的特殊视觉状态：
    - HIGHLIGHTED: 高亮状态（亮度显著提升，边缘发光）
    - BLINKING: 闪烁状态（亮度周期性波动）
    - GLOWING: 发光状态（整体发光效果）
    - COLOR_SHIFTED: 颜色变化（色调或饱和度显著变化）
    """
    
    def __init__(
        self,
        highlight_threshold: float = 1.3,
        blink_history_size: int = 5,
        blink_variance_threshold: float = 400.0,
        color_shift_threshold: float = 30.0
    ):
        """初始化特殊状态检测器
        
        Args:
            highlight_threshold: 高亮检测阈值（相对于正常亮度的倍数）
            blink_history_size: 闪烁检测的历史帧数
            blink_variance_threshold: 闪烁检测的亮度方差阈值
            color_shift_threshold: 颜色变化检测的色调差异阈值（度）
        """
        self.highlight_threshold = highlight_threshold
        self.blink_history_size = blink_history_size
        self.blink_variance_threshold = blink_variance_threshold
        self.color_shift_threshold = color_shift_threshold
        
        # 历史帧管理（用于闪烁检测）
        # key: 技能ID, value: deque of brightness values
        self.brightness_history: dict[str, deque] = {}
        
        # 基准状态缓存（用于对比）
        # key: 技能ID, value: (baseline_brightness, baseline_hue, baseline_saturation)
        self.baseline_cache: dict[str, Tuple[float, float, float]] = {}
    
    def get_special_state(
        self,
        icon_image: np.ndarray,
        skill_id: str,
        baseline_image: Optional[np.ndarray] = None
    ) -> SpecialState:
        """综合判断技能图标的特殊状态
        
        Args:
            icon_image: 技能图标图像（BGR格式）
            skill_id: 技能唯一标识符（用于历史帧管理）
            baseline_image: 基准图像（正常状态的图标，用于对比）
        
        Returns:
            检测到的特殊状态
        """
        if icon_image is None or icon_image.size == 0:
            return SpecialState.NORMAL
        
        # 计算当前亮度
        current_brightness = self.analyze_brightness(icon_image)
        
        # 更新亮度历史
        if skill_id not in self.brightness_history:
            self.brightness_history[skill_id] = deque(maxlen=self.blink_history_size)
        self.brightness_history[skill_id].append(current_brightness)
        
        # 如果提供了基准图像，更新基准缓存
        if baseline_image is not None:
            baseline_brightness = self.analyze_brightness(baseline_image)
            baseline_hsv = cv2.cvtColor(baseline_image, cv2.COLOR_BGR2HSV)
            baseline_hue = np.mean(baseline_hsv[:, :, 0])
            baseline_saturation = np.mean(baseline_hsv[:, :, 1])
            self.baseline_cache[skill_id] = (baseline_brightness, baseline_hue, baseline_saturation)
        
        # 检测闪烁（优先级最高，因为闪烁需要多帧历史）
        if self.detect_blink(skill_id):
            return SpecialState.BLINKING
        
        # 检测颜色变化
        if baseline_image is not None or skill_id in self.baseline_cache:
            if self.detect_color_shift(icon_image, skill_id):
                return SpecialState.COLOR_SHIFTED
        
        # 检测高亮/发光
        highlight_result = self.detect_highlight(icon_image, baseline_image, skill_id)
        if highlight_result != SpecialState.NORMAL:
            return highlight_result
        
        return SpecialState.NORMAL
    
    def detect_highlight(
        self,
        icon_image: np.ndarray,
        baseline_image: Optional[np.ndarray] = None,
        skill_id: Optional[str] = None
    ) -> SpecialState:
        """检测高亮状态
        
        通过分析亮度和边缘发光效果判断是否为高亮状态
        
        Args:
            icon_image: 技能图标图像
            baseline_image: 基准图像（可选）
            skill_id: 技能ID（用于查找缓存的基准）
        
        Returns:
            HIGHLIGHTED, GLOWING, 或 NORMAL
        """
        current_brightness = self.analyze_brightness(icon_image)
        
        # 获取基准亮度
        baseline_brightness = None
        if baseline_image is not None:
            baseline_brightness = self.analyze_brightness(baseline_image)
        elif skill_id and skill_id in self.baseline_cache:
            baseline_brightness = self.baseline_cache[skill_id][0]
        
        # 如果有基准，计算相对亮度
        if baseline_brightness is not None:
            brightness_ratio = current_brightness / (baseline_brightness + 1e-6)
            if brightness_ratio >= self.highlight_threshold:
                # 检测边缘发光（高亮的特征）
                if self._has_edge_glow(icon_image):
                    return SpecialState.HIGHLIGHTED
                else:
                    return SpecialState.GLOWING
        else:
            # 没有基准时，使用绝对阈值
            if current_brightness > 180:  # 高亮度阈值
                if self._has_edge_glow(icon_image):
                    return SpecialState.HIGHLIGHTED
                else:
                    return SpecialState.GLOWING
        
        return SpecialState.NORMAL
    
    def detect_blink(self, skill_id: str) -> bool:
        """检测闪烁状态
        
        通过分析多帧历史的亮度变化判断是否在闪烁
        
        Args:
            skill_id: 技能ID
        
        Returns:
            是否检测到闪烁
        """
        if skill_id not in self.brightness_history:
            return False
        
        history = self.brightness_history[skill_id]
        
        # 需要足够的历史帧
        if len(history) < self.blink_history_size:
            return False
        
        # 计算亮度方差
        brightness_values = np.array(list(history))
        variance = np.var(brightness_values)
        
        # 方差大表示亮度波动大，可能是闪烁
        if variance >= self.blink_variance_threshold:
            # 进一步验证：检查是否有周期性（至少有一次亮度上升和下降）
            diffs = np.diff(brightness_values)
            has_increase = np.any(diffs > 20)
            has_decrease = np.any(diffs < -20)
            return has_increase and has_decrease
        
        return False
    
    def analyze_brightness(self, image: np.ndarray) -> float:
        """计算图像的平均亮度
        
        Args:
            image: 输入图像（BGR格式）
        
        Returns:
            平均亮度值（0-255）
        """
        if image is None or image.size == 0:
            return 0.0
        
        # 转换到HSV色彩空间，V通道代表亮度
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        brightness = np.mean(hsv[:, :, 2])
        return float(brightness)
    
    def detect_color_shift(
        self,
        icon_image: np.ndarray,
        skill_id: str
    ) -> bool:
        """检测颜色变化
        
        通过比较当前图像和基准图像的色调和饱和度判断颜色是否发生变化
        
        Args:
            icon_image: 当前技能图标图像
            skill_id: 技能ID
        
        Returns:
            是否检测到颜色变化
        """
        if skill_id not in self.baseline_cache:
            return False
        
        # 获取基准色调和饱和度
        _, baseline_hue, baseline_saturation = self.baseline_cache[skill_id]
        
        # 计算当前色调和饱和度
        hsv = cv2.cvtColor(icon_image, cv2.COLOR_BGR2HSV)
        current_hue = np.mean(hsv[:, :, 0])
        current_saturation = np.mean(hsv[:, :, 1])
        
        # 计算色调差异（考虑色调的循环性，0和180接近）
        hue_diff = abs(current_hue - baseline_hue)
        if hue_diff > 90:  # 色调是0-180的循环
            hue_diff = 180 - hue_diff
        
        # 计算饱和度差异
        saturation_diff = abs(current_saturation - baseline_saturation)
        
        # 如果色调或饱和度变化显著，判定为颜色变化
        return hue_diff >= self.color_shift_threshold or saturation_diff >= 50
    
    def _has_edge_glow(self, image: np.ndarray) -> bool:
        """检测图像边缘是否有发光效果
        
        Args:
            image: 输入图像
        
        Returns:
            是否有边缘发光
        """
        # 转换为灰度图
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 使用Sobel算子检测边缘
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        edge_magnitude = np.sqrt(sobelx**2 + sobely**2)
        
        # 计算边缘区域的平均强度
        edge_threshold = np.percentile(edge_magnitude, 90)
        edge_mask = edge_magnitude > edge_threshold
        
        if np.sum(edge_mask) == 0:
            return False
        
        # 计算边缘区域的平均亮度
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        edge_brightness = np.mean(hsv[:, :, 2][edge_mask])
        
        # 边缘亮度高于整体亮度表示有发光效果
        overall_brightness = np.mean(hsv[:, :, 2])
        return edge_brightness > overall_brightness * 1.2
    
    def reset_history(self, skill_id: Optional[str] = None):
        """重置历史数据
        
        Args:
            skill_id: 要重置的技能ID，如果为None则重置所有
        """
        if skill_id is None:
            self.brightness_history.clear()
            self.baseline_cache.clear()
        else:
            if skill_id in self.brightness_history:
                del self.brightness_history[skill_id]
            if skill_id in self.baseline_cache:
                del self.baseline_cache[skill_id]
