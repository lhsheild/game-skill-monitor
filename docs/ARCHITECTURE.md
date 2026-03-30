# 系统架构文档

## 概述

游戏技能监控宏工具是一个基于 Python 的自动化工具，用于实时监控游戏技能状态并根据预定义的条件自动执行操作。系统采用分层架构设计，确保各组件职责清晰、易于维护和扩展。

## 技术栈

- **语言**: Python 3.10+
- **AI检测**: YOLO26 (Ultralytics)
- **图像处理**: OpenCV (cv2)
- **OCR识别**: PaddleOCR
- **屏幕捕获**: mss
- **输入模拟**: pynput
- **UI框架**: PyQt6
- **配置管理**: YAML + JSON
- **测试框架**: pytest + Hypothesis

## 系统架构

### 分层架构

```
┌─────────────────────────────────────────────────────────┐
│                      UI Layer (PyQt6)                    │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │MainWindow│ │MacroEditor│ │DebugPanel│ │TrainerWin│   │
│  └──────────┘ └──────────┘ └──────────┘ └──────────┘   │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   Application Layer                      │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ MacroEngine  │  │ StateTracker │  │ModelTrainer  │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                    Business Layer                        │
│  ┌─────────────────┐  ┌─────────────────┐              │
│  │ConditionEvaluator│  │ ActionExecutor  │              │
│  └─────────────────┘  └─────────────────┘              │
│  ┌─────────────────┐  ┌─────────────────┐              │
│  │GameStateManager │  │ InputSimulator  │              │
│  └─────────────────┘  └─────────────────┘              │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                   Detection Layer                        │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐    │
│  │SkillDetector │ │CooldownRecog │ │BuffCountRecog│    │
│  │  (YOLO26)    │ │  (OpenCV)    │ │  (PaddleOCR) │    │
│  └──────────────┘ └──────────────┘ └──────────────┘    │
│  ┌──────────────┐ ┌──────────────┐                     │
│  │SpecialState  │ │ScreenCapture │                     │
│  │  Detector    │ │    (mss)     │                     │
│  └──────────────┘ └──────────────┘                     │
└─────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────┐
│                     Data Layer                           │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐    │
│  │ConfigManager │ │  Data Models │ │ Logger       │    │
│  └──────────────┘ └──────────────┘ └──────────────┘    │
└─────────────────────────────────────────────────────────┘
```

## 核心组件

### 1. 检测层 (Detection Layer)

#### ScreenCapture
- **职责**: 屏幕捕获和窗口管理
- **技术**: mss 库
- **性能**: 20 FPS 实时捕获
- **关键方法**:
  - `find_game_window()`: 查找游戏窗口
  - `capture_frame()`: 捕获当前帧
  - `is_window_visible()`: 检测窗口可见性

#### SkillDetector
- **职责**: AI 技能图标检测
- **技术**: YOLO26 (Ultralytics)
- **性能**: < 50ms 检测延迟
- **关键方法**:
  - `detect_skills()`: 检测技能图标
  - 支持 GPU 加速（CUDA/MPS）
  - 自动降级到 CPU

#### CooldownRecognizer
- **职责**: CD 时间识别
- **技术**: OpenCV 图像处理
- **性能**: < 1ms 识别延迟
- **关键方法**:
  - `detect_mask_coverage()`: 计算遮罩覆盖率
  - `is_skill_ready()`: 快速判断技能就绪
  - `estimate_from_mask()`: 估算剩余CD时间

#### BuffCountRecognizer
- **职责**: Buff 层数识别
- **技术**: PaddleOCR
- **关键方法**:
  - `recognize_count()`: 识别层数
  - `preprocess_for_ocr()`: 图像预处理
  - `validate_count()`: 验证识别结果

#### SpecialStateDetector
- **职责**: 特殊状态检测（高亮、闪烁）
- **技术**: OpenCV 图像分析
- **性能**: < 1ms 检测延迟
- **关键方法**:
  - `detect_highlight()`: 检测高亮状态
  - `detect_blink()`: 检测闪烁状态
  - `get_special_state()`: 综合判断

