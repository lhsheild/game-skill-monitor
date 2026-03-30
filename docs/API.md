# API 文档

## 概述

本文档描述了游戏技能监控宏工具的主要 API 接口。所有模块都位于 `src/` 目录下。

## 目录

- [检测层 API](#检测层-api)
- [业务层 API](#业务层-api)
- [应用层 API](#应用层-api)
- [数据模型](#数据模型)

---

## 检测层 API

### ScreenCapture

屏幕捕获模块，负责捕获游戏窗口画面。

#### 初始化

```python
from src.detection import ScreenCapture

capture = ScreenCapture()
```

#### 方法

##### `find_game_window(window_title: str) -> bool`

查找游戏窗口。

**参数**:
- `window_title`: 窗口标题（支持部分匹配）

**返回**: 是否找到窗口

**示例**:
```python
found = capture.find_game_window("Game Title")
```

##### `set_capture_region(region: Region) -> None`

设置捕获区域。

**参数**:
- `region`: Region 对象，包含 x, y, width, height

**示例**:
```python
from src.models import Region
region = Region(x=0, y=0, width=1920, height=1080)
capture.set_capture_region(region)
```

##### `capture_frame() -> np.ndarray`

捕获当前帧。

**返回**: numpy 数组（BGR 格式）

**示例**:
```python
frame = capture.capture_frame()
```

##### `start_capture(fps: int = 20) -> None`

启动异步捕获线程。

**参数**:
- `fps`: 目标帧率（默认 20）

##### `stop_capture() -> None`

停止捕获线程。

##### `is_window_visible() -> bool`

检测窗口是否可见（未最小化）。

**返回**: 窗口是否可见

---

### SkillDetector

AI 技能图标检测模块，使用 YOLO26。

#### 初始化

```python
from src.detection import SkillDetector

detector = SkillDetector(model_path="models/yolo26.pt")
```

**参数**:
- `model_path`: YOLO26 模型文件路径
- `confidence_threshold`: 置信度阈值（默认 0.7）
- `device`: 设备选择（'auto', 'cuda', 'mps', 'cpu'）

#### 方法

##### `detect_skills(frame: np.ndarray) -> List[Detection]`

检测技能图标。

**参数**:
- `frame`: 输入图像（numpy 数组）

**返回**: Detection 对象列表

**示例**:
```python
detections = detector.detect_skills(frame)
for det in detections:
    print(f"Skill: {det.skill_id}, Confidence: {det.confidence}")
```

---

### CooldownRecognizer

CD 时间识别模块，使用 OpenCV。

#### 初始化

```python
from src.detection import CooldownRecognizer

recognizer = CooldownRecognizer()
```

#### 方法

##### `detect_mask_coverage(icon_image: np.ndarray) -> float`

计算遮罩覆盖百分比。

**参数**:
- `icon_image`: 技能图标图像

**返回**: 遮罩覆盖率（0.0-1.0）

**示例**:
```python
coverage = recognizer.detect_mask_coverage(icon_image)
print(f"CD Coverage: {coverage:.2%}")
```

##### `is_skill_ready(icon_image: np.ndarray) -> bool`

快速判断技能是否就绪。

**参数**:
- `icon_image`: 技能图标图像

**返回**: 技能是否就绪

##### `estimate_from_mask(icon_image: np.ndarray, total_cd: float) -> float`

估算剩余 CD 时间。

**参数**:
- `icon_image`: 技能图标图像
- `total_cd`: 技能总 CD 时间（秒）

**返回**: 剩余 CD 时间（秒）

---

### BuffCountRecognizer

Buff 层数识别模块，使用 PaddleOCR。

#### 初始化

```python
from src.detection import BuffCountRecognizer

recognizer = BuffCountRecognizer()
```

#### 方法

##### `recognize_count(icon_image: np.ndarray) -> Optional[int]`

识别 Buff 层数。

**参数**:
- `icon_image`: 技能图标图像

**返回**: 识别的层数（1-99），如果无法识别返回 None

**示例**:
```python
count = recognizer.recognize_count(icon_image)
if count:
    print(f"Buff Count: {count}")
```

---

### SpecialStateDetector

特殊状态检测模块（高亮、闪烁）。

#### 初始化

```python
from src.detection import SpecialStateDetector

detector = SpecialStateDetector()
```

#### 方法

##### `get_special_state(icon_image: np.ndarray, skill_id: str) -> SpecialState`

综合判断特殊状态。

**参数**:
- `icon_image`: 技能图标图像
- `skill_id`: 技能 ID（用于历史帧管理）

**返回**: SpecialState 对象

**示例**:
```python
state = detector.get_special_state(icon_image, "skill_1")
print(f"Highlight: {state.is_highlighted}, Blink: {state.is_blinking}")
```

---

## 业务层 API

### GameStateManager

游戏状态管理模块，线程安全。

#### 初始化

```python
from src.state import GameStateManager

manager = GameStateManager(history_duration=10.0)
```

**参数**:
- `history_duration`: 历史状态保留时长（秒，默认 10.0）

#### 方法

##### `update_skill_state(skill_id: str, state: SkillState, cooldown: float, buff_count: Optional[int], special_state: SpecialState) -> None`

更新技能状态。

**参数**:
- `skill_id`: 技能 ID
- `state`: 技能状态（SkillState 枚举）
- `cooldown`: CD 时间（秒）
- `buff_count`: Buff 层数
- `special_state`: 特殊状态

**示例**:
```python
from src.models import SkillState, SpecialState

manager.update_skill_state(
    skill_id="skill_1",
    state=SkillState.READY,
    cooldown=0.0,
    buff_count=5,
    special_state=SpecialState(is_highlighted=True)
)
```

##### `get_skill_state(skill_id: str) -> SkillState`

查询技能状态。

**返回**: SkillState 枚举值

##### `get_cooldown(skill_id: str) -> float`

查询技能 CD 时间。

**返回**: CD 时间（秒）

##### `get_buff_count(skill_id: str) -> Optional[int]`

查询 Buff 层数。

**返回**: Buff 层数或 None

##### `get_special_state(skill_id: str) -> SpecialState`

查询特殊状态。

**返回**: SpecialState 对象

##### `get_state_snapshot() -> GameState`

获取当前完整状态快照。

**返回**: GameState 对象

##### `get_history(duration: float = 10.0) -> List[GameState]`

获取历史状态。

**参数**:
- `duration`: 查询时长（秒）

**返回**: GameState 对象列表

---

### ConditionEvaluator

条件评估模块，支持复杂逻辑。

#### 初始化

```python
from src.macro import ConditionEvaluator

evaluator = ConditionEvaluator(game_state_manager)
```

**参数**:
- `game_state_manager`: GameStateManager 实例

#### 方法

##### `evaluate(condition: Condition, script_id: str) -> bool`

评估条件。

**参数**:
- `condition`: Condition 对象
- `script_id`: 脚本 ID（用于计时器管理）

**返回**: 条件是否满足

**示例**:
```python
from src.models import Condition, ConditionType

# 简单条件
condition = Condition(
    type=ConditionType.SKILL_READY,
    skill_id="skill_1"
)
result = evaluator.evaluate(condition, "script_1")

# 复合条件
from src.models import LogicalOperator

condition = Condition(
    type=ConditionType.COMPOSITE,
    operator=LogicalOperator.AND,
    sub_conditions=[
        Condition(type=ConditionType.SKILL_READY, skill_id="skill_1"),
        Condition(type=ConditionType.CD_LESS_THAN, skill_id="skill_2", value=5.0)
    ]
)
result = evaluator.evaluate(condition, "script_1")
```

---

### ActionExecutor

动作执行模块，精确时序控制。

#### 初始化

```python
from src.macro import ActionExecutor

executor = ActionExecutor(input_simulator)
```

**参数**:
- `input_simulator`: InputSimulator 实例

#### 方法

##### `execute(action: Action) -> bool`

执行单个动作。

**参数**:
- `action`: Action 对象

**返回**: 是否执行成功

**示例**:
```python
from src.models import Action, ActionType

# 按键动作
action = Action(
    type=ActionType.KEY_PRESS,
    key="1",
    duration=0.1
)
executor.execute(action)

# 延迟动作
action = Action(
    type=ActionType.DELAY,
    milliseconds=100
)
executor.execute(action)
```

##### `execute_sequence(actions: List[Action]) -> bool`

执行动作序列。

**参数**:
- `actions`: Action 对象列表

**返回**: 是否全部执行成功

---

### InputSimulator

输入模拟模块，支持随机化。

#### 初始化

```python
from src.input import InputSimulator

simulator = InputSimulator(
    randomization_enabled=True,
    randomization_variance=0.02
)
```

**参数**:
- `randomization_enabled`: 是否启用随机化
- `randomization_variance`: 随机化方差（秒）

#### 方法

##### `press_key(key: str, duration: float = 0.1) -> None`

按键操作。

**参数**:
- `key`: 按键名称（如 '1', 'a', 'space'）
- `duration`: 按键持续时间（秒）

##### `release_key(key: str) -> None`

释放按键。

##### `click_mouse(x: int, y: int, button: str = 'left') -> None`

鼠标点击。

**参数**:
- `x`, `y`: 点击坐标
- `button`: 鼠标按钮（'left', 'right', 'middle'）

##### `delay(seconds: float) -> None`

精确延迟。

**参数**:
- `seconds`: 延迟时间（秒）

---

## 应用层 API

### MacroEngine

宏引擎核心模块。

#### 初始化

```python
from src.macro import MacroEngine

engine = MacroEngine(
    condition_evaluator=evaluator,
    action_executor=executor,
    game_state_manager=manager,
    evaluation_frequency=20.0
)
```

**参数**:
- `condition_evaluator`: ConditionEvaluator 实例
- `action_executor`: ActionExecutor 实例
- `game_state_manager`: GameStateManager 实例
- `evaluation_frequency`: 评估频率（Hz，默认 20.0）

#### 方法

##### `load_script(script: MacroScript) -> None`

加载宏脚本。

**参数**:
- `script`: MacroScript 对象

**示例**:
```python
from src.models import MacroScript, Condition, Action, ConditionType, ActionType

script = MacroScript(
    id="script_1",
    name="测试脚本",
    enabled=True,
    priority=5,
    conditions=Condition(type=ConditionType.SKILL_READY, skill_id="skill_1"),
    actions=[
        Action(type=ActionType.KEY_PRESS, key="1", duration=0.1)
    ],
    cooldown_ms=1000
)
engine.load_script(script)
```

##### `unload_script(script_id: str) -> None`

卸载宏脚本。

##### `start() -> None`

启动引擎。

##### `pause() -> None`

暂停引擎。

##### `resume() -> None`

恢复引擎。

##### `stop() -> None`

停止引擎。

##### `is_running() -> bool`

检查引擎是否运行中。

##### `is_paused() -> bool`

检查引擎是否暂停。

##### `get_execution_stats() -> Dict[str, ExecutionStats]`

获取执行统计。

**返回**: 脚本 ID 到 ExecutionStats 的映射

---

### StateTracker

检测流程协调模块。

#### 初始化

```python
from src.tracking import StateTracker

tracker = StateTracker(
    screen_capture=capture,
    skill_detector=detector,
    cooldown_recognizer=cd_recognizer,
    buff_count_recognizer=buff_recognizer,
    special_state_detector=special_detector,
    game_state_manager=manager
)
```

#### 方法

##### `start() -> None`

启动检测循环。

##### `stop() -> None`

停止检测循环。

---

### ModelTrainer

模型训练模块。

#### 初始化

```python
from src.training import ModelTrainer

trainer = ModelTrainer(base_model_path="models/yolo26_base.pt")
```

#### 方法

##### `start_capture_mode() -> None`

进入样本捕获模式。

##### `capture_sample(image: np.ndarray, label: str, bbox: BoundingBox) -> None`

捕获训练样本。

**参数**:
- `image`: 图像
- `label`: 标签
- `bbox`: 边界框

##### `get_sample_count(label: str) -> int`

查询样本数量。

##### `train_model(epochs: int = 50, batch_size: int = 16) -> None`

训练模型。

**参数**:
- `epochs`: 训练轮数
- `batch_size`: 批大小

##### `validate_model() -> Dict[str, float]`

验证模型。

**返回**: 验证指标（准确率、精确率、召回率等）

##### `export_model(output_path: str) -> None`

导出模型。

##### `import_model(model_path: str) -> None`

导入模型。

---

## 数据模型

### SkillState (枚举)

技能状态枚举。

```python
from src.models import SkillState

SkillState.READY      # 就绪
SkillState.COOLDOWN   # 冷却中
SkillState.ACTIVE     # 激活中
SkillState.DISABLED   # 禁用
```

### Detection

检测结果数据类。

```python
@dataclass
class Detection:
    skill_id: str
    confidence: float
    bbox: BoundingBox
    timestamp: float
```

### Condition

条件数据类。

```python
@dataclass
class Condition:
    type: ConditionType
    skill_id: Optional[str] = None
    value: Optional[float] = None
    operator: Optional[LogicalOperator] = None
    sub_conditions: Optional[List[Condition]] = None
```

### Action

动作数据类。

```python
@dataclass
class Action:
    type: ActionType
    key: Optional[str] = None
    duration: Optional[float] = None
    milliseconds: Optional[int] = None
    x: Optional[int] = None
    y: Optional[int] = None
    button: Optional[str] = None
    actions: Optional[List[Action]] = None
    count: Optional[int] = None
```

### MacroScript

宏脚本数据类。

```python
@dataclass
class MacroScript:
    id: str
    name: str
    enabled: bool
    priority: int
    conditions: Condition
    actions: List[Action]
    cooldown_ms: int = 0
    description: str = ""
```

---

## 错误处理

所有 API 方法可能抛出以下异常：

- `ValueError`: 参数无效
- `RuntimeError`: 运行时错误
- `FileNotFoundError`: 文件未找到
- `Exception`: 其他异常

建议使用 try-except 块捕获异常：

```python
try:
    result = detector.detect_skills(frame)
except Exception as e:
    logger.error(f"Detection failed: {e}")
```

---

## 日志

所有模块使用 Python logging 模块记录日志：

```python
import logging

logger = logging.getLogger(__name__)
logger.info("Operation completed")
logger.error("Operation failed", exc_info=True)
```

日志配置在 `src/logger.py` 中。

---

## 示例

### 完整示例：检测和执行宏

```python
from src.detection import ScreenCapture, SkillDetector, CooldownRecognizer
from src.state import GameStateManager
from src.macro import ConditionEvaluator, ActionExecutor, MacroEngine
from src.input import InputSimulator
from src.models import *

# 1. 初始化组件
capture = ScreenCapture()
detector = SkillDetector("models/yolo26.pt")
cd_recognizer = CooldownRecognizer()
manager = GameStateManager()
simulator = InputSimulator()

# 2. 创建宏引擎
evaluator = ConditionEvaluator(manager)
executor = ActionExecutor(simulator)
engine = MacroEngine(evaluator, executor, manager)

# 3. 加载宏脚本
script = MacroScript(
    id="auto_skill",
    name="自动释放技能",
    enabled=True,
    priority=5,
    conditions=Condition(
        type=ConditionType.SKILL_READY,
        skill_id="skill_1"
    ),
    actions=[
        Action(type=ActionType.KEY_PRESS, key="1", duration=0.1)
    ]
)
engine.load_script(script)

# 4. 启动系统
capture.find_game_window("Game Title")
engine.start()

# 5. 主循环
try:
    while True:
        frame = capture.capture_frame()
        detections = detector.detect_skills(frame)
        
        for det in detections:
            # 提取技能图标
            icon = frame[det.bbox.y:det.bbox.y+det.bbox.height,
                        det.bbox.x:det.bbox.x+det.bbox.width]
            
            # 识别 CD
            cd_coverage = cd_recognizer.detect_mask_coverage(icon)
            
            # 更新状态
            state = SkillState.READY if cd_coverage < 0.1 else SkillState.COOLDOWN
            manager.update_skill_state(
                skill_id=det.skill_id,
                state=state,
                cooldown=cd_coverage * 10.0,  # 假设总CD 10秒
                buff_count=None,
                special_state=SpecialState()
            )
        
        time.sleep(0.05)  # 20 FPS
        
except KeyboardInterrupt:
    engine.stop()
```

---

## 更多信息

- [架构文档](ARCHITECTURE.md)
- [测试文档](TESTING.md)
- [用户指南](USER_GUIDE.md)
