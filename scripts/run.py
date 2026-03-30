#!/usr/bin/env python3
"""快速启动脚本"""

import sys
import os

# 确保项目根目录在路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入并运行主程序
from main import main

if __name__ == "__main__":
    main()