### 2. 业务层 (Business Layer)

#### GameStateManager
- **职责**: 游戏状态管理
- **特性**: 线程安全、历史查询
- **关键方法**:
  - `update_skill_state()`: 更新技能状态
  - `get_skill_state()`: 查询技能状态
  - `get_history()`: 获取历史状态（10秒）
  - 状态变更事件通知

#### ConditionEvaluator
- **职责**: 条件评估
- **特性**: 支持复杂逻辑（AND/OR/NOT）
- **关键方法**:
  - `evaluate()`: 递归评估条件树
  - 支持所有条件类型
  - 时间条件计时器管理

#### ActionExecutor
- **职责**: 动作执行
- **特性**: 精确时序控制（毫秒级）
- **关键方法**:
  - `execute()`: 执行单个动作
  - `execute_sequence()`: 执行动作序列
  - 支持循环、延迟、嵌套

#### InputSimulator
- **职责**: 输入模拟
- **技术**: pynput 库
- **特性**: 随机化延迟（模拟人类行为）
- **关键方法**:
  - `press_key()`: 按键操作
  - `click_mouse()`: 鼠标点击
  - `delay()`: 精确延迟

### 3. 应用层 (Application Layer)

#### MacroEngine
- **职责**: 宏引擎核心
- **特性**: 
  - 20 Hz 条件评估频率
  - 脚本优先级管理
  - 冷却时间管理
- **关键方法**:
  - `load_script()`: 加载宏脚本
  - `start()/pause()/stop()`: 引擎控制
  - `get_execution_stats()`: 执行统计

#### StateTracker
- **职责**: 检测流程协调
- **特性**: 集成所有检测组件
- **工作流程**:
  1. 屏幕捕获（20 FPS）
  2. YOLO26 技能定位
  3. OpenCV CD 识别
  4. OCR Buff 层数识别
  5. 特殊状态检测
  6. 更新游戏状态

#### ModelTrainer
- **职责**: 模型训练
- **特性**: YOLO26 迁移学习
- **关键方法**:
  - `capture_sample()`: 捕获训练样本
  - `train_model()`: 训练模型
  - `validate_model()`: 验证模型

### 4. UI层 (UI Layer)

#### MainWindow
- **职责**: 主界面
- **功能**:
  - 实时状态显示
  - 宏脚本管理
  - 引擎控制
  - 全局热键（F9/F10）

#### MacroEditor
- **职责**: 宏编辑器
- **功能**:
  - 可视化条件构建
  - 可视化动作构建
  - 文本模式编辑
  - 语法验证

#### DebugPanel
- **职责**: 调试面板
- **功能**:
  - 实时条件评估显示
  - 动作执行日志
  - 单步执行模式
  - 执行统计

#### TrainerWindow
- **职责**: 训练界面
- **功能**:
  - 样本捕获
  - 模型训练
  - 验证结果显示

## 数据流

### 检测流程数据流

```
Screen → ScreenCapture → Frame
                           │
                           ▼
                    SkillDetector (YOLO26)
                           │
                           ▼
                    Detection List
                           │
        ┌──────────────────┼──────────────────┐
        ▼                  ▼                  ▼
CooldownRecognizer  BuffCountRecognizer  SpecialStateDetector
        │                  │                  │
        └──────────────────┼──────────────────┘
                           ▼
                   GameStateManager
                           │
                           ▼
                    State Snapshot
```

### 宏执行数据流

```
GameStateManager → State Snapshot
                           │
                           ▼
                   ConditionEvaluator
                           │
                           ▼
                   Condition Result
                           │
                           ▼
                    MacroEngine
                           │
                           ▼
                   ActionExecutor
                           │
                           ▼
                   InputSimulator
                           │
                           ▼
                   Keyboard/Mouse Events
```

## 线程模型

### 主要线程

1. **UI 线程** (Qt Main Thread)
   - 处理 UI 事件
   - 更新界面显示
   - 不执行耗时操作

2. **捕获线程** (Capture Thread)
   - 20 FPS 屏幕捕获
   - 独立运行，不阻塞主线程

