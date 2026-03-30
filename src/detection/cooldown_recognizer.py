"""CD时间识别器 - 使用OpenCV识别时钟式遮罩的CD进度"""

from typing import Optional, Dict
import numpy as np
import cv2

from src.logger import setup_logger

logger = setup_logger("cooldown_recognizer")


class CooldownRecognizer:
    """
    CD时间识别器
    
    职责：
    - 使用OpenCV图像处理识别技能冷却进度
    - 基于时钟式遮罩（透明黑白遮罩，无数字显示）
    
    方法：
    - 主要方案：OpenCV遮罩覆盖百分比识别（±5%精度）
    - 可选方案：角度计算（更精确但计算量更大）
    
    算法流程：
    1. BGR → HSV色彩空间转换
    2. 提取亮度通道（V通道）
    3. 二值化处理（区分遮罩和非遮罩区域）
    4. 形态学处理（去噪、平滑边缘）
    5. 计算遮罩覆盖百分比
    """

    def __init__(
        self, 
        mask_threshold: int = 100, 
        use_adaptive_threshold: bool = True,
        use_angle_method: bool = True
    ):
        """
        初始化识别器
        
        Args:
            mask_threshold: 遮罩二值化阈值（默认100）
            use_adaptive_threshold: 是否使用自适应阈值
            use_angle_method: 是否使用角度计算方法（更精确，默认True）
        """
        self.mask_threshold = mask_threshold
        self.use_adaptive_threshold = use_adaptive_threshold
        self.use_angle_method = use_angle_method
        
        # 结果缓存（避免重复计算相同帧）
        self.cache: Dict[int, float] = {}
        self.cache_max_size = 100

    def estimate_from_mask(self, icon_region: np.ndarray) -> float:
        """
        使用OpenCV识别时钟式遮罩的CD进度
        
        Args:
            icon_region: YOLO检测到的技能图标区域（BGR格式）
            
        Returns:
            CD进度百分比 (0.0-1.0)
            - 0.0 表示技能就绪（无遮罩）
            - 1.0 表示刚进入CD（完全遮罩）
            
        Note:
            默认使用角度计算方法（更精确），可切换到百分比方法
        """
        if icon_region is None or icon_region.size == 0:
            logger.warning("图标区域为空")
            return 0.0

        try:
            # 检查缓存
            cache_key = hash(icon_region.tobytes())
            if cache_key in self.cache:
                return self.cache[cache_key]

            # 根据配置选择识别方法
            if self.use_angle_method:
                # 使用角度计算方法（更精确）
                coverage = self._calculate_by_angle(icon_region)
            else:
                # 使用百分比方法（更快）
                coverage = self._calculate_by_percentage(icon_region)
            
            # 缓存结果
            self.cache[cache_key] = coverage
            if len(self.cache) > self.cache_max_size:
                # 删除最旧的缓存项
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]
            
            return coverage
            
        except Exception as e:
            logger.error(f"CD识别失败: {e}")
            return 0.0

    def _calculate_by_percentage(self, icon_region: np.ndarray) -> float:
        """
        方法1：遮罩覆盖百分比计算（快速，±5%精度）
        
        Args:
            icon_region: 技能图标区域
            
        Returns:
            CD进度 (0.0-1.0)
        """
        # 步骤1: 色彩空间转换
        hsv = cv2.cvtColor(icon_region, cv2.COLOR_BGR2HSV)
        
        # 步骤2: 提取亮度通道
        value_channel = hsv[:, :, 2]
        
        # 步骤3: 二值化处理
        if self.use_adaptive_threshold:
            binary_mask = cv2.adaptiveThreshold(
                value_channel,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY_INV,
                11, 2
            )
        else:
            _, binary_mask = cv2.threshold(
                value_channel,
                self.mask_threshold,
                255,
                cv2.THRESH_BINARY_INV
            )
        
        # 步骤4: 形态学处理
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_CLOSE, kernel)
        binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel)
        
        # 步骤5: 计算遮罩覆盖百分比
        mask_pixels = np.sum(binary_mask > 0)
        total_pixels = binary_mask.shape[0] * binary_mask.shape[1]
        
        if total_pixels == 0:
            coverage = 0.0
        else:
            coverage = mask_pixels / total_pixels
        
        # 步骤6: 边缘情况处理
        if coverage < 0.05:
            coverage = 0.0
        elif coverage > 0.95:
            coverage = 1.0
        
        return coverage

    def _calculate_by_angle(self, icon_region: np.ndarray) -> float:
        """
        方法2：角度计算（精确，适合技能CD）
        
        时钟式遮罩从12点钟方向顺时针扫描
        通过检测遮罩边缘的角度范围来精确计算CD进度
        
        Args:
            icon_region: 技能图标区域
            
        Returns:
            CD进度 (0.0-1.0)
        """
        # 获取二值化遮罩
        hsv = cv2.cvtColor(icon_region, cv2.COLOR_BGR2HSV)
        value_channel = hsv[:, :, 2]
        
        if self.use_adaptive_threshold:
            binary_mask = cv2.adaptiveThreshold(
                value_channel,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY_INV,
                11, 2
            )
        else:
            _, binary_mask = cv2.threshold(
                value_channel,
                self.mask_threshold,
                255,
                cv2.THRESH_BINARY_INV
            )
        
        # 形态学处理
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_CLOSE, kernel)
        binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel)
        
        # 查找遮罩轮廓
        contours, _ = cv2.findContours(
            binary_mask,
            cv2.RETR_EXTERNAL,
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        if not contours:
            return 0.0  # 无遮罩，技能就绪
        
        # 获取最大轮廓（主遮罩区域）
        main_contour = max(contours, key=cv2.contourArea)
        
        # 计算图标中心点
        h, w = icon_region.shape[:2]
        center_x, center_y = w / 2.0, h / 2.0
        
        # 收集所有边缘点的角度
        edge_angles = []
        
        points = main_contour.squeeze()
        if len(points.shape) == 1:
            points = points.reshape(1, -1)
        
        for point in points:
            if len(point) >= 2:
                px, py = float(point[0]), float(point[1])
                
                # 计算从中心到边缘点的角度
                dx = px - center_x
                dy = py - center_y
                
                # 使用atan2计算角度（弧度）
                angle_rad = np.arctan2(dy, dx)
                
                # 转换为度数，并调整为12点钟方向为0度
                # atan2返回[-π, π]，转换为[0, 360)
                # 然后旋转90度使12点钟为0度
                angle_deg = (np.degrees(angle_rad) + 90) % 360
                
                edge_angles.append(angle_deg)
        
        if not edge_angles:
            return 0.0
        
        # 对角度排序
        edge_angles.sort()
        
        # 找到最大的角度间隙（这是未被遮罩覆盖的区域）
        max_gap = 0
        gap_start = 0
        
        for i in range(len(edge_angles)):
            next_i = (i + 1) % len(edge_angles)
            
            if next_i == 0:
                # 处理跨越360度的情况
                gap = (360 - edge_angles[i]) + edge_angles[0]
            else:
                gap = edge_angles[next_i] - edge_angles[i]
            
            if gap > max_gap:
                max_gap = gap
                gap_start = edge_angles[i]
        
        # CD进度 = 遮罩覆盖的角度 / 360度
        covered_angle = 360 - max_gap
        coverage = covered_angle / 360.0
        
        # 边缘情况处理
        if coverage < 0.02:  # 小于7.2度（360*0.02）
            coverage = 0.0
        elif coverage > 0.98:  # 大于352.8度
            coverage = 1.0
        
        return coverage

    def detect_mask_coverage(self, icon_region: np.ndarray) -> float:
        """
        检测遮罩覆盖百分比（别名方法）
        
        Args:
            icon_region: 技能图标区域
            
        Returns:
            遮罩覆盖百分比 (0.0-1.0)
        """
        return self.estimate_from_mask(icon_region)

    def calculate_angle_from_mask(self, icon_region: np.ndarray) -> float:
        """
        角度计算方法（别名，调用内部实现）
        
        Args:
            icon_region: 技能图标区域
            
        Returns:
            CD进度百分比 (0.0-1.0)
        """
        return self._calculate_by_angle(icon_region)

    def is_skill_ready(self, icon_region: np.ndarray) -> bool:
        """
        快速判断技能是否就绪（无遮罩或遮罩极少）
        
        Args:
            icon_region: 技能图标区域
            
        Returns:
            技能是否就绪
        """
        coverage = self.estimate_from_mask(icon_region)
        # 角度法：小于7.2度（2%）视为就绪
        return coverage < 0.02

    def set_method(self, use_angle: bool) -> None:
        """
        切换识别方法
        
        Args:
            use_angle: True=角度计算（精确），False=百分比计算（快速）
        """
        self.use_angle_method = use_angle
        method_name = "角度计算" if use_angle else "百分比计算"
        logger.info(f"切换CD识别方法: {method_name}")
        
        # 清空缓存（方法改变后缓存失效）
        self.cache.clear()

    def set_threshold(self, threshold: int) -> None:
        """
        设置遮罩二值化阈值
        
        Args:
            threshold: 新的阈值（0-255）
        """
        self.mask_threshold = max(0, min(255, threshold))
        logger.info(f"设置遮罩阈值: {self.mask_threshold}")
        
        # 清空缓存（阈值改变后缓存失效）
        self.cache.clear()

    def clear_cache(self) -> None:
        """清空结果缓存"""
        self.cache.clear()

    def get_stats(self) -> dict:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        return {
            "mask_threshold": self.mask_threshold,
            "use_adaptive_threshold": self.use_adaptive_threshold,
            "use_angle_method": self.use_angle_method,
            "method_name": "角度计算" if self.use_angle_method else "百分比计算",
            "cache_size": len(self.cache),
            "cache_max_size": self.cache_max_size,
        }
