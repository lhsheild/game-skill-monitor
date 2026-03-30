"""启动画面 - 显示初始化进度"""

from PyQt6.QtWidgets import QSplashScreen, QProgressBar, QLabel, QVBoxLayout, QWidget
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont


class SplashScreen(QSplashScreen):
    """启动画面
    
    显示应用程序初始化进度
    """
    
    def __init__(self, width=400, height=300):
        """初始化启动画面
        
        Args:
            width: 宽度
            height: 高度
        """
        # 创建空白图像
        pixmap = QPixmap(width, height)
        pixmap.fill(QColor(45, 45, 48))  # 深灰色背景
        
        super().__init__(pixmap)
        
        self.setWindowFlags(Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.FramelessWindowHint)
        
        # 绘制标题和版本
        self._draw_content()
        
        # 进度信息
        self._current_step = 0
        self._total_steps = 0
        self._message = "Initializing..."
    
    def _draw_content(self):
        """绘制启动画面内容"""
        pixmap = self.pixmap()
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # 标题
        title_font = QFont("Arial", 20, QFont.Weight.Bold)
        painter.setFont(title_font)
        painter.setPen(QColor(255, 255, 255))
        title_rect = pixmap.rect().adjusted(0, 60, 0, 0)  # 从顶部60px开始
        painter.drawText(
            title_rect,
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
            "游戏技能监控宏工具"
        )
        
        # 副标题
        subtitle_font = QFont("Arial", 10)
        painter.setFont(subtitle_font)
        painter.setPen(QColor(200, 200, 200))
        subtitle_rect = pixmap.rect().adjusted(0, 100, 0, 0)  # 从顶部100px开始
        painter.drawText(
            subtitle_rect,
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
            "基于 YOLO26 AI 检测"
        )
        
        # 版本
        painter.drawText(
            pixmap.rect().adjusted(0, 0, -10, -10),
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom,
            "v1.0.0"
        )
        
        painter.end()
        self.setPixmap(pixmap)
    
    def show_progress(self, current: int, total: int, message: str):
        """显示进度
        
        Args:
            current: 当前步骤
            total: 总步骤数
            message: 进度消息
        """
        self._current_step = current
        self._total_steps = total
        self._message = message
        
        # 更新显示
        progress_text = f"[{current}/{total}] {message}"
        self.showMessage(
            progress_text,
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom,
            QColor(255, 255, 255)
        )
