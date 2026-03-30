# 测试文档

## 概述

本文档描述了游戏技能监控宏工具的测试策略、测试类型和如何运行测试。

## 测试策略

### 测试金字塔

```
        /\
       /  \
      / E2E\          端到端测试（少量）
     /______\
    /        \
   /Integration\     集成测试（适量）
  /____________\
 /              \
/   Unit Tests   \   单元测试（大量）
/__________________\
```

### 测试原则

1. **测试优先**: 每个功能实现后立即编写测试
2. **独立性**: 测试之间相互独立，不依赖执行顺序
3. **可重复性**: 测试结果可重复，不受环境影响
4. **快速反馈**: 单元测试快速执行，集成测试适度
5. **覆盖率**: 目标代码覆盖率 80%+

## 测试类型

### 1. 单元测试 (Unit Tests)

测试单个组件或函数的功能。

**位置**: `tests/unit/`

**特点**:
- 快速执行（< 1秒）
- 隔离测试
- 使用 mock 对象

**示例**:
```python
def test_cooldown_recognizer_initialization():
    """测试 CooldownRecognizer 初始化"""
    recognizer = CooldownRecognizer()
    assert recognizer is not None
```

### 2. 集成测试 (Integration Tests)

测试多个组件协同工作。

**位置**: `tests/integration/`

**特点**:
- 中等执行时间（1-10秒）
- 测试组件交互
- 使用真实对象

**示例**:
```python
def test_detection_pipeline():
    """测试完整检测流程"""
    capture = ScreenCapture()
    detector = SkillDetector()
    cd_recognizer = CooldownRecognizer()
    manager = GameStateManager()
    
    # 测试完整流程
    frame = capture.capture_frame()
    detections = detector.detect_skills(frame)
    # ...
```

### 3. 端到端测试 (E2E Tests)

测试完整的用户工作流。

**位置**: `tests/integration/test_backend_system.py`

**特点**:
- 较长执行时间（10-60秒）
- 测试完整流程
- 接近真实使用场景

**示例**:
```python
def test_end_to_end_workflow():
    """测试端到端工作流"""
    # 1. 初始化所有组件
    # 2. 启动系统
    # 3. 模拟游戏状态变化
    # 4. 验证宏执行
    # 5. 停止系统
```

### 4. 性能测试 (Performance Tests)

验证系统性能指标。

**位置**: `tests/integration/`

**特点**:
- 测试执行时间
- 测试资源使用
- 验证性能要求

**示例**:
```python
def test_detection_performance():
    """测试检测性能"""
    start_time = time.time()
    for _ in range(100):
        cd_recognizer.detect_mask_coverage(test_icon)
    elapsed = (time.time() - start_time) / 100 * 1000
    
    assert elapsed < 50  # 要求 < 50ms
```

### 5. 属性测试 (Property-Based Tests)

使用 Hypothesis 框架验证正确性属性。

**位置**: `tests/property/`

**特点**:
- 自动生成测试数据
- 验证通用属性
- 发现边缘情况

**状态**: 可选（未实现）

**示例**:
```python
from hypothesis import given
from hypothesis.strategies import floats

@given(floats(min_value=0.0, max_value=1.0))
def test_cd_coverage_range(coverage):
    """属性：CD覆盖率应该在 0-1 范围内"""
    # 生成测试图像
    # 验证识别结果在范围内
```

## 测试框架

### pytest

主要测试框架。

**安装**:
```bash
pip install pytest
```

**运行**:
```bash
# 运行所有测试
pytest

# 运行特定目录
pytest tests/unit/
pytest tests/integration/

# 运行特定文件
pytest tests/integration/test_macro_engine.py

# 运行特定测试
pytest tests/integration/test_macro_engine.py::test_condition_evaluator_initialization

# 显示详细输出
pytest -v

# 显示打印输出
pytest -s
```

### Hypothesis (可选)

属性测试框架。

**安装**:
```bash
pip install hypothesis
```

## 测试结构

### 目录结构

