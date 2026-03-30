# 调试指南

## 首次运行前的准备

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

**注意事项：**
- PaddleOCR 可能需要额外的依赖（如 paddlepaddle）
- 如果在 Windows 上，某些包可能需要 Visual C++ 构建工具

### 2. 创建必要的目录

```bash
mkdir -p config logs models training_data
```

### 3. 运行健康检查

```bash
python scripts/health_check.py
```

## 常见问题和解决方案

### 问题 1: 导入错误

**症状：** `ModuleNotFoundError` 或 `ImportError`

**解决方案：**
```bash
# 确保在项目根目录
cd /path/to/project

# 重新安装依赖
pip install -r requirements.txt

# 检查 Python 路径
python -c "import sys; print(sys.path)"
```

### 问题 2: PaddleOCR 安装失败

**症状：** 无法安装 paddleocr

**解决方案：**
```bash
# 先安装 paddlepaddle
pip install paddlepaddle

# 再安装 paddleocr
pip install paddleocr
```

### 问题 3: PyQt6 显示问题

**症状：** GUI 无法显示或崩溃

**解决方案：**
```bash
# 在 Linux 上可能需要额外的包
sudo apt-get install python3-pyqt6

# 或尝试使用 PyQt5
pip uninstall PyQt6
pip install PyQt5
# 然后修改代码中的 PyQt6 为 PyQt5
```

### 问题 4: YOLO 模型未找到

**症状：** `FileNotFoundError: models/yolo11n.pt`

**解决方案：**
```bash
# 下载基础模型
python -c "from ultralytics import YOLO; YOLO('yolo11n.pt')"

# 或手动指定模型路径
python main.py --model-path /path/to/your/model.pt
```

### 问题 5: 游戏窗口未找到

**症状：** 警告 "Game window not found"

**解决方案：**
- 这是正常的，如果游戏未运行
- 启动后可以在设置中手动配置捕获区域
- 或使用命令行参数指定窗口标题：
  ```bash
  python main.py --window-title "你的游戏窗口标题"
  ```

## 调试模式

启用详细日志：

```bash
python main.py --debug
```

查看日志文件：

```bash
# Windows
type logs\app.log

# Linux/Mac
cat logs/app.log
```

## 分步调试

### 步骤 1: 测试导入

```python
# test_imports.py
try:
    from src.detection import ScreenCapture
    print("✓ ScreenCapture imported")
    
    from src.state import GameStateManager
    print("✓ GameStateManager imported")
    
    from src.macro import MacroEngine
    print("✓ MacroEngine imported")
    
    from src.ui import MainWindow
    print("✓ MainWindow imported")
    
    print("\n所有导入成功！")
except Exception as e:
    print(f"✗ 导入失败: {e}")
    import traceback
    traceback.print_exc()
```

### 步骤 2: 测试组件初始化

```python
# test_components.py
from src.detection import ScreenCapture
from src.state import GameStateManager

try:
    # 测试屏幕捕获
    screen_capture = ScreenCapture()
    print("✓ ScreenCapture initialized")
    
    # 测试状态管理器
    game_state = GameStateManager()
    print("✓ GameStateManager initialized")
    
    print("\n组件初始化成功！")
except Exception as e:
    print(f"✗ 初始化失败: {e}")
    import traceback
    traceback.print_exc()
```

### 步骤 3: 测试 GUI

```bash
# 仅启动 GUI（不初始化后端）
python -c "from PyQt6.QtWidgets import QApplication; import sys; app = QApplication(sys.argv); print('GUI OK')"
```

## 性能测试

### 测试屏幕捕获性能

```python
# test_capture_performance.py
import time
from src.detection import ScreenCapture

capture = ScreenCapture()
capture.set_capture_region(0, 0, 800, 600)

frames = 0
start_time = time.time()

for _ in range(100):
    frame = capture.capture_frame()
    if frame is not None:
        frames += 1

elapsed = time.time() - start_time
fps = frames / elapsed

print(f"捕获了 {frames} 帧")
print(f"耗时: {elapsed:.2f} 秒")
print(f"FPS: {fps:.2f}")
```

## 无 GUI 模式测试

如果 GUI 有问题，可以先测试后端：

```bash
python main.py --no-gui
```

按 Ctrl+C 停止。

## 获取帮助

如果遇到问题：

1. 查看日志文件：`logs/app.log`
2. 运行健康检查：`python scripts/health_check.py`
3. 启用调试模式：`python main.py --debug`
4. 检查依赖版本：`pip list`

## 已知限制

1. **首次运行需要训练模型** - 没有预训练模型，需要先捕获样本并训练
2. **需要游戏运行** - 某些功能需要游戏窗口存在
3. **GPU 可选** - 没有 GPU 也可以运行，但速度较慢
4. **Windows 推荐** - 在 Linux/Mac 上某些功能可能需要额外配置

## 下一步

成功运行后：

1. 打开"工具" -> "模型训练"
2. 捕获游戏技能图标样本（每个至少 20 个）
3. 训练模型
4. 创建宏脚本
5. 开始使用！
