"""测试设置对话框"""

import sys
from PyQt6.QtWidgets import QApplication
from src.config_manager import ConfigManager
from src.ui.settings_dialog import SettingsDialog

def test_settings_dialog():
    """测试设置对话框初始化"""
    app = QApplication(sys.argv)
    
    # 创建配置管理器
    config_manager = ConfigManager(config_dir="config")
    
    try:
        # 创建设置对话框
        dialog = SettingsDialog(config_manager)
        print("✓ SettingsDialog 初始化成功")
        
        # 测试加载配置
        dialog._load_config()
        print("✓ _load_config() 成功")
        
        # 测试保存配置
        dialog._save_config()
        print("✓ _save_config() 成功")
        
        print("\n所有测试通过！")
        return 0
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    sys.exit(test_settings_dialog())