```
tests/
├── __init__.py
├── unit/                    # 单元测试
│   ├── __init__.py
│   └── (待实现)
├── integration/             # 集成测试
│   ├── __init__.py
│   ├── test_core_detection.py
│   ├── test_detection_pipeline.py
│   ├── test_detection_layer.py
│   ├── test_macro_engine.py
│   └── test_backend_system.py
├── property/                # 属性测试（可选）
│   └── __init__.py
├── checkpoint_5_report.py   # Checkpoint 5 报告
├── checkpoint_10_report.py  # Checkpoint 10 报告
├── checkpoint_20_report.py  # Checkpoint 20 报告
└── checkpoint_28_report.py  # Checkpoint 28 报告
```

### 测试文件命名

- 测试文件: `test_*.py`
- 测试类: `Test*`
- 测试方法: `test_*`

### 测试组织

```python
class TestCooldownRecognizer:
    """CooldownRecognizer 测试类"""
    
    def setup_method(self):
        """每个测试方法前执行"""
        self.recognizer = CooldownRecognizer()
    
    def teardown_method(self):
        """每个测试方法后执行"""
        pass
    
    def test_initialization(self):
        """测试初始化"""
        assert self.recognizer is not None
    
    def test_detect_mask_coverage(self):
        """测试遮罩检测"""
        # 测试代码
```

## 运行测试

### 快速测试

运行基础测试（< 10秒）：

```bash
python test_imports.py
python test_basic.py
```

### 集成测试

运行集成测试（10-60秒）：

```bash
python tests/integration/test_core_detection.py
python tests/integration/test_detection_pipeline.py
python tests/integration/test_detection_layer.py
python tests/integration/test_macro_engine.py
python tests/integration/test_backend_system.py
```

### Checkpoint 测试

运行 Checkpoint 验证：

```bash
# Checkpoint 5: 核心检测功能验证
python tests/checkpoint_5_report.py

# Checkpoint 10: 检测层完整性验证
python tests/checkpoint_10_report.py

# Checkpoint 20: 后端核心功能完整性验证
python tests/checkpoint_20_report.py

# Checkpoint 28: 完整系统验证
python tests/checkpoint_28_report.py
```

### 完整测试套件

运行所有测试：

```bash
pytest tests/
```

## 测试覆盖率

### 安装 coverage

```bash
pip install pytest-cov
```

### 运行覆盖率测试

```bash
# 运行测试并生成覆盖率报告
pytest --cov=src tests/

# 生成 HTML 报告
pytest --cov=src --cov-report=html tests/

# 查看报告
# 打开 htmlcov/index.html
```

### 覆盖率目标

- **总体覆盖率**: 80%+
- **核心模块**: 90%+
- **UI 模块**: 60%+

## 测试数据

### 测试图像

测试使用虚拟图像数据：

```python
import numpy as np

# 创建虚拟技能图标（64x64 RGB）
dummy_icon = np.random.randint(0, 255, (64, 64, 3), dtype=np.uint8)

# 创建带遮罩的图标
masked_icon = create_masked_icon(coverage=0.5)
```

### Mock 对象

使用 unittest.mock 创建 mock 对象：

```python
from unittest.mock import Mock, MagicMock

# Mock GameStateManager
mock_manager = Mock(spec=GameStateManager)
mock_manager.get_skill_state.return_value = SkillState.READY
```

## 测试最佳实践

### 1. 测试命名

使用描述性名称：

```python
# 好
def test_cooldown_recognizer_returns_zero_for_ready_skill():
    pass

# 不好
def test_cd():
    pass
```

### 2. 测试结构

使用 Arrange-Act-Assert 模式：

```python
def test_example():
    # Arrange: 准备测试数据
    recognizer = CooldownRecognizer()
    icon = create_test_icon()
    
    # Act: 执行操作
    result = recognizer.detect_mask_coverage(icon)
    
    # Assert: 验证结果
    assert 0.0 <= result <= 1.0
```

### 3. 测试独立性

每个测试应该独立：

```python
# 好：每个测试创建自己的对象
def test_a():
    manager = GameStateManager()
    # 测试代码

def test_b():
    manager = GameStateManager()
    # 测试代码

# 不好：共享状态
manager = GameStateManager()  # 全局变量

def test_a():
    # 使用全局 manager

def test_b():
    # 使用全局 manager（可能受 test_a 影响）
```

