# 快速开始指南

## 系统要求

- Python 3.10 或更高版本
- Windows 10/11（推荐）或 Linux
- 至少 4GB RAM
- （可选）NVIDIA GPU 用于加速 AI 检测

## 安装步骤

### 1. 安装 Python 依赖

```bash
pip install -r requirements.txt
```

### 2. 验证安装

运行健康检查脚本：

```bash
python scripts/health_check.py
```

如果所有检查都通过，说明系统已正确安装。

## 运行程序

### GUI 模式（推荐）

```bash
python main.py
```

或使用快速启动脚本：

```bash
python run.py
```

### 无 GUI 模式（后台运行）

```bash
python main.py --no-gui
```

### 命令行参数

- `--config-dir <path>`: 指定配置文件目录（默认: config）
- `--model-path <path>`: 指定 YOLO 模型路径（默认: models/yolo11n.pt）
- `--window-title <title>`: 指定游戏窗口标题（默认: 诛仙世界）
- `--no-gui`: 无 GUI 模式
- `--debug`: 启用调试模式

### 示例

```bash
# 使用自定义配置目录
python main.py --config-dir my_config

# 使用自定义模型
python main.py --model-path models/my_model.pt

# 调试模式
python main.py --debug

# 后台运行并指定游戏窗口
python main.py --no-gui --window-title "我的游戏"
```

## 首次使用

### 1. 训练模型

首次使用需要训练自定义模型来识别游戏中的技能图标：

1. 启动程序
2. 点击菜单 "工具" -> "模型训练"
3. 进入捕获模式
4. 为每个技能图标捕获至少 20 个样本
5. 点击"开始训练"
6. 等待训练完成

### 2. 创建宏脚本

1. 在主窗口点击"添加脚本"
2. 使用可视化编辑器创建条件和动作
3. 保存脚本

### 3. 运行宏

1. 点击"启动"按钮
2. 系统开始监控游戏并自动执行宏脚本
3. 使用"暂停"或"停止"按钮控制执行

## 常见问题

### 找不到游戏窗口

- 确保游戏正在运行
- 检查窗口标题是否正确（可以在设置中修改）
- 手动设置捕获区域

### 模型加载失败

- 确保模型文件存在
- 首次使用需要先训练模型
- 检查模型路径是否正确

### 性能问题

- 降低捕获帧率（在设置中调整）
- 关闭不需要的检测功能
- 使用 GPU 加速（如果可用）

## 更多信息

- 完整文档: `docs/USER_GUIDE.md`
- 项目概述: `PROJECT_SUMMARY.md`
- 开发文档: `README.md`

## 技术支持

如遇问题，请查看日志文件：`logs/app.log`