3. **评估线程** (Evaluation Thread)
   - 20 Hz 条件评估
   - 由 MacroEngine 管理

4. **执行线程** (Execution Thread)
   - 动作执行
   - 由 ActionExecutor 管理

### 线程同步

- **GameStateManager**: 使用 `threading.Lock` 保证线程安全
- **MacroEngine**: 使用 `threading.Event` 控制启动/暂停/停止
- **UI 更新**: 使用 Qt 信号槽机制跨线程通信

## 性能优化

### 检测层优化
- YOLO26 NMS-Free 架构（比 YOLO11 快 43%）
- OpenCV 遮罩识别缓存
- OCR 结果多帧平滑
- GPU 加速（CUDA/MPS）

### 宏引擎优化
- 条件评估缓存
- 脚本优先级排序
- 冷却时间管理
- 动作队列管理

### 内存优化
- 循环缓冲区（历史状态）
- 图像数据及时释放
- 模型推理批处理

## 错误处理

### 错误类型
1. **窗口未找到**: 每5秒重试
2. **模型加载失败**: 提示重新安装
3. **连续捕获失败**: 10次后暂停
4. **GPU 失败**: 自动降级到 CPU
5. **脚本执行错误**: 错误隔离，不影响其他脚本

### 日志记录
- 所有错误记录到日志文件
- 包含错误类型、详细信息、时间戳
- 支持文件和控制台输出

## 配置管理

### 配置文件
- **格式**: YAML
- **位置**: `config/` 目录
- **支持**: 多配置文件切换

### 配置项
- 捕获配置（FPS、区域、窗口标题）
- 检测配置（模型路径、置信度、GPU）
- 宏引擎配置（评估频率、延迟）
- 输入配置（随机化参数）
- 性能配置（CPU/内存限制）

## 扩展性

### 添加新的检测组件
1. 继承基类或实现接口
2. 在 StateTracker 中集成
3. 更新 GameStateManager 数据模型

### 添加新的条件类型
1. 在 ConditionType 枚举中添加
2. 在 ConditionEvaluator 中实现评估逻辑
3. 在 MacroEditor 中添加 UI 支持

### 添加新的动作类型
1. 在 ActionType 枚举中添加
2. 在 ActionExecutor 中实现执行逻辑
3. 在 MacroEditor 中添加 UI 支持

## 安全性

### 输入验证
- 所有用户输入进行验证
- 防止注入攻击
- 文件路径验证

### 权限管理
- 最小权限原则
- 敏感操作需要确认
- 内存读取功能默认禁用（高风险）

## 测试策略

### 测试类型
1. **单元测试**: 测试单个组件
2. **集成测试**: 测试组件协同
3. **端到端测试**: 测试完整流程
4. **性能测试**: 验证性能指标
5. **属性测试**: 验证正确性属性（可选）

### 测试覆盖
- 目标代码覆盖率: 80%+
- 所有核心功能有测试
- 所有错误处理有测试

## 部署

### 依赖管理
- `requirements.txt`: 所有 Python 依赖
- 支持 pip 安装

### 运行环境
- Python 3.10+
- Windows/Linux/macOS
- 可选 GPU 支持（CUDA/MPS）

### 安装步骤
1. 安装 Python 3.10+
2. 安装依赖: `pip install -r requirements.txt`
3. 配置游戏窗口标题
4. 训练或导入 YOLO26 模型
5. 运行: `python main.py`

## 维护

### 日志管理
- 日志文件位置: `logs/app.log`
- 日志轮转: 按大小或时间
- 日志级别: DEBUG/INFO/WARNING/ERROR

### 性能监控
- CPU 使用率监控
- 内存使用监控
- 帧率统计
- 执行统计

### 故障排查
- 查看日志文件
- 使用调试面板
- 检查配置文件
- 验证模型文件

## 未来改进

### 短期
- 完善属性测试
- 优化性能瓶颈
- 改进错误提示

### 中期
- 支持更多游戏
- 云端模型共享
- 宏脚本市场

### 长期
- 跨平台优化
- 移动端支持
- AI 辅助宏编写