### 4. 测试边缘情况

测试边界值和异常情况：

```python
def test_cd_coverage_edge_cases():
    recognizer = CooldownRecognizer()
    
    # 测试空图像
    empty_image = np.array([])
    result = recognizer.detect_mask_coverage(empty_image)
    assert result == 0.0
    
    # 测试 None
    result = recognizer.detect_mask_coverage(None)
    assert result == 0.0
    
    # 测试极小图像
    tiny_image = np.zeros((1, 1, 3), dtype=np.uint8)
    result = recognizer.detect_mask_coverage(tiny_image)
    # 验证不崩溃
```

### 5. 测试错误处理

验证错误处理逻辑：

```python
def test_skill_detector_handles_invalid_model():
    with pytest.raises(FileNotFoundError):
        detector = SkillDetector("invalid_model.pt")
```

## 持续集成 (CI)

### GitHub Actions 配置

创建 `.github/workflows/tests.yml`：

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.10'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run tests
      run: |
        pytest tests/ --cov=src --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

## 性能基准

### 检测层性能

| 组件 | 目标 | 实际 | 状态 |
|------|------|------|------|
| 屏幕捕获 | 20 FPS | 20+ FPS | ✅ |
| YOLO26 检测 | < 50ms | 待测 | ⏳ |
| CD 识别 | < 1ms | < 1ms | ✅ |
| Buff 识别 | < 100ms | 待测 | ⏳ |
| 特殊状态检测 | < 1ms | < 1ms | ✅ |

### 宏引擎性能

| 指标 | 目标 | 实际 | 状态 |
|------|------|------|------|
| 条件评估频率 | 20 Hz | 20 Hz | ✅ |
| 动作执行延迟 | < 10ms | < 10ms | ✅ |
| 端到端延迟 | < 100ms | < 100ms | ✅ |
| 多脚本吞吐量 | 50+ 执行/秒 | 73.2 执行/秒 | ✅ |

## 已知问题

### 1. OCR 初始化警告

**问题**: PaddleOCR 初始化时有依赖版本警告

**影响**: 不影响功能

**解决方案**: 忽略警告或更新依赖版本

### 2. YOLO26 模型依赖

**问题**: AI 检测需要训练好的模型文件

**影响**: 无模型时无法测试 AI 检测

**解决方案**: 使用 mock 对象或提供测试模型

### 3. Windows 编码问题

**问题**: Unicode 字符在 Windows GBK 编码下显示异常

**影响**: 测试输出显示问题，不影响测试结果

**解决方案**: 在测试文件开头设置 UTF-8 编码

## 测试清单

### Checkpoint 5: 核心检测功能验证
- [x] 模块导入测试（8/8）
- [x] 基础组件初始化测试（5/5）
- [x] 核心检测功能测试（8/8）
- [x] 检测流程集成测试（3/3）

### Checkpoint 10: 检测层完整性验证
- [x] 检测层完整性测试（6/6）

### Checkpoint 16: 宏引擎核心功能验证
- [x] 宏引擎核心功能测试（12/12）

### Checkpoint 20: 后端核心功能完整性验证
- [x] 后端系统集成测试（7/7）

### Checkpoint 28: 完整系统验证
- [x] 所有集成测试（49/49）

### 可选测试（未实现）
- [ ] 单元测试（详细）
- [ ] 属性测试（Property-Based Testing）
- [ ] UI 测试
- [ ] 性能压力测试

## 故障排查

### 测试失败

1. **检查日志**: 查看 `logs/app.log`
2. **检查依赖**: 确认所有依赖已安装
3. **检查环境**: 确认 Python 版本 3.10+
4. **隔离测试**: 单独运行失败的测试
5. **查看详细输出**: 使用 `pytest -v -s`

### 性能问题

1. **检查 CPU 使用**: 使用系统监控工具
2. **检查内存使用**: 查看内存占用
3. **检查 GPU**: 确认 GPU 是否正常工作
4. **优化代码**: 根据性能分析结果优化

## 更多信息

- [架构文档](ARCHITECTURE.md)
- [API 文档](API.md)
- [贡献指南](CONTRIBUTING.md)
- [用户指南](USER_GUIDE.md)
