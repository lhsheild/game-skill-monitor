# 🎮 游戏技能监控宏工具

<div align="center">

[![Pyth/img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)](https://github.com/yourusername/game-skill-monitor)
[![Status](https://img.shields.io/badge/status-Active-success.svg)](https://github.com/yourusername/game-skill-monitor)

基于 YOLO26 AI 检测的游戏宏工具，专为《诛仙世界》等MMORPG游戏设计

[功能特性](#-功能特性) • [快速开始](#-快速开始) #-文档) • [贡献](#-贡献)

</div>

---

## ⚠️ 免责声明

**本项目仅供学习和研究使用**

- 使用本工具可能违反游戏服务条款
- 使用者需自行承担使用本工具的风险
- 作者不对使用本工具造成的任何后果负责
- 请遵守游戏规则和相关法律法规

---

## ✨ 功能特性

### 🔍 核心检测功能

- **🤖 AI技能识别**
  - YOLO26 NMS-Free 架构
  - CPU推理速度提升43%
  - 自动GPU/CPU选择
  - 支持自定义模型训练

- **⏱️ CD时间监控**
  - 基于OpenCV的角度计算方法
  - 精度±0.5%
  - 实时CD进度显示

- **📊 Buff层数识别**
  - PaddleOCR引擎
  - 多帧平滑算法
  - 1-99层数识别

- **✨ 特殊状态检测**
  - 高亮检测
  - 闪烁检测
  - 发光效果识别
  - 颜色变化检测

- **📈 实时状态跟踪**
  - 20 FPS实时检测
  - 完整状态历史记录
  - 线程安全设计



- **📝 可视化脚本编辑**
  - 拖拽式条件构建
  - AND/OR/NOT逻辑运算
  - 实时预览和调试

- **🔧 丰富的条件类型**
  - 技能就绪检测
  - CD时间比较
  - Buff层数判断
  - 特殊状态检测
  - 时间条件
  - 序列条件

- **⚡ 多样化动作**
  - 键盘按键
  - 鼠标点击
  - 延迟等待
  - 动作序列
  - 循环执行

- **🎚️ 高级管理**
  - 优先级系统
  - 脚本冷却时间
  - 执行统计
  - 错误恢复

### 🛠️ 高级功能

- **🎓 模型训练**
  - 可视化样本采集
  - YOLO26迁移学习
  - 训练进度显示
  - 模型验证

- **⚙️ 配置管理**
  - 多配置文件支持
  - YAML格式
  - 热重载
  - 配置导入/导出

- **🐛 调试工具**
  - 实时条件评估
  - 动作执行日志
  - 性能统计
  - 单步执行模式

- **📊 资源管理**
  - CPU/内存监控
  - 自动降级策略
  - 性能优化建议

---

## 🚀 快速开始

### 📋 系统要求

- **操作系统**: Windows 10/11, Linux, macOS
- **Python**: 3.12 或更高版本
- **内存**: 至少 2GB RAM
- **显卡**: 可选（支持CUDA加速）

### 📦 安装

#### 1. 克隆仓库

```bash
git clone https://github.com/yourusername/game-skill-monitor.git
cd game-skill-monitor
```

#### 2. 创建虚拟环境（推荐使用 uv）

```bash
# 安装 uv (如果还没有)
pip install uv

# 创建虚拟环境
uv venv --python 3.12

# 激活虚拟环境
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate
```

#### 3. 安装依赖

```bash
uv pip install -r requirements.txt
```

#### 4. 运行健康检查

```bash
python scripts/health_check.py
```

### 🎮 启动应用

```bash
# GUI模式（推荐）
python run.py

# 或使用主程序
python main.py

# 调试模式
python main.py --debug

# 无GUI模式（后台运行）
python main.py --no-gui
```

### 📖 使用教程

详细使用教程请查看 [USAGE_GUIDE.md](USAGE_GUIDE.md)

---

## 🏗️ 技术栈

| 类别 | 技术 |
|------|------|
| **语言** | Python 3.12+ |
| **AI检测** | YOLO26 (Ultralytics) |
| **图像处理** | OpenCV 4.8+ |
| **OCR识别** | PaddleOCR |
| **屏幕捕获** | mss |
| **输入模拟** | pynput |
| **UI框架** | PyQt6 |
| **测试框架** | pytest + Hypothesis |
| **配置管理** | PyYAML |
| **日志系统** | Python logging |

---

## 📚 文档

- [📖 使用指南](USAGE_GUIDE.md) - 完整的使用教程
- [🚀 快速开始](QUICKSTART.md) - 5分钟快速上手
- [🐛 调试指南](DEBUG_GUIDE.md) - 问题排查和调试
- [🧪 测试指南](RUN_TESTS.md) - 运行测试
- [🪟 Windows设置](WINDOWS_SETUP.md) - Windows特定配置
- [📊 测试结果](TEST_RESULTS.md) - 功能测试报告
- [🔧 Bug修复](BUGFIX_SUMMARY.md) - 已修复的问题

---

## 📁 项目结构

```
game-skill-monitor/
├── 📂 src/                    # 源代码
│   ├── 📂 models/            # 数据模型
│   ├── 📂 detection/         # 检测模块
│   ├── 📂 state/             # 状态管理
│   ├── 📂 tracking/          # 状态跟踪
│   ├── 📂 macro/             # 宏引擎
│   ├── 📂 input/             # 输入模拟
│   ├── 📂 training/          # 模型训练
│   └── 📂 ui/                # 用户界面
├── 📂 tests/                 # 测试代码
│   ├── 📂 unit/             # 单元测试
│   ├── 📂 integration/      # 集成测试
│   └── 📂 property/         # 属性测试
├── 📂 config/                # 配置文件
├── 📂 models/                # 训练模型
├── 📂 logs/                  # 日志文件
├── 📂 training_data/         # 训练数据
├── 📂 docs/                  # 文档
├── 📄 main.py                # 主程序入口
├── 📄 run.py              # 快速启动脚本
├── 📄 requirements.txt       # 依赖列表
└── 📄 README.md              # 本文件
```

---

## 🧪 测试

### 运行所有测试

```bash
# 快速功能测试
python test_quick.py

# 完整测试套件
pytest

# 单元测试
pytest tests/unit/

# 集成测试
pytest tests/integration/

# 属性测试
pytest tests/property/

# 生成覆盖率报告
pytest --cov=src --cov-report=html
```

### 代码质量检查

```bash
r Team

</div>
tps://github.com/PaddlePaddle/PaddleOCR) - OCR引擎
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) - GUI框架
- [OpenCV](https://opencv.org/) - 图像处理库

---

## 📞 联系方式

- 📧 Email: your.email@example.com
- 💬 Issues: [GitHub Issues](https://github.com/yourusername/game-skill-monitor/issues)
- 📖 Wiki: [项目Wiki](https://github.com/yourusername/game-skill-monitor/wiki)

---

## ⭐ Star History

如果这个项目对你有帮助，请给它一个 Star ⭐

---

<div align="center">

**[⬆ 回到顶部](#-游戏技能监控宏工具)**

Made with ❤️ by Game Skill Monito- [ ] Web控制面板
- [ ] 云端配置同步
- [ ] 社区脚本分享
- [ ] 多语言支持

---

## 🤝 贡献

欢迎贡献代码、报告问题或提出建议！

### 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

### 代码规范

- 遵循 PEP 8 代码风格
- 添加适当的注释和文档字符串
- 编写单元测试
- 确保所有测试通过

---

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

---

## 🙏 致谢

- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics) - YOLO26 实现
- [PaddleOCR](ht（NMS-Free，GPU/CPU自动选择）
- [x] CD时间识别（角度计算，±0.5%精度）
- [x] Buff层数识别（PaddleOCR，多帧平滑）
- [x] 特殊状态检测（高亮、闪烁、发光、颜色变化）
- [x] 游戏状态管理器（线程安全，历史记录）
- [x] 状态跟踪器（完整检测流程集成）
- [x] 宏脚本系统（条件评估、动作执行）
- [x] 宏引擎主控制器（20Hz评估，优先级管理）
- [x] 配置管理器（YAML配置，自动保存）
- [x] 错误处理机制（完善的错误恢复）
- [x] 资源管理器（CPU/内存监控，降级策略）
- [x] 模型训练器（YOLO26迁移学习）
- [x] PyQt6主界面（实时状态显示，脚本管理）
- [x] 设置对话框（10个配置标签页）
- [x] 调试面板（条件评估、执行日志）
- [x] 训练窗口（样本采集、模型训练）
- [x] 完整测试套件（单元测试、集成测试）
- [x] 文档完善（使用指南、调试指南等）

### 🚧 进行中

- [ ] 宏编辑器界面优化
- [ ] 性能优化和调优
- [ ] 更多游戏支持

### 📝 计划中

# Linting
pylint src/
flake8 src/

# 类型检查
mypy src/

# 代码格式化
black src/
isort src/
```

---

## 📊 开发状态

### ✅ 已完成

- [x] 项目基础设施和数据模型
- [x] 屏幕捕获模块（20 FPS异步捕获）
- [x] YOLO26 AI检测器