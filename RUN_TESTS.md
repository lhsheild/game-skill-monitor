# 运行测试指南

## 按顺序执行以下测试

### 1. 检查依赖安装

```bash
pip install -r requirements.txt
```

### 2. 运行导入测试

```bash
python test_imports.py
```

**预期结果：** 所有模块导入成功

**如果失败：**
- 检查是否所有依赖都已安装
- 查看错误信息，安装缺失的包

### 3. 运行基础初始化测试

```bash
python test_basic.py
```

**预期结果：** 所有组件初始化成功

**如果失败：**
- 查看具体哪个组件失败
- 检查该组件的依赖

### 4. 运行健康检查

```bash
python scripts/health_check.py
```

**预期结果：** 所有检查通过

### 5. 尝试启动程序（调试模式）

```bash
python main.py --debug
```

**预期结果：** 
- 显示启动画面
- 初始化所有组件
- 显示主窗口

**如果失败：**
- 查看控制台输出
- 查看日志文件 `logs/app.log`
- 参考 `DEBUG_GUIDE.md`

### 6. 测试无 GUI 模式

```bash
python main.py --no-gui
```

按 Ctrl+C 停止

**预期结果：** 后端正常运行

## 常见问题快速修复

### PaddleOCR 问题

```bash
pip install paddlepaddle
pip install paddleocr
```

### PyQt6 问题

```bash
# 尝试重新安装
pip uninstall PyQt6
pip install PyQt6

# 或使用 PyQt5
pip install PyQt5
```

### YOLO 模型问题

```bash
# 下载基础模型
python -c "from ultralytics import YOLO; YOLO('yolo11n.pt')"
```

### 权限问题（Linux/Mac）

```bash
chmod +x test_imports.py
chmod +x test_basic.py
chmod +x run.py
```

## 成功标志

如果以下都成功，说明系统可以运行：

- ✓ test_imports.py 全部通过
- ✓ test_basic.py 全部通过
- ✓ scripts/health_check.py 全部通过
- ✓ main.py 可以启动并显示窗口

## 下一步

系统运行成功后：

1. 在主窗口点击"工具" -> "模型训练"
2. 捕获游戏技能图标样本
3. 训练模型
4. 创建宏脚本
5. 测试宏执行

## 报告问题

如果遇到无法解决的问题，请提供：

1. 错误信息（完整的堆栈跟踪）
2. 日志文件内容（logs/app.log）
3. Python 版本：`python --version`
4. 依赖版本：`pip list`
5. 操作系统信息
