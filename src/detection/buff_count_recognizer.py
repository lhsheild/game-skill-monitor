"""Buff层数识别器 - 使用OCR识别技能图标上的Buff层数"""

from typing import Optional, Dict
import numpy as np
import cv2

from src.logger import setup_logger

logger = setup_logger("buff_count_recognizer")


class BuffCountRecognizer:
    """
    Buff层数识别器
    
    职责：
    - 使用OCR识别技能图标上显示的Buff层数
    - 支持PaddleOCR（推荐）和EasyOCR（备选）
    
    特性：
    - 轻量级模型，推理速度快（<20ms）
    - 支持1-99范围的数字识别
    - 图像预处理优化（放大、二值化、去噪）
    - 结果缓存和多帧平滑
    """

    def __init__(
        self,
        ocr_engine: str = "paddleocr",
        confidence_threshold: float = 0.6,
    ):
        """
        初始化识别器
        
        Args:
            ocr_engine: OCR引擎选择 ('paddleocr' 或 'easyocr')
            confidence_threshold: 置信度阈值
        """
        self.ocr_engine = ocr_engine
        self.confidence_threshold = confidence_threshold
        
        # OCR实例
        self.paddle_ocr = None
        self.easy_ocr = None
        
        # 结果缓存
        self.cache: Dict[int, Optional[int]] = {}
        self.cache_max_size = 50
        
        # 多帧平滑（连续识别到相同数字才确认）
        self.smooth_buffer: Dict[str, list] = {}
        self.smooth_window = 3  # 需要连续3帧相同
        
        # 初始化OCR引擎
        self._init_ocr_engine()

    def _init_ocr_engine(self) -> None:
        """初始化OCR引擎"""
        try:
            if self.ocr_engine == "paddleocr":
                from paddleocr import PaddleOCR
                
                # 初始化PaddleOCR（仅识别，不分类）
                self.paddle_ocr = PaddleOCR(
                    use_angle_cls=False,  # 不使用角度分类
                    lang="en",  # 英文模式（数字识别）
                    show_log=False,  # 不显示日志
                )
                logger.info("PaddleOCR初始化成功")
                
            elif self.ocr_engine == "easyocr":
                import easyocr
                
                # 初始化EasyOCR
                self.easy_ocr = easyocr.Reader(
                    ["en"],  # 英文（数字）
                    gpu=False,  # 使用CPU（避免与YOLO竞争GPU）
                )
                logger.info("EasyOCR初始化成功")
                
            else:
                raise ValueError(f"不支持的OCR引擎: {self.ocr_engine}")
                
        except ImportError as e:
            logger.error(f"OCR引擎导入失败: {e}")
            logger.warning("Buff层数识别功能将不可用")
        except Exception as e:
            logger.error(f"OCR引擎初始化失败: {e}")

    def recognize_count(self, icon_region: np.ndarray, skill_id: str = "") -> Optional[int]:
        """
        识别技能图标上的Buff层数
        
        Args:
            icon_region: 技能图标区域（BGR格式）
            skill_id: 技能ID（用于多帧平滑）
            
        Returns:
            识别到的层数（1-99），如果无法识别返回None
        """
        if icon_region is None or icon_region.size == 0:
            return None

        if self.paddle_ocr is None and self.easy_ocr is None:
            return None

        try:
            # 检查缓存
            cache_key = hash(icon_region.tobytes())
            if cache_key in self.cache:
                return self.cache[cache_key]

            # 步骤1: 提取数字区域
            number_region = self.extract_number_region(icon_region)
            if number_region is None:
                return None
            
            # 步骤2: 图像预处理
            processed = self.preprocess_for_ocr(number_region)
            
            # 步骤3: OCR识别
            text = None
            confidence = 0.0
            
            if self.ocr_engine == "paddleocr" and self.paddle_ocr:
                result = self.paddle_ocr.ocr(processed, cls=False)
                if result and len(result) > 0 and result[0]:
                    # PaddleOCR返回格式: [[[box], (text, confidence)], ...]
                    text = result[0][0][1][0]
                    confidence = result[0][0][1][1]
                    
            elif self.ocr_engine == "easyocr" and self.easy_ocr:
                result = self.easy_ocr.readtext(processed)
                if result:
                    # EasyOCR返回格式: [(box, text, confidence), ...]
                    text = result[0][1]
                    confidence = result[0][2]
            
            # 检查置信度
            if confidence < self.confidence_threshold:
                logger.debug(f"OCR置信度过低: {confidence:.2f}")
                return None
            
            # 步骤4: 验证和转换
            count = self.validate_count(text)
            
            # 多帧平滑
            if skill_id and count is not None:
                count = self._smooth_result(skill_id, count)
            
            # 缓存结果
            self.cache[cache_key] = count
            if len(self.cache) > self.cache_max_size:
                oldest_key = next(iter(self.cache))
                del self.cache[oldest_key]
            
            return count
            
        except Exception as e:
            logger.error(f"Buff层数识别失败: {e}")
            return None

    def extract_number_region(self, icon_region: np.ndarray) -> Optional[np.ndarray]:
        """
        从技能图标中提取数字显示区域
        
        Buff层数通常在右下角或右上角，占图标的约1/4区域
        
        Args:
            icon_region: 技能图标区域
            
        Returns:
            数字区域，如果未找到返回None
        """
        if icon_region is None or icon_region.size == 0:
            return None

        try:
            h, w = icon_region.shape[:2]
            
            # 定义可能的数字位置（右下角、右上角）
            regions = [
                icon_region[int(h*0.6):h, int(w*0.6):w],  # 右下角
                icon_region[0:int(h*0.4), int(w*0.6):w],  # 右上角
            ]
            
            # 选择对比度最高的区域（数字通常有高对比度）
            best_region = None
            max_contrast = 0
            
            for region in regions:
                if region.size == 0:
                    continue
                    
                gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
                contrast = np.std(gray)
                
                if contrast > max_contrast:
                    max_contrast = contrast
                    best_region = region
            
            # 对比度阈值：过低说明没有数字
            if max_contrast < 20:
                return None
            
            return best_region
            
        except Exception as e:
            logger.error(f"提取数字区域失败: {e}")
            return None

    def preprocess_for_ocr(self, icon_region: np.ndarray) -> np.ndarray:
        """
        OCR预处理：提高数字识别准确率
        
        处理步骤：
        1. 转换为灰度图
        2. 放大图像（OCR对小图像识别效果差）
        3. 二值化（增强对比度）
        4. 去噪
        5. 形态学处理（连接断裂的笔画）
        
        Args:
            icon_region: 图标区域
            
        Returns:
            预处理后的图像
        """
        try:
            # 转换为灰度图
            if len(icon_region.shape) == 3:
                gray = cv2.cvtColor(icon_region, cv2.COLOR_BGR2GRAY)
            else:
                gray = icon_region
            
            # 放大图像（OCR对小图像识别效果差）
            scale_factor = 3
            h, w = gray.shape
            enlarged = cv2.resize(
                gray,
                (w * scale_factor, h * scale_factor),
                interpolation=cv2.INTER_CUBIC
            )
            
            # 二值化：增强对比度
            # 使用自适应阈值，适应不同亮度背景
            binary = cv2.adaptiveThreshold(
                enlarged,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY,
                11,  # 邻域大小
                2    # 常数
            )
            
            # 去噪
            denoised = cv2.fastNlMeansDenoising(binary, h=10)
            
            # 形态学处理：连接断裂的笔画
            kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
            processed = cv2.morphologyEx(denoised, cv2.MORPH_CLOSE, kernel)
            
            return processed
            
        except Exception as e:
            logger.error(f"OCR预处理失败: {e}")
            return icon_region

    def validate_count(self, text: Optional[str]) -> Optional[int]:
        """
        验证OCR结果是否为有效的Buff层数
        
        Args:
            text: OCR识别的文本
            
        Returns:
            有效的层数（1-99），否则返回None
        """
        if not text:
            return None

        try:
            # 移除非数字字符
            digits = ''.join(filter(str.isdigit, text))
            
            if not digits:
                return None
            
            count = int(digits)
            
            # Buff层数通常在1-99范围内
            if 1 <= count <= 99:
                return count
            else:
                logger.debug(f"Buff层数超出范围: {count}")
                return None
                
        except ValueError:
            return None

    def _smooth_result(self, skill_id: str, count: int) -> Optional[int]:
        """
        多帧平滑：连续多帧识别到相同数字才确认
        
        Args:
            skill_id: 技能ID
            count: 当前识别的层数
            
        Returns:
            平滑后的层数
        """
        if skill_id not in self.smooth_buffer:
            self.smooth_buffer[skill_id] = []
        
        buffer = self.smooth_buffer[skill_id]
        buffer.append(count)
        
        # 保持窗口大小
        if len(buffer) > self.smooth_window:
            buffer.pop(0)
        
        # 检查是否连续相同
        if len(buffer) >= self.smooth_window:
            if all(c == buffer[0] for c in buffer):
                return buffer[0]
        
        return None

    def clear_cache(self) -> None:
        """清空缓存"""
        self.cache.clear()
        self.smooth_buffer.clear()

    def get_stats(self) -> dict:
        """
        获取统计信息
        
        Returns:
            统计信息字典
        """
        return {
            "ocr_engine": self.ocr_engine,
            "confidence_threshold": self.confidence_threshold,
            "cache_size": len(self.cache),
            "smooth_window": self.smooth_window,
            "is_initialized": (self.paddle_ocr is not None or self.easy_ocr is not None),
        }
