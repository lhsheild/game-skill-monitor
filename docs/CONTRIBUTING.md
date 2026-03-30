# 贡献指南

欢迎为游戏技能监控宏工具做出贡献！本文档将指导您如何参与项目开发。

## 目录

- [行为准则](#行为准则)
- [如何贡献](#如何贡献)
- [开发环境设置](#开发环境设置)
- [代码规范](#代码规范)
- [提交规范](#提交规范)
- [测试要求](#测试要求)
- [文档要求](#文档要求)
- [Pull Request 流程](#pull-request-流程)

## 行为准则

### 我们的承诺

为了营造一个开放和友好的环境，我们承诺：

- 尊重不同的观点和经验
- 接受建设性的批评
- 关注对社区最有利的事情
- 对其他社区成员表示同理心

### 不可接受的行为

- 使用性化的语言或图像
- 人身攻击或侮辱性评论
- 公开或私下骚扰
- 未经许可发布他人的私人信息
- 其他不道德或不专业的行为

## 如何贡献

### 报告 Bug

如果您发现了 bug，请创建一个 Issue 并包含以下信息：

1. **Bug 描述**: 清晰简洁地描述问题
2. **复现步骤**: 详细的复现步骤
3. **预期行为**: 您期望发生什么
4. **实际行为**: 实际发生了什么
5. **环境信息**:
   - 操作系统和版本
   - Python 版本
   - 相关依赖版本
6. **日志**: 相关的日志输出
7. **截图**: 如果适用，添加截图

**Bug 报告模板**:

```markdown
## Bug 描述
简要描述问题

## 复现步骤
1. 步骤 1
2. 步骤 2
3. 步骤 3

## 预期行为
描述预期行为

## 实际行为
描述实际行为

## 环境信息
- OS: Windows 10
- Python: 3.10.5
- 相关依赖: opencv-python 4.8.0

## 日志
```
粘贴相关日志
```

## 截图
如果适用，添加截图
```

### 建议新功能

如果您有新功能建议，请创建一个 Issue 并包含：

1. **功能描述**: 清晰描述建议的功能
2. **使用场景**: 为什么需要这个功能
3. **实现建议**: 如果有，提供实现思路
4. **替代方案**: 是否考虑过其他方案

### 提交代码

1. Fork 项目仓库
2. 创建功能分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

## 开发环境设置

### 1. 克隆仓库

```bash
git clone https://github.com/yourusername/game-skill-monitor.git
cd game-skill-monitor
```

### 2. 创建虚拟环境

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
# 安装项目依赖
pip install -r requirements.txt

# 安装开发依赖
pip install pytest pytest-cov pylint flake8 mypy black isort
```

### 4. 配置 IDE

#### VS Code

推荐安装以下扩展：
- Python
- Pylance
- Python Test Explorer

配置 `.vscode/settings.json`:

```json
{
    "python.linting.enabled": true,
    "python.linting.pylintEnabled": true,
    "python.linting.flake8Enabled": true,
    "python.formatting.provider": "black",
    "python.testing.pytestEnabled": true,
    "editor.formatOnSave": true,
    "[python]": {
        "editor.codeActionsOnSave": {
            "source.organizeImports": true
        }
    }
}
```

#### PyCharm

1. 打开项目
2. 配置 Python 解释器（虚拟环境）
3. 启用 pytest 作为测试运行器
4. 配置代码格式化工具（Black）

### 5. 验证环境

```bash
# 运行测试
python test_imports.py
python test_basic.py

# 运行代码检查
pylint src/
flake8 src/
mypy src/
```

## 代码规范

### Python 风格指南

遵循 [PEP 8](https://www.python.org/dev/peps/pep-0008/) 风格指南。

### 命名约定

#### 模块和包
- 使用小写字母
- 使用下划线分隔单词
- 例如: `screen_capture.py`, `game_state_manager.py`

#### 类
- 使用 PascalCase
- 例如: `ScreenCapture`, `GameStateManager`

#### 函数和方法
- 使用小写字母
- 使用下划线分隔单词
- 例如: `capture_frame()`, `get_skill_state()`

#### 变量
- 使用小写字母
- 使用下划线分隔单词
- 例如: `skill_id`, `cooldown_time`

#### 常量
- 使用大写字母
- 使用下划线分隔单词
- 例如: `MAX_RETRIES`, `DEFAULT_FPS`

#### 私有成员
- 使用单下划线前缀
- 例如: `_internal_method()`, `_private_var`

### 代码格式化

使用 [Black](https://github.com/psf/black) 格式化代码：

```bash
# 格式化单个文件
black src/detection/screen_capture.py

# 格式化整个目录
black src/

# 检查但不修改
black --check src/
```

### 导入排序

使用 [isort](https://pycqa.github.io/isort/) 排序导入：

```bash
# 排序导入
isort src/

# 检查但不修改
isort --check-only src/
```

导入顺序：
1. 标准库导入
2. 第三方库导入
3. 本地应用导入

```python
# 标准库
import os
import sys
from typing import List, Optional

# 第三方库
import numpy as np
import cv2
from PyQt6.QtWidgets import QWidget

# 本地应用
from src.models import SkillState, Detection
from src.detection import ScreenCapture
```

### 类型注解

使用类型注解提高代码可读性：

```python
from typing import List, Optional, Dict

def detect_skills(frame: np.ndarray) -> List[Detection]:
    """检测技能图标
    
    Args:
        frame: 输入图像
        
    Returns:
        Detection 对象列表
    """
    pass

def get_skill_state(skill_id: str) -> Optional[SkillState]:
    """查询技能状态
    
    Args:
        skill_id: 技能 ID
        
    Returns:
        技能状态，如果不存在返回 None
    """
    pass
```

### 文档字符串

使用 Google 风格的文档字符串：

```python
def complex_function(param1: int, param2: str, param3: bool = False) -> Dict[str, any]:
    """函数的简短描述
    
    更详细的描述，如果需要的话。可以包含多行。
    
    Args:
        param1: 参数1的描述
        param2: 参数2的描述
        param3: 参数3的描述（可选，默认 False）
        
    Returns:
        返回值的描述
        
    Raises:
        ValueError: 如果 param1 < 0
        RuntimeError: 如果操作失败
        
    Example:
        >>> result = complex_function(10, "test")
        >>> print(result)
        {'status': 'success'}
    """
    pass
```

### 错误处理

#### 使用具体的异常类型

```python
# 好
try:
    value = int(user_input)
except ValueError:
    logger.error("Invalid input: not a number")

# 不好
try:
    value = int(user_input)
except:
    pass
```

#### 记录异常信息

```python
try:
    result = risky_operation()
except Exception as e:
    logger.error(f"Operation failed: {e}", exc_info=True)
    raise
```

#### 自定义异常

```python
class ModelLoadError(Exception):
    """模型加载失败异常"""
    pass

class WindowNotFoundError(Exception):
    """窗口未找到异常"""
    pass
```

### 日志记录

使用 Python logging 模块：

```python
import logging

logger = logging.getLogger(__name__)

# 不同级别的日志
logger.debug("Detailed debug information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error message")
logger.critical("Critical error")

# 包含异常信息
try:
    risky_operation()
except Exception as e:
    logger.error("Operation failed", exc_info=True)
```

### 性能考虑

#### 避免不必要的计算

```python
# 好：缓存结果
class CooldownRecognizer:
    def __init__(self):
        self._cache = {}
    
    def detect_mask_coverage(self, icon: np.ndarray) -> float:
        cache_key = hash(icon.tobytes())
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        result = self._compute_coverage(icon)
        self._cache[cache_key] = result
        return result

# 不好：重复计算
def detect_mask_coverage(self, icon: np.ndarray) -> float:
    return self._compute_coverage(icon)  # 每次都计算
```

#### 使用生成器

```python
# 好：使用生成器
def get_history(self, duration: float):
    for state in self._history:
        if state.timestamp > time.time() - duration:
            yield state

# 不好：返回列表
def get_history(self, duration: float):
    return [state for state in self._history 
            if state.timestamp > time.time() - duration]
```

## 提交规范

### Commit Message 格式

使用 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

```
<type>(<scope>): <subject>

<body>

<footer>
```

#### Type

- `feat`: 新功能
- `fix`: Bug 修复
- `docs`: 文档更新
- `style`: 代码格式（不影响功能）
- `refactor`: 重构（不是新功能也不是 bug 修复）
- `perf`: 性能优化
- `test`: 测试相关
- `chore`: 构建过程或辅助工具的变动

#### Scope

模块名称，例如：
- `detection`: 检测层
- `macro`: 宏引擎
- `ui`: 用户界面
- `config`: 配置管理

#### Subject

- 使用祈使句，现在时态
- 不要大写首字母
- 不要以句号结尾
- 限制在 50 字符以内

#### 示例

```
feat(detection): add YOLO26 support

Implement YOLO26 model support for skill detection.
This provides better performance compared to YOLO11.

Closes #123
```

```
fix(macro): fix condition evaluation bug

Fix bug where composite conditions with NOT operator
were not evaluated correctly.

Fixes #456
```

## 测试要求

### 测试覆盖率

- 新功能必须包含测试
- 目标覆盖率: 80%+
- 核心模块覆盖率: 90%+

### 运行测试

```bash
# 运行所有测试
pytest tests/

# 运行特定测试
pytest tests/integration/test_macro_engine.py

# 运行覆盖率测试
pytest --cov=src tests/
```

### 测试类型

1. **单元测试**: 测试单个函数或方法
2. **集成测试**: 测试组件交互
3. **端到端测试**: 测试完整流程

### 测试示例

```python
def test_cooldown_recognizer_initialization():
    """测试 CooldownRecognizer 初始化"""
    recognizer = CooldownRecognizer()
    assert recognizer is not None

def test_detect_mask_coverage_returns_valid_range():
    """测试遮罩检测返回有效范围"""
    recognizer = CooldownRecognizer()
    icon = create_test_icon()
    
    coverage = recognizer.detect_mask_coverage(icon)
    
    assert 0.0 <= coverage <= 1.0
```

## 文档要求

### 代码文档

- 所有公共 API 必须有文档字符串
- 复杂逻辑需要注释说明
- 使用类型注解

### 用户文档

如果添加新功能，更新以下文档：

- `README.md`: 项目概述
- `docs/USER_GUIDE.md`: 用户指南
- `docs/API.md`: API 文档
- `docs/ARCHITECTURE.md`: 架构文档（如果影响架构）

### 文档格式

- 使用 Markdown 格式
- 使用清晰的标题层次
- 包含代码示例
- 添加截图（如果适用）

## Pull Request 流程

### 1. 创建 PR

- 使用描述性标题
- 填写 PR 模板
- 关联相关 Issue

### 2. PR 描述

包含以下内容：

```markdown
## 变更类型
- [ ] Bug 修复
- [ ] 新功能
- [ ] 重构
- [ ] 文档更新
- [ ] 其他

## 变更描述
简要描述您的更改

## 相关 Issue
Closes #123

## 测试
- [ ] 添加了新测试
- [ ] 所有测试通过
- [ ] 手动测试通过

## 检查清单
- [ ] 代码遵循项目规范
- [ ] 添加了必要的文档
- [ ] 更新了相关文档
- [ ] 没有引入新的警告
```

### 3. 代码审查

- 响应审查意见
- 进行必要的修改
- 保持讨论专业和建设性

### 4. 合并

- 确保所有检查通过
- 获得至少一个审查批准
- 使用 Squash and Merge

## 代码审查指南

### 作为审查者

- 保持友好和建设性
- 提供具体的建议
- 解释为什么需要更改
- 认可好的代码

### 作为被审查者

- 不要把批评当作个人攻击
- 解释您的设计决策
- 愿意接受建议
- 感谢审查者的时间

## 发布流程

### 版本号

使用 [语义化版本](https://semver.org/)：

- MAJOR: 不兼容的 API 更改
- MINOR: 向后兼容的新功能
- PATCH: 向后兼容的 bug 修复

例如: `1.2.3`

### 发布步骤

1. 更新版本号
2. 更新 CHANGELOG.md
3. 创建 Git tag
4. 推送到仓库
5. 创建 GitHub Release

## 获取帮助

如果您有任何问题：

1. 查看现有文档
2. 搜索现有 Issues
3. 创建新 Issue 提问
4. 加入社区讨论

## 许可证

通过贡献代码，您同意您的贡献将在与项目相同的许可证下发布。

## 致谢

感谢所有贡献者！您的贡献使这个项目变得更好。

---

再次感谢您的贡献！🎉
