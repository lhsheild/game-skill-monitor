# 🎮 游戏技能监控宏工具

<div align="center">

[![Python Version](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)]()
[![Status](https://img.shields.io/badge/status-Active-success.svg)]()

基于 YOLO26 AI 检测的游戏宏工具，专为《诛仙世界》等MMORPG游戏设计

[功能特性](#-功能特性) • [快速开始](#-快速开始) • [文档](#-文档) • [贡献](#-贡献)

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

- **🤖 AI技能识别** - YOLO26 NMS-Free架构，CPU推理速度提升43%
- **⏱️ CD时间监控** - 基于OpenCV的角度计算，精度±0.5%
- **📊 Buff层数识别** - PaddleOCR引擎，支持1-99层数识别
- **✨ 特殊状态检测** - 高亮、闪烁、发光、颜色变化检测
- **📈 实时状态跟踪** - 20 FPS实时检测，完整历史记录

### 🎯 宏脚本功能

- **📝 可视化编辑** - 拖拽式条件构建，AND/OR/NOT逻辑
- **🔧 丰富条件** - 技能就绪、CD比较、Buff判断、特殊状态
- **⚡ 多样动作** - 键盘、鼠标、延迟、序列、循环
- **🎚️ 高级管理** - 优先级系统、冷却时间、执行统计

### 🛠️ 高级功能

- **🎓 模型训练** - 可视化样本采集，YOLO26迁移学习
- **⚙️ 配置管理** - 多配置文件，YAML格式，热重载
- **🐛 调试工具** - 实时条件评估，动作日志，单步执行
- **📊 资源管理** - CPU/内存监控，自动降级策略

---

## 🚀 快速开始

### 📋 系统要求

- Python 3.12+
- 2GB+ RAM
- Windows 10/11, Linux, 或 macOS

### 📦 安装

```bash
# 1. 克隆仓库
git clone https://github.com/yourusername/game-skill-monitor.git
cd game-skill-monitor

# 2. 创建虚拟环境（推荐使用 uv）
pip install uv
uv venv --python 3.12
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Linux/macOS

# 3. 安装依赖
uv pip install -r requirements.txt

# 4. 运行健康检查
python scripts/health_check.py
```

### 🎮 启动应用

```bash
# GUI模式（推荐）
python main.py

# 或使用启动脚本
python scripts/run.py

# 调试模式
python main.py --debug

# 无GUI模式
python main.py --no-gui
```

---

## 🏗️ 技术栈

| 类别 | 技术 |
|------|------|
| AI检测 | YOLO26 (Ultralytics) |
| 图像处理 | OpenCV 4.8+ |
| OCR识别 | PaddleOCR |
| 屏幕捕获 | mss |
| 输入模拟 | pynput |
| UI框架 | PyQt6 |
| 测试 | pytest + Hypothesis |

---

## 📚 文档

- [📖 使用指南](USAGE_GUIDE.md) - 完整教程
- [🚀 快速开始](QUICKSTART.md) - 5分钟上手
- [🐛 调试指南](DEBUG_GUIDE.md) - 问题排查
- [🧪 测试指南](RUN_TESTS.md) - 运行测试
- [📊 测试结果](TEST_RESULTS.md) - 功能测试报告

---

## 📁 项目结构

```
game-skill-monitor/
├── src/                    # 源代码
│   ├── detection/         # 检测模块
│   ├── macro/             # 宏引擎
│   ├── ui/                # 用户界面
│   └── ...
├── tests/                 # 测试代码
├── config/                # 配置文件
├── models/                # 训练模型
├── main.py                # 主程序
└── requirements.txt       # 依赖列表
```

---

## 🧪 测试

```bash
# 快速功能测试
python test_quick.py

# 完整测试套件
pytest

# 覆盖率报告
pytest --cov=src --cov-report=html
```

---

## 📊 开发状态

### ✅ 已完成 (v1.0.0)

- [x] 完整的AI检测系统（YOLO26 + OpenCV + PaddleOCR）
- [x] 宏脚本引擎（条件评估 + 动作执行）
- [x] PyQt6 GUI界面（主窗口 + 设置 + 调试 + 训练）
- [x] 配置管理和资源监控
- [x] 完整测试套件
- [x] 详细文档

### 🚧 进行中

- [ ] 宏编辑器界面优化
- [ ] 性能优化
- [ ] 更多游戏支持

---

## 🤝 贡献

欢迎贡献！请查看贡献指南。

1. Fork 本仓库
2. 创建特性分支
3. 提交更改
4. 开启 Pull Request

---

## 📄 许可证

MIT License - 查看 [LICENSE](LICENSE) 了解详情

---

## 🙏 致谢

- [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)
- [PaddleOCR](https://github.com/PaddlePaddle/PaddleOCR)
- [PyQt6](https://www.riverbankcomputing.com/software/pyqt/)
- [OpenCV](https://opencv.org/)

---

<div align="center">

**如果这个项目对你有帮助，请给它一个 Star ⭐**

Made with ❤️ by Game Skill Monitor Team

</div>
