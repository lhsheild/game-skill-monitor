"""配置管理器"""

import os
import yaml
import time
import threading
from pathlib import Path
from typing import Optional
from dataclasses import asdict
from copy import deepcopy

from src.models import Config
from src.logger import get_logger

logger = get_logger(__name__)


class ConfigManager:
    """配置管理器 - 负责加载、保存和管理配置文件
    
    功能：
    - 加载和保存配置文件（YAML格式）
    - 配置文件管理（创建、切换、删除、列出）
    - 配置验证和默认值填充
    - 自动保存机制（防抖1秒）
    - 配置文件损坏的错误恢复
    """

    def __init__(self, config_dir: str = "config"):
        """初始化配置管理器
        
        Args:
            config_dir: 配置文件目录
        """
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.current_profile = "default"
        self.current_config: Optional[Config] = None
        
        # 自动保存机制
        self._auto_save_enabled = True
        self._auto_save_delay = 1.0  # 防抖延迟（秒）
        self._auto_save_timer: Optional[threading.Timer] = None
        self._auto_save_lock = threading.Lock()
        self._config_dirty = False
        
        logger.info("ConfigManager initialized with config_dir: %s", config_dir)

    def load_config(self, profile: str = "default") -> Config:
        """从YAML文件加载配置
        
        Args:
            profile: 配置文件名称
        
        Returns:
            配置对象
        """
        config_file = self.config_dir / f"{profile}.yaml"

        if not config_file.exists():
            # 配置文件不存在，返回默认配置
            logger.info("Config file not found: %s, using default config", config_file)
            config = Config()
            # 保存默认配置
            self.save_config(config, profile)
            return config

        try:
            with open(config_file, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
                if data is None:
                    logger.warning("Config file is empty: %s, using default config", config_file)
                    return Config()
                
                # 验证和填充默认值
                config = self._validate_and_fill_defaults(data)
                logger.info("Config loaded successfully: %s", profile)
                return config
        
        except yaml.YAMLError as e:
            logger.error("YAML parsing error in config file %s: %s", config_file, e)
            return self._recover_from_corrupted_config(config_file, profile)
        
        except Exception as e:
            logger.error("Failed to load config file %s: %s", config_file, e, exc_info=True)
            return self._recover_from_corrupted_config(config_file, profile)

    def save_config(self, config: Config, profile: Optional[str] = None) -> bool:
        """保存配置到YAML文件
        
        Args:
            config: 配置对象
            profile: 配置文件名称，None表示使用当前配置文件
        
        Returns:
            是否保存成功
        """
        if profile is None:
            profile = self.current_profile

        config_file = self.config_dir / f"{profile}.yaml"
        backup_file = self.config_dir / f"{profile}.yaml.bak"

        try:
            # 如果配置文件存在，先备份
            if config_file.exists():
                import shutil
                shutil.copy2(config_file, backup_file)
            
            # 保存配置
            with open(config_file, "w", encoding="utf-8") as f:
                yaml.dump(asdict(config), f, allow_unicode=True, default_flow_style=False)
            
            logger.info("Config saved successfully: %s", profile)
            self._config_dirty = False
            return True
        
        except Exception as e:
            logger.error("Failed to save config file %s: %s", config_file, e, exc_info=True)
            
            # 如果保存失败且有备份，尝试恢复
            if backup_file.exists():
                try:
                    import shutil
                    shutil.copy2(backup_file, config_file)
                    logger.info("Restored config from backup: %s", profile)
                except Exception as restore_error:
                    logger.error("Failed to restore config from backup: %s", restore_error)
            
            return False

    def create_profile(self, name: str, base_profile: Optional[str] = None) -> bool:
        """创建新配置文件
        
        Args:
            name: 新配置文件名称
            base_profile: 基础配置文件名称（复制配置），None表示使用默认配置
        
        Returns:
            是否创建成功
        """
        if base_profile:
            # 从现有配置复制
            base_config = self.load_config(base_profile)
            success = self.save_config(base_config, name)
        else:
            # 创建默认配置
            config = Config()
            success = self.save_config(config, name)
        
        if success:
            logger.info("Created new profile: %s", name)
        else:
            logger.error("Failed to create profile: %s", name)
        
        return success

    def switch_profile(self, name: str) -> Config:
        """切换配置文件
        
        Args:
            name: 配置文件名称
        
        Returns:
            加载的配置对象
        """
        # 如果当前配置有未保存的更改，先保存
        if self._config_dirty and self.current_config:
            logger.info("Saving current config before switching profile")
            self.save_config(self.current_config, self.current_profile)
        
        # 切换配置文件
        self.current_profile = name
        self.current_config = self.load_config(name)
        self._config_dirty = False
        
        logger.info("Switched to profile: %s", name)
        return self.current_config

    def list_profiles(self) -> list[str]:
        """列出所有配置文件
        
        Returns:
            配置文件名称列表
        """
        profiles = []
        for file in self.config_dir.glob("*.yaml"):
            # 排除备份文件
            if not file.name.endswith(".bak"):
                profiles.append(file.stem)
        return sorted(profiles)
    
    def delete_profile(self, name: str) -> bool:
        """删除配置文件
        
        Args:
            name: 配置文件名称
        
        Returns:
            是否删除成功
        """
        if name == "default":
            logger.warning("Cannot delete default profile")
            return False
        
        if name == self.current_profile:
            logger.warning("Cannot delete current profile: %s", name)
            return False
        
        config_file = self.config_dir / f"{name}.yaml"
        backup_file = self.config_dir / f"{name}.yaml.bak"
        
        try:
            if config_file.exists():
                config_file.unlink()
            if backup_file.exists():
                backup_file.unlink()
            
            logger.info("Deleted profile: %s", name)
            return True
        
        except Exception as e:
            logger.error("Failed to delete profile %s: %s", name, e)
            return False
    
    def update_config(self, config: Config):
        """更新当前配置并触发自动保存
        
        Args:
            config: 新的配置对象
        """
        self.current_config = config
        self._config_dirty = True
        
        # 触发自动保存
        if self._auto_save_enabled:
            self._schedule_auto_save()
    
    def _schedule_auto_save(self):
        """调度自动保存（防抖）"""
        with self._auto_save_lock:
            # 取消之前的定时器
            if self._auto_save_timer:
                self._auto_save_timer.cancel()
            
            # 创建新的定时器
            self._auto_save_timer = threading.Timer(
                self._auto_save_delay,
                self._auto_save_callback
            )
            self._auto_save_timer.daemon = True
            self._auto_save_timer.start()
    
    def _auto_save_callback(self):
        """自动保存回调"""
        if self._config_dirty and self.current_config:
            logger.debug("Auto-saving config: %s", self.current_profile)
            self.save_config(self.current_config, self.current_profile)
    
    def set_auto_save(self, enabled: bool, delay: Optional[float] = None):
        """设置自动保存
        
        Args:
            enabled: 是否启用自动保存
            delay: 防抖延迟（秒），None表示保持当前值
        """
        self._auto_save_enabled = enabled
        if delay is not None:
            self._auto_save_delay = delay
        
        logger.info("Auto-save %s (delay: %.1fs)", "enabled" if enabled else "disabled", self._auto_save_delay)
    
    def _validate_and_fill_defaults(self, data: dict) -> Config:
        """验证配置数据并填充默认值
        
        Args:
            data: 配置数据字典
        
        Returns:
            验证后的配置对象
        """
        # 创建默认配置
        default_config = Config()
        default_dict = asdict(default_config)
        
        # 合并数据（data中的值覆盖默认值）
        merged_dict = deepcopy(default_dict)
        self._deep_merge(merged_dict, data)
        
        # 创建配置对象
        try:
            config = Config(**merged_dict)
            return config
        except Exception as e:
            logger.error("Failed to create Config object: %s, using default config", e)
            return default_config
    
    def _deep_merge(self, target: dict, source: dict):
        """深度合并字典
        
        Args:
            target: 目标字典（会被修改）
            source: 源字典
        """
        for key, value in source.items():
            if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                # 递归合并嵌套字典
                self._deep_merge(target[key], value)
            else:
                # 覆盖值
                target[key] = value
    
    def _recover_from_corrupted_config(self, config_file: Path, profile: str) -> Config:
        """从损坏的配置文件恢复
        
        Args:
            config_file: 配置文件路径
            profile: 配置文件名称
        
        Returns:
            恢复的配置对象
        """
        backup_file = self.config_dir / f"{profile}.yaml.bak"
        
        # 尝试从备份恢复
        if backup_file.exists():
            try:
                logger.info("Attempting to recover from backup: %s", backup_file)
                with open(backup_file, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if data:
                        config = self._validate_and_fill_defaults(data)
                        # 保存恢复的配置
                        self.save_config(config, profile)
                        logger.info("Successfully recovered config from backup")
                        return config
            except Exception as e:
                logger.error("Failed to recover from backup: %s", e)
        
        # 备份恢复失败，使用默认配置
        logger.warning("Using default config due to corrupted config file")
        default_config = Config()
        
        # 重命名损坏的配置文件
        try:
            corrupted_file = self.config_dir / f"{profile}.yaml.corrupted"
            config_file.rename(corrupted_file)
            logger.info("Renamed corrupted config to: %s", corrupted_file)
        except Exception as e:
            logger.error("Failed to rename corrupted config: %s", e)
        
        # 保存默认配置
        self.save_config(default_config, profile)
        
        return default_config
    
    def get_current_config(self) -> Config:
        """获取当前配置
        
        Returns:
            当前配置对象
        """
        if self.current_config is None:
            self.current_config = self.load_config(self.current_profile)
        return self.current_config
    
    def flush(self):
        """立即保存当前配置（忽略防抖延迟）"""
        with self._auto_save_lock:
            # 取消定时器
            if self._auto_save_timer:
                self._auto_save_timer.cancel()
                self._auto_save_timer = None
            
            # 立即保存
            if self._config_dirty and self.current_config:
                self.save_config(self.current_config, self.current_profile)
