"""日志系统配置"""

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logger(
    name: str = "macro_tool",
    log_file: Optional[str] = None,
    log_level: str = "INFO",
) -> logging.Logger:
    """
    设置日志系统

    Args:
        name: 日志器名称
        log_file: 日志文件路径
        log_level: 日志级别

    Returns:
        配置好的日志器
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, log_level.upper()))

    # 避免重复添加处理器
    if logger.handlers:
        return logger

    # 日志格式
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # 控制台处理器
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # 文件处理器
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)

        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


# 全局日志器缓存
_loggers = {}


def get_logger(name: str = "macro_tool") -> logging.Logger:
    """
    获取日志器（单例模式）
    
    Args:
        name: 日志器名称
    
    Returns:
        日志器实例
    """
    if name not in _loggers:
        log_file = "logs/app.log"
        _loggers[name] = setup_logger(name, log_file)
    
    return _loggers[name]


# 创建默认日志器
default_logger = get_logger()
