# 技术设计文档

## 概述

游戏宏工具是一个基于AI图像识别的游戏辅助系统，专为诛仙世界游戏设计。系统通过实时屏幕捕获、YOLO目标检测模型识别技能图标状态，使用图像遮罩分析识别技能冷却进度，并通过可编程宏引擎自动执行技能释放操作。

### 核心目标

- 实时监测游戏技能状态（20+ FPS）
- 高精度AI识别（95%+ 准确率）
- 时钟式遮罩CD识别（±5%精度）
- 低延迟宏执行（<10ms）
- 低资源占用（<15% CPU，<500MB RAM）
- 可扩展的宏脚本系统
- 安全优先：推荐纯图像识别方案

### 技术栈选择

**编程语言**: Python 3.10+
- 丰富的AI/ML生态系统
- 优秀的图像处理库支持
- 快速原型开发能力

**AI模型**: YOLO26 (Ultralytics, 2026年1月发布)
- 端到端NMS-Free推理：原生支持无需后处理NMS，推理更快更简单
- CPU性能提升43%：专为边缘设备和低功耗设备优化
- MuSGD优化器：结合SGD和Muon（受Moonshot AI的Kimi K2启发），训练更稳定、收敛更快
- 小目标检测增强：ProgLoss + STAL算法，显著提升小目标识别准确率（非常适合技能图标检测）
- 移除DFL模块：简化导出，扩展边缘设备兼容性
- 双头架构：
  - One-to-One头（默认）：端到端预测，最多300个检测，无需NMS
  - One-to-Many头：传统YOLO输出，需要NMS，精度稍高
- 支持自定义训练和迁移学习
- GPU加速支持（CUDA/MPS）
- 轻量级部署，模型体积更小

**屏幕捕获**: mss (Multiple Screen Shots)
- 跨平台支持
- 高性能（60+ FPS）
- 低CPU占用

**输入模拟**: pynput
- 跨平台键盘鼠标控制
- 支持全局热键
- 精确的输入时序控制

**图像处理**: OpenCV (cv2)
- 用于CD遮罩识别的图像处理
- 色彩空间转换、二值化、轮廓检测
- 高性能的计算机视觉算法

**OCR识别**: PaddleOCR
- 用于识别技能图标上的Buff层数
- 支持中文和数字识别
- 轻量级模型，推理速度快
- 备选方案：EasyOCR（更易安装但速度稍慢）

**UI框架**: PyQt6
- 成熟的桌面应用框架
- 丰富的UI组件
- 良好的性能

**配置管理**: YAML + JSON
- YAML用于用户配置（可读性好）
- JSON用于模型数据和状态持久化

## 架构

### 系统架构图

```mermaid
graph TB
    subgraph "用户界面层"
        UI[PyQt6 主界面]
        Editor[宏编辑器]
        Trainer[模型训练界面]
        Debugger[调试面板]
    end
    
    subgraph "核心引擎层"
        MacroEngine[宏引擎]
        ConditionEvaluator[条件评估器]
        ActionExecutor[动作执行器]
    end
    
    subgraph "检测层"
        Capture[屏幕捕获模块]
        Detector[YOLO26检测器]
        CDRecognizer[CD遮罩识别 OpenCV]
        BuffOCR[Buff层数识别 OCR]
        SpecialState[特殊状态检测]
        StateTracker[状态跟踪器]
    end
    
    subgraph "输入层"
        InputSim[输入模拟器]
        Randomizer[随机化模块]
    end
    
    subgraph "数据层"
        GameState[游戏状态]
        Config[配置管理]
        ModelStore[模型存储]
    end
    
    UI --> MacroEngine
    Editor --> MacroEngine
    Trainer --> Detector
    Debugger --> MacroEngine
    
    MacroEngine --> ConditionEvaluator
    MacroEngine --> ActionExecutor
    
    ConditionEvaluator --> GameState
    ActionExecutor --> InputSim
    
    Capture --> Detector
    Detector --> CDRecognizer
    Detector --> BuffOCR
    Detector --> SpecialState
    CDRecognizer --> StateTracker
    BuffOCR --> StateTracker
    SpecialState --> StateTracker
    StateTracker --> GameState
    
    InputSim --> Randomizer
    
    Config --> MacroEngine
    Config --> Detector
    ModelStore --> Detector
    
    Capture -.->|监控| Game[诛仙世界客户端]
    InputSim -.->|输入| Game
```

### 架构层次

1. **用户界面层**: 提供用户交互界面，包括宏编辑、模型训练、调试等功能
2. **核心引擎层**: 宏脚本的解析、条件评估和动作执行
3. **检测层**: 屏幕捕获、AI识别、状态跟踪
4. **输入层**: 模拟键盘鼠标输入，添加人性化随机延迟
5. **数据层**: 游戏状态管理、配置持久化、模型存储

### 数据流

```mermaid
sequenceDiagram
    participant Game as 游戏客户端
    participant Capture as 屏幕捕获
    participant Detector as AI检测器
    participant State as 状态管理
    participant Engine as 宏引擎
    participant Input as 输入模拟
    
    loop 每50ms
        Capture->>Game: 捕获窗口画面
        Capture->>Detector: 传递图像帧
        Detector->>Detector: YOLO26定位技能图标
        Detector->>CDRecognizer: 传递图标区域
        CDRecognizer->>CDRecognizer: OpenCV识别遮罩百分比
        Detector->>BuffOCR: 传递图标区域
        BuffOCR->>BuffOCR: OCR识别Buff层数
        Detector->>SpecialState: 传递图标区域
        SpecialState->>SpecialState: 检测高亮/闪烁状态
        CDRecognizer->>State: 更新CD进度
        BuffOCR->>State: 更新Buff层数
        SpecialState->>State: 更新特殊状态
    end
    
    loop 每50ms
        Engine->>State: 读取游戏状态
        Engine->>Engine: 评估宏条件
        alt 条件满足
            Engine->>Input: 执行动作序列
            Input->>Input: 添加随机延迟
            Input->>Game: 发送输入事件
        end
    end
```

## 组件和接口

### CD识别方案详解

诛仙世界的技能冷却显示采用时钟式遮罩，系统提供两种识别方案：

#### 方案一：OpenCV图像遮罩识别（主要方案，推荐）

**原理**: 使用OpenCV分析技能图标上的透明黑白遮罩覆盖百分比

**职责分工**:
- **YOLO26**: 仅负责定位技能图标的边界框（bounding box）
- **OpenCV**: 负责分析边界框内的遮罩百分比，计算CD进度

**算法流程**:
```
1. YOLO26检测技能图标位置 → 获得边界框坐标
2. 提取边界框内的图标区域（ROI）
3. OpenCV图像处理：
   a. 色彩空间转换（BGR → HSV）
   b. 提取亮度通道（V通道）
   c. 二值化处理（区分遮罩和非遮罩区域）
   d. 形态学处理（去噪、平滑边缘）
4. 遮罩检测：
   a. 识别暗色/透明遮罩区域（二值化后的白色区域）
   b. 计算遮罩覆盖的像素数量
5. 进度计算：
   - 遮罩百分比 = 遮罩像素数 / 总像素数
   - CD进度 = 遮罩百分比（0-100%）
6. 可选：角度计算（更精确）
   - 使用轮廓检测找到遮罩边缘
   - 计算从12点钟方向的角度
   - 角度转换为进度（360° = 100%）
```

**优势**:
- 安全：纯图像处理，不触发反外挂
- 稳定：不受游戏更新影响
- 通用：适用于所有技能图标
- 高效：OpenCV优化的C++实现，处理速度快

**劣势**:
- 精度：约±5%误差
- 依赖：需要清晰的遮罩视觉效果

**详细实现请参考**: 组件3 - CD时间识别 (CooldownRecognizer)

#### 方案二：内存读取（可选方案，高风险）

**原理**: 直接读取游戏进程内存中的CD数据

**实现要求**:
- 使用Windows API: `OpenProcess`, `ReadProcessMemory`
- 通过特征码扫描定位CD数据地址
- 解析内存数据结构

**风险警告**:
- ⚠️ 可能触发反外挂检测
- ⚠️ 可能导致账号封禁
- ⚠️ 游戏更新后地址失效

**安全措施**:
- 默认禁用
- 启用前显示风险警告
- 检测到异常立即禁用
- 失败时降级到图像识别

**使用建议**:
- 仅供高级用户使用
- 需要极高精度时考虑
- 自行承担封号风险

### 1. 屏幕捕获模块 (ScreenCapture)

**职责**: 高性能捕获游戏窗口画面

**接口**:
```python
class ScreenCapture:
    def find_game_window(self, window_title: str) -> Optional[WindowHandle]
    def set_capture_region(self, region: Region) -> None
    def capture_frame(self) -> np.ndarray
    def start_capture(self, fps: int = 20) -> None
    def stop_capture(self) -> None
    def is_window_visible(self) -> bool
```

**关键实现细节**:
- 使用mss库进行跨平台屏幕捕获
- 支持指定区域捕获以提升性能
- 异步捕获线程，避免阻塞主线程
- 自动检测窗口最小化/隐藏状态

### 2. AI检测器 (SkillDetector)

**职责**: 使用YOLO26模型定位技能图标位置（仅负责边界框检测）

**接口**:
```python
class SkillDetector:
    def __init__(self, model_path: str, device: str = 'auto', use_one_to_many: bool = False)
    def detect_skills(self, frame: np.ndarray) -> List[Detection]
    def load_model(self, model_path: str) -> None
    def get_device_info(self) -> DeviceInfo
    def set_detection_head(self, use_one_to_many: bool) -> None
    
class Detection:
    skill_id: str
    bbox: BoundingBox
    confidence: float
    # 注意：状态、CD、Buff层数等由后续组件识别
```

**关键实现细节**:
- 基于YOLO26的自定义训练模型（2026年1月最新版本）
- 职责明确：仅负责定位技能图标的边界框，不进行状态识别
- 双头架构支持：
  - One-to-One头（默认）：端到端预测，无需NMS后处理，推理更快
  - One-to-Many头（可选）：传统YOLO输出，需要NMS，精度稍高
- 支持GPU加速（CUDA/MPS）和CPU优化（性能提升43%）
- 置信度阈值过滤（默认0.7）
- 批处理推理优化
- ProgLoss + STAL算法增强小目标检测，非常适合技能图标识别

**YOLO26升级理由**:
1. **端到端推理**: NMS-Free架构，推理流程更简单，延迟更低
2. **CPU性能提升43%**: 专为边缘设备优化，降低硬件要求
3. **小目标检测增强**: ProgLoss + STAL算法显著提升小图标识别准确率
4. **训练优化**: MuSGD优化器（受Kimi K2启发）提供更稳定的训练和更快的收敛
5. **简化部署**: 移除DFL模块，扩展边缘设备兼容性
6. **灵活性**: 双头架构可根据需求选择速度优先或精度优先

### 3. CD时间识别 (CooldownRecognizer)

**职责**: 使用OpenCV图像处理识别技能冷却进度（基于时钟式遮罩）

**接口**:
```python
class CooldownRecognizer:
    def estimate_from_mask(self, icon_region: np.ndarray) -> float
    def detect_mask_coverage(self, icon_region: np.ndarray) -> float
    def calculate_angle_from_mask(self, icon_region: np.ndarray) -> float
    def is_skill_ready(self, icon_region: np.ndarray) -> bool
    
    # 可选：内存读取方案（高风险）
    def read_cooldown_from_memory(self, skill_id: str, enabled: bool = False) -> Optional[float]
```

**关键实现细节**:

**OpenCV图像处理流程**（主要方案）:

诛仙世界使用透明黑白遮罩（时钟式）显示CD，无数字显示。系统通过OpenCV分析遮罩覆盖百分比来识别CD进度。

**详细算法步骤**:

```python
def estimate_from_mask(self, icon_region: np.ndarray) -> float:
    """
    使用OpenCV识别时钟式遮罩的CD进度
    
    参数:
        icon_region: YOLO检测到的技能图标区域（BGR格式）
    
    返回:
        CD进度百分比 (0.0-1.0)，0表示技能就绪，1表示刚进入CD
    """
    
    # 步骤1: 色彩空间转换
    # 将BGR转换为HSV，便于分离亮度信息
    hsv = cv2.cvtColor(icon_region, cv2.COLOR_BGR2HSV)
    
    # 步骤2: 提取亮度通道
    # HSV的V通道代表亮度，遮罩区域通常较暗
    value_channel = hsv[:, :, 2]
    
    # 步骤3: 二值化处理
    # 将图像分为遮罩区域（暗）和非遮罩区域（亮）
    # 阈值100可根据实际游戏画面调整
    _, binary_mask = cv2.threshold(
        value_channel, 
        100,  # 阈值：低于此值视为遮罩
        255,  # 最大值
        cv2.THRESH_BINARY_INV  # 反转：遮罩区域为白色
    )
    
    # 步骤4: 形态学处理（可选）
    # 去除噪点，平滑遮罩边缘
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_CLOSE, kernel)
    binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel)
    
    # 步骤5: 计算遮罩覆盖百分比
    mask_pixels = np.sum(binary_mask > 0)
    total_pixels = binary_mask.shape[0] * binary_mask.shape[1]
    coverage = mask_pixels / total_pixels
    
    # 步骤6: 边缘情况处理
    # 完全无遮罩：技能就绪
    if coverage < 0.05:
        return 0.0
    # 完全遮罩：刚进入CD
    if coverage > 0.95:
        return 1.0
    
    return coverage

def calculate_angle_from_mask(self, icon_region: np.ndarray) -> float:
    """
    可选：通过检测遮罩边缘角度计算CD进度（更精确但计算量更大）
    
    时钟式遮罩从12点钟方向顺时针扫描
    """
    # 获取二值化遮罩
    hsv = cv2.cvtColor(icon_region, cv2.COLOR_BGR2HSV)
    value_channel = hsv[:, :, 2]
    _, binary_mask = cv2.threshold(value_channel, 100, 255, cv2.THRESH_BINARY_INV)
    
    # 查找遮罩轮廓
    contours, _ = cv2.findContours(
        binary_mask, 
        cv2.RETR_EXTERNAL, 
        cv2.CHAIN_APPROX_SIMPLE
    )
    
    if not contours:
        return 0.0  # 无遮罩，技能就绪
    
    # 获取最大轮廓（主遮罩区域）
    main_contour = max(contours, key=cv2.contourArea)
    
    # 计算图标中心点
    h, w = icon_region.shape[:2]
    center_x, center_y = w // 2, h // 2
    
    # 查找遮罩边缘点（与非遮罩区域的分界线）
    # 从中心点向外扫描，找到遮罩边缘的角度
    edge_angles = []
    for point in main_contour.squeeze():
        px, py = point
        # 计算从中心到边缘点的角度
        angle = np.arctan2(py - center_y, px - center_x)
        # 转换为0-360度，12点钟方向为0度
        angle_deg = (np.degrees(angle) + 90) % 360
        edge_angles.append(angle_deg)
    
    if not edge_angles:
        return 0.0
    
    # 遮罩边缘的角度范围代表CD进度
    # 时钟式遮罩：0度（12点钟）开始顺时针扫描
    min_angle = min(edge_angles)
    max_angle = max(edge_angles)
    
    # 计算遮罩覆盖的角度范围
    angle_coverage = (max_angle - min_angle) / 360.0
    
    return angle_coverage

def is_skill_ready(self, icon_region: np.ndarray) -> bool:
    """
    快速判断技能是否就绪（无遮罩或遮罩极少）
    """
    coverage = self.estimate_from_mask(icon_region)
    return coverage < 0.05  # 遮罩覆盖小于5%视为就绪
```

**OpenCV处理优化**:
- 缓存识别结果，避免重复计算相同帧
- 使用ROI（感兴趣区域）减少处理范围
- 多线程处理多个技能图标
- 自适应阈值：根据游戏亮度自动调整二值化阈值

**可选方案：内存读取（用户可选）**
- 通过读取游戏进程内存获取精确CD时间
- 风险警告：可能触发反外挂检测，导致封号
- 实现要求：
  - 默认禁用，需用户明确启用
  - UI中显著警告反外挂风险
  - 提供免责声明和确认对话框
  - 使用进程内存读取API（Windows: ReadProcessMemory）
  - 需要定位CD数据的内存地址（通过特征码扫描）
- 优势：提供毫秒级精确CD时间
- 劣势：高风险、需要维护内存地址、游戏更新后可能失效

### 4. 特殊状态检测 (SpecialStateDetector)

**职责**: 检测技能图标的特殊视觉状态（高亮、闪烁等）

**接口**:
```python
class SpecialStateDetector:
    def detect_highlight(self, icon_region: np.ndarray) -> bool
    def detect_blink(self, icon_history: List[np.ndarray]) -> bool
    def analyze_brightness(self, icon_region: np.ndarray) -> float
    def detect_color_shift(self, icon_region: np.ndarray, reference: np.ndarray) -> bool
    def get_special_state(self, icon_region: np.ndarray, history: List[np.ndarray]) -> SpecialState
```

**关键实现细节**:

**高亮状态检测**:
技能可用或触发特效时，图标通常会高亮显示（整体亮度提升、边缘发光等）

```python
def detect_highlight(self, icon_region: np.ndarray) -> bool:
    """
    检测技能图标是否处于高亮状态
    
    检测方法：
    1. 计算图标整体亮度
    2. 检测边缘是否有发光效果
    3. 与基准图标对比亮度差异
    """
    # 转换为HSV，提取亮度通道
    hsv = cv2.cvtColor(icon_region, cv2.COLOR_BGR2HSV)
    value_channel = hsv[:, :, 2]
    
    # 计算平均亮度
    avg_brightness = np.mean(value_channel)
    
    # 检测边缘亮度（发光效果通常在边缘）
    edges = cv2.Canny(value_channel, 50, 150)
    edge_brightness = np.mean(value_channel[edges > 0]) if np.any(edges) else 0
    
    # 高亮判定：整体亮度高且边缘亮度显著
    is_bright = avg_brightness > 150  # 阈值可调
    has_glow = edge_brightness > 180
    
    return is_bright or has_glow

def analyze_brightness(self, icon_region: np.ndarray) -> float:
    """
    分析图标亮度值（0-255）
    """
    hsv = cv2.cvtColor(icon_region, cv2.COLOR_BGR2HSV)
    return np.mean(hsv[:, :, 2])
```

**闪烁状态检测**:
某些技能在特定条件下会闪烁（如可触发连击、能量充满等）

```python
def detect_blink(self, icon_history: List[np.ndarray]) -> bool:
    """
    检测技能图标是否闪烁
    
    需要多帧分析（至少3-5帧）
    闪烁特征：亮度在短时间内周期性变化
    
    参数:
        icon_history: 最近N帧的图标图像（按时间顺序）
    """
    if len(icon_history) < 3:
        return False
    
    # 计算每帧的亮度
    brightness_values = []
    for frame in icon_history:
        brightness = self.analyze_brightness(frame)
        brightness_values.append(brightness)
    
    # 检测亮度变化模式
    # 闪烁特征：亮度值呈现周期性波动
    brightness_array = np.array(brightness_values)
    
    # 计算亮度变化的标准差
    std_dev = np.std(brightness_array)
    
    # 检测是否有明显的亮暗交替
    # 计算相邻帧的亮度差异
    diffs = np.abs(np.diff(brightness_array))
    avg_diff = np.mean(diffs)
    
    # 闪烁判定：标准差大且相邻帧差异显著
    is_blinking = std_dev > 20 and avg_diff > 15
    
    return is_blinking

def detect_color_shift(self, icon_region: np.ndarray, reference: np.ndarray) -> bool:
    """
    检测颜色变化（某些技能状态会改变图标颜色）
    
    参数:
        icon_region: 当前图标
        reference: 参考图标（正常状态）
    """
    # 转换为HSV
    hsv_current = cv2.cvtColor(icon_region, cv2.COLOR_BGR2HSV)
    hsv_reference = cv2.cvtColor(reference, cv2.COLOR_BGR2HSV)
    
    # 比较色调（H通道）
    hue_diff = np.mean(np.abs(hsv_current[:, :, 0] - hsv_reference[:, :, 0]))
    
    # 比较饱和度（S通道）
    sat_diff = np.mean(np.abs(hsv_current[:, :, 1] - hsv_reference[:, :, 1]))
    
    # 颜色变化判定
    has_color_shift = hue_diff > 10 or sat_diff > 30
    
    return has_color_shift
```

**特殊状态枚举**:
```python
class SpecialState(Enum):
    NORMAL = "normal"              # 正常状态
    HIGHLIGHTED = "highlighted"    # 高亮（技能可用/强化）
    BLINKING = "blinking"          # 闪烁（特殊触发条件）
    GLOWING = "glowing"            # 发光（能量充满）
    COLOR_SHIFTED = "color_shifted" # 颜色变化（状态改变）
```

**性能优化**:
- 仅在需要时进行闪烁检测（需要历史帧）
- 使用降采样减少计算量
- 缓存参考图标，避免重复加载

### 5. Buff层数识别 (BuffCountRecognizer)

**职责**: 使用OCR识别技能图标上显示的Buff层数

**接口**:
```python
class BuffCountRecognizer:
    def __init__(self, ocr_engine: str = 'paddleocr')
    def recognize_count(self, icon_region: np.ndarray) -> Optional[int]
    def preprocess_for_ocr(self, icon_region: np.ndarray) -> np.ndarray
    def extract_number_region(self, icon_region: np.ndarray) -> Optional[np.ndarray]
    def validate_count(self, text: str) -> Optional[int]
```

**关键实现细节**:

**OCR引擎选择**:

1. **PaddleOCR**（推荐）:
   - 优势：轻量级、速度快、支持中文和数字
   - 模型小（约10MB）
   - 推理速度快（<20ms）
   - 适合实时识别

2. **EasyOCR**（备选）:
   - 优势：安装简单、准确率高
   - 劣势：模型较大、速度稍慢
   - 适合对精度要求高的场景

**实现流程**:

```python
def recognize_count(self, icon_region: np.ndarray) -> Optional[int]:
    """
    识别技能图标上的Buff层数
    
    Buff层数通常显示在图标的右下角或右上角
    数字范围：1-99（大多数游戏）
    
    返回:
        识别到的层数，如果无法识别返回None
    """
    # 步骤1: 提取数字区域
    number_region = self.extract_number_region(icon_region)
    if number_region is None:
        return None
    
    # 步骤2: 图像预处理
    processed = self.preprocess_for_ocr(number_region)
    
    # 步骤3: OCR识别
    if self.ocr_engine == 'paddleocr':
        result = self.paddle_ocr.ocr(processed, cls=False)
        if result and len(result) > 0:
            text = result[0][1][0]  # 提取文本
        else:
            return None
    else:  # easyocr
        result = self.easy_ocr.readtext(processed)
        if result:
            text = result[0][1]  # 提取文本
        else:
            return None
    
    # 步骤4: 验证和转换
    count = self.validate_count(text)
    return count

def extract_number_region(self, icon_region: np.ndarray) -> Optional[np.ndarray]:
    """
    从技能图标中提取数字显示区域
    
    Buff层数通常在右下角，占图标的约1/4区域
    """
    h, w = icon_region.shape[:2]
    
    # 定义可能的数字位置（右下角、右上角）
    regions = [
        icon_region[int(h*0.6):h, int(w*0.6):w],  # 右下角
        icon_region[0:int(h*0.4), int(w*0.6):w],  # 右上角
    ]
    
    # 选择对比度最高的区域（数字通常有高对比度）
    best_region = None
    max_contrast = 0
    
    for region in regions:
        if region.size == 0:
            continue
        gray = cv2.cvtColor(region, cv2.COLOR_BGR2GRAY)
        contrast = np.std(gray)
        if contrast > max_contrast:
            max_contrast = contrast
            best_region = region
    
    # 对比度阈值：过低说明没有数字
    if max_contrast < 20:
        return None
    
    return best_region

def preprocess_for_ocr(self, icon_region: np.ndarray) -> np.ndarray:
    """
    OCR预处理：提高数字识别准确率
    """
    # 转换为灰度图
    gray = cv2.cvtColor(icon_region, cv2.COLOR_BGR2GRAY)
    
    # 放大图像（OCR对小图像识别效果差）
    scale_factor = 3
    h, w = gray.shape
    enlarged = cv2.resize(gray, (w * scale_factor, h * scale_factor), 
                         interpolation=cv2.INTER_CUBIC)
    
    # 二值化：增强对比度
    # 使用自适应阈值，适应不同亮度背景
    binary = cv2.adaptiveThreshold(
        enlarged,
        255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY,
        11,  # 邻域大小
        2    # 常数
    )
    
    # 去噪
    denoised = cv2.fastNlMeansDenoising(binary, h=10)
    
    # 形态学处理：连接断裂的笔画
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (2, 2))
    processed = cv2.morphologyEx(denoised, cv2.MORPH_CLOSE, kernel)
    
    return processed

def validate_count(self, text: str) -> Optional[int]:
    """
    验证OCR结果是否为有效的Buff层数
    """
    # 移除非数字字符
    digits = ''.join(filter(str.isdigit, text))
    
    if not digits:
        return None
    
    try:
        count = int(digits)
        # Buff层数通常在1-99范围内
        if 1 <= count <= 99:
            return count
        else:
            return None
    except ValueError:
        return None
```

**OCR优化策略**:
- 仅在检测到可能有数字时才运行OCR（通过对比度判断）
- 缓存OCR结果，相同图像不重复识别
- 使用置信度阈值过滤低质量结果
- 多帧平滑：连续多帧识别到相同数字才确认

**错误处理**:
- OCR失败时返回None，不影响其他功能
- 记录识别失败的图像，用于后续模型优化
- 提供手动标注工具，改进识别准确率

### 6. 游戏状态管理 (GameStateManager)

**职责**: 维护实时游戏状态信息

**接口**:
```python
class GameStateManager:
    def update_skill_state(self, skill_id: str, state: SkillState, cooldown: Optional[float], 
                          buff_count: Optional[int] = None, special_state: Optional[SpecialState] = None) -> None
    def get_skill_state(self, skill_id: str) -> Optional[SkillState]
    def get_cooldown(self, skill_id: str) -> Optional[float]
    def get_buff_count(self, skill_id: str) -> Optional[int]
    def get_special_state(self, skill_id: str) -> Optional[SpecialState]
    def get_state_snapshot(self) -> GameState
    def get_history(self, duration_seconds: float = 10.0) -> List[GameState]
    def clear_history(self) -> None
```

**关键实现细节**:
- 线程安全的状态存储（使用锁）
- 循环缓冲区存储历史状态（10秒）
- 状态变更事件通知机制
- 高效的查询接口
- 支持Buff层数和特殊状态的存储和查询

### 7. 宏引擎 (MacroEngine)

**职责**: 解析、评估和执行宏脚本

**接口**:
```python
class MacroEngine:
    def load_script(self, script: MacroScript) -> None
    def unload_script(self, script_id: str) -> None
    def start(self) -> None
    def pause(self) -> None
    def stop(self) -> None
    def evaluate_conditions(self) -> List[str]  # 返回满足条件的脚本ID
    def execute_actions(self, script_id: str) -> None
    def get_execution_stats(self) -> ExecutionStats
```

**关键实现细节**:
- 独立的评估线程（20Hz）
- 条件表达式解析器（支持AND/OR/NOT）
- 动作队列和顺序执行
- 脚本优先级管理

### 8. 条件评估器 (ConditionEvaluator)

**职责**: 评估宏脚本中的条件表达式

**接口**:
```python
class ConditionEvaluator:
    def evaluate(self, condition: Condition, game_state: GameState) -> bool
    def parse_condition(self, condition_str: str) -> Condition
    
class Condition:
    type: ConditionType  # SKILL_READY, CD_LESS_THAN, CD_GREATER_THAN, TIME_ELAPSED, etc.
    parameters: Dict[str, Any]
    operator: Optional[LogicalOperator]  # AND, OR, NOT
    sub_conditions: Optional[List[Condition]]
```

**关键实现细节**:
- 递归条件树评估
- 支持复合条件（AND/OR/NOT）
- 时间条件跟踪（计时器）
- 序列条件状态机

### 9. 动作执行器 (ActionExecutor)

**职责**: 执行宏脚本定义的动作

**接口**:
```python
class ActionExecutor:
    def execute(self, action: Action) -> None
    def execute_sequence(self, actions: List[Action]) -> None
    
class Action:
    type: ActionType  # KEY_PRESS, KEY_RELEASE, MOUSE_CLICK, DELAY, etc.
    parameters: Dict[str, Any]
```

**关键实现细节**:
- 动作队列管理
- 精确时序控制（毫秒级）
- 动作执行日志
- 错误恢复机制

### 10. 输入模拟器 (InputSimulator)

**职责**: 模拟键盘鼠标输入到游戏窗口

**接口**:
```python
class InputSimulator:
    def press_key(self, key: str, duration_ms: int = 50) -> None
    def release_key(self, key: str) -> None
    def click_mouse(self, x: int, y: int, button: MouseButton = MouseButton.LEFT) -> None
    def delay(self, milliseconds: int) -> None
    def set_randomization(self, enabled: bool, variance_ms: int = 10) -> None
```

**关键实现细节**:
- 使用pynput库进行输入模拟
- 仅向目标窗口发送输入
- 随机化延迟（高斯分布）
- 输入事件日志记录

### 11. 宏编辑器 (MacroEditor)

**职责**: 提供可视化和文本化的宏脚本编辑界面

**接口**:
```python
class MacroEditor:
    def create_script(self) -> MacroScript
    def edit_script(self, script_id: str) -> None
    def validate_script(self, script: MacroScript) -> ValidationResult
    def save_script(self, script: MacroScript) -> None
    def load_script(self, script_id: str) -> MacroScript
    def export_script(self, script_id: str, path: str) -> None
    def import_script(self, path: str) -> MacroScript
```

**关键实现细节**:
- 拖拽式条件和动作构建
- 实时语法验证
- 文本模式支持DSL语法
- 脚本模板库

### 12. 模型训练器 (ModelTrainer)

**职责**: 支持用户训练自定义技能识别模型

**接口**:
```python
class ModelTrainer:
    def start_capture_mode(self) -> None
    def capture_sample(self, label: str, bbox: BoundingBox) -> None
    def get_sample_count(self, label: str) -> int
    def train_model(self, epochs: int = 100) -> TrainingResult
    def validate_model(self) -> ValidationMetrics
    def export_model(self, path: str) -> None
    def import_model(self, path: str) -> None
```

**关键实现细节**:
- 数据增强（旋转、缩放、亮度调整）
- 迁移学习（基于预训练YOLO）
- 训练进度回调
- 验证集自动分割（80/20）

### 13. 配置管理器 (ConfigManager)

**职责**: 管理系统配置和持久化

**接口**:
```python
class ConfigManager:
    def load_config(self, profile: str = 'default') -> Config
    def save_config(self, config: Config) -> None
    def create_profile(self, name: str) -> None
    def switch_profile(self, name: str) -> None
    def list_profiles(self) -> List[str]
```

**关键实现细节**:
- YAML格式配置文件
- 多配置文件支持
- 配置验证和默认值
- 自动保存机制（防抖1秒）

## 数据模型

### SkillState (枚举)

```python
class SkillState(Enum):
    READY = "ready"              # 技能可用
    COOLDOWN = "cooldown"        # 冷却中
    UNAVAILABLE = "unavailable"  # 不可用（如蓝量不足）
    UNKNOWN = "unknown"          # 未知状态

class SpecialState(Enum):
    NORMAL = "normal"              # 正常状态
    HIGHLIGHTED = "highlighted"    # 高亮（技能可用/强化）
    BLINKING = "blinking"          # 闪烁（特殊触发条件）
    GLOWING = "glowing"            # 发光（能量充满）
    COLOR_SHIFTED = "color_shifted" # 颜色变化（状态改变）
```

### Detection (检测结果)

```python
@dataclass
class Detection:
    skill_id: str                    # 技能唯一标识
    bbox: BoundingBox                # 边界框坐标（YOLO检测）
    confidence: float                # 置信度 [0, 1]
    state: SkillState                # 技能状态（由后续组件识别）
    cooldown_progress: Optional[float] # CD进度 [0, 1]（OpenCV识别）
    buff_count: Optional[int]        # Buff层数（OCR识别）
    special_state: SpecialState      # 特殊状态（高亮/闪烁等）
    timestamp: float                 # 检测时间戳
```

### BoundingBox (边界框)

```python
@dataclass
class BoundingBox:
    x: int      # 左上角X坐标
    y: int      # 左上角Y坐标
    width: int  # 宽度
    height: int # 高度
```

### Region (区域)

```python
@dataclass
class Region:
    left: int
    top: int
    width: int
    height: int
```

### GameState (游戏状态)

```python
@dataclass
class GameState:
    timestamp: float                          # 状态时间戳
    skills: Dict[str, SkillInfo]              # 技能ID -> 技能信息
    custom_elements: Dict[str, ElementInfo]   # 自定义元素状态
    
@dataclass
class SkillInfo:
    state: SkillState
    cooldown_progress: Optional[float]  # CD进度 [0, 1]
    buff_count: Optional[int]           # Buff层数
    special_state: SpecialState         # 特殊状态
    last_used: Optional[float]          # 上次使用时间戳
    position: BoundingBox               # 屏幕位置
```

### MacroScript (宏脚本)

```python
@dataclass
class MacroScript:
    id: str                      # 脚本唯一ID
    name: str                    # 脚本名称
    enabled: bool                # 是否启用
    priority: int                # 优先级（数字越大越优先）
    conditions: Condition        # 触发条件（根节点）
    actions: List[Action]        # 动作序列
    cooldown_ms: int             # 脚本自身冷却时间
    last_executed: Optional[float] # 上次执行时间
```

### Condition (条件)

```python
@dataclass
class Condition:
    type: ConditionType
    operator: Optional[LogicalOperator]  # None表示叶子节点
    sub_conditions: Optional[List[Condition]]  # 子条件（用于复合条件）
    
    # 叶子条件参数
    skill_id: Optional[str]
    comparison: Optional[ComparisonOperator]  # <, >, <=, >=, ==
    value: Optional[Any]
    
class ConditionType(Enum):
    SKILL_READY = "skill_ready"
    SKILL_COOLDOWN = "skill_cooldown"
    CD_LESS_THAN = "cd_less_than"
    CD_GREATER_THAN = "cd_greater_than"
    TIME_ELAPSED = "time_elapsed"
    SKILL_SEQUENCE = "skill_sequence"
    CUSTOM_ELEMENT = "custom_element"
    COMPOSITE = "composite"  # 复合条件
    
class LogicalOperator(Enum):
    AND = "and"
    OR = "or"
    NOT = "not"
```

### Action (动作)

```python
@dataclass
class Action:
    type: ActionType
    parameters: Dict[str, Any]
    
class ActionType(Enum):
    KEY_PRESS = "key_press"        # 参数: key, duration_ms
    KEY_RELEASE = "key_release"    # 参数: key
    MOUSE_CLICK = "mouse_click"    # 参数: x, y, button
    DELAY = "delay"                # 参数: milliseconds
    SEQUENCE = "sequence"          # 参数: actions (嵌套动作列表)
    LOOP = "loop"                  # 参数: actions, count
```

### Config (配置)

```python
@dataclass
class Config:
    # 捕获配置
    capture_fps: int = 20
    capture_region: Optional[Region] = None
    game_window_title: str = "诛仙世界"
    
    # 检测配置
    model_path: str = "models/skills.pt"
    detection_confidence: float = 0.7
    use_gpu: bool = True
    yolo_version: str = "yolo26"  # YOLO版本标识
    yolo_use_one_to_many: bool = False  # 是否使用One-to-Many头（默认使用One-to-One）
    
    # CD识别配置
    cd_recognition_method: str = "mask"  # "mask" 或 "memory"
    memory_read_enabled: bool = False    # 内存读取功能（默认禁用）
    memory_read_warning_shown: bool = False  # 是否已显示风险警告
    mask_threshold: int = 100            # 遮罩二值化阈值
    
    # Buff层数识别配置
    buff_ocr_enabled: bool = True        # 是否启用Buff层数识别
    ocr_engine: str = "paddleocr"        # OCR引擎：paddleocr 或 easyocr
    ocr_confidence_threshold: float = 0.6 # OCR置信度阈值
    
    # 特殊状态检测配置
    special_state_enabled: bool = True   # 是否启用特殊状态检测
    blink_detection_frames: int = 5      # 闪烁检测需要的历史帧数
    highlight_threshold: int = 150       # 高亮检测亮度阈值
    
    # 宏引擎配置
    evaluation_rate_hz: int = 20
    max_action_delay_ms: int = 10
    
    # 输入随机化配置
    randomization_enabled: bool = True
    delay_variance_ms: int = 10
    
    # 性能配置
    max_cpu_percent: float = 15.0
    max_memory_mb: int = 500
    
    # 热键配置
    toggle_hotkey: str = "F9"
    pause_hotkey: str = "F10"
    
    # 日志配置
    log_level: str = "INFO"
    log_file: str = "logs/macro.log"
```

### TrainingData (训练数据)

```python
@dataclass
class TrainingData:
    samples: List[TrainingSample]
    
@dataclass
class TrainingSample:
    image: np.ndarray
    label: str
    bbox: BoundingBox
    metadata: Dict[str, Any]
```

### ExecutionStats (执行统计)

```python
@dataclass
class ExecutionStats:
    script_id: str
    total_executions: int
    successful_executions: int
    failed_executions: int
    average_execution_time_ms: float
    actions_per_minute: float
    last_execution: Optional[float]
```


## 正确性属性

*属性是指在系统所有有效执行过程中都应该保持为真的特征或行为——本质上是关于系统应该做什么的形式化陈述。属性是人类可读规范和机器可验证正确性保证之间的桥梁。*

### 属性 1: 屏幕捕获帧率保证

*对于任意*正常运行的屏幕捕获会话，在1秒的采样窗口内，实际捕获的帧数应该不少于20帧

**验证需求: 1.1**

### 属性 2: 捕获区域正确性

*对于任意*设置的捕获区域，捕获的图像尺寸应该与指定区域的宽度和高度完全匹配

**验证需求: 1.3, 1.5**

### 属性 3: 单帧捕获延迟限制

*对于任意*单次屏幕捕获操作，从开始到完成的时间应该不超过30毫秒

**验证需求: 1.4**

### 属性 4: 检测结果完整性

*对于任意*检测结果，必须包含技能ID、边界框坐标、置信度和状态分类，且状态必须是有效的SkillState枚举值

**验证需求: 2.2, 2.3**

### 属性 5: 检测延迟限制

*对于任意*输入的图像帧，AI检测模型应该在50毫秒内完成所有技能图标的识别并返回结果

**验证需求: 2.1**

### 属性 6: 自定义元素检测支持

*对于任意*经过训练的自定义游戏UI元素，检测器应该能够识别并返回其位置和状态信息

**验证需求: 2.6**

### 属性 7: 冷却进度识别

*对于任意*处于冷却状态的技能图标，系统应该通过遮罩覆盖百分比识别并返回CD进度（0-100%）

**验证需求: 3.1, 3.3**

### 属性 7.1: 遮罩识别精度

*对于任意*已知CD进度的测试图像，遮罩识别算法返回的进度值应该在实际进度的±5%误差范围内

**验证需求: 3.1**

### 属性 7.2: 内存读取降级

*对于任意*内存读取失败的情况，系统应该自动降级到图像遮罩识别方案，并仍能返回有效的CD进度

**验证需求: 3.3**

### 属性 8: 状态更新频率

*对于任意*正常运行的监控会话，游戏状态和冷却时间的更新频率应该不低于每秒10次

**验证需求: 3.4, 4.3**

### 属性 9: 游戏状态同步

*对于任意*检测到的技能，游戏状态管理器应该包含该技能的最新状态信息，包括状态类型和冷却时间（如果适用）

**验证需求: 4.1, 4.2**

### 属性 10: 状态历史保留

*对于任意*时间点，游戏状态管理器应该保留过去10秒内的所有状态快照，且查询历史时应该能返回该时间范围内的数据

**验证需求: 4.5**

### 属性 11: 条件类型支持

*对于任意*支持的条件类型（技能就绪、技能冷却、CD比较、时间条件、序列条件、自定义元素），宏编辑器应该能够创建该类型的条件对象

**验证需求: 5.2, 6.2, 6.3, 6.5, 6.6, 6.7**

### 属性 12: 动作类型支持

*对于任意*支持的动作类型（按键、鼠标点击、延迟、循环、分支），宏编辑器应该能够创建该类型的动作对象

**验证需求: 5.3, 7.2, 7.3, 7.4, 7.8**

### 属性 13: 复合条件构建

*对于任意*使用逻辑运算符（AND、OR、NOT）组合的多个子条件，宏编辑器应该能够正确解析并构建复合条件树

**验证需求: 5.4**

### 属性 14: 脚本语法验证

*对于任意*包含语法错误的宏脚本，验证器应该拒绝该脚本并返回具体的错误信息

**验证需求: 5.6**

### 属性 15: 脚本序列化往返

*对于任意*有效的宏脚本，导出到文件后再导入，应该得到与原始脚本等价的脚本对象（所有字段值相同）

**验证需求: 5.7**

### 属性 16: 条件评估正确性

*对于任意*条件表达式和游戏状态，条件评估器应该根据当前状态返回正确的布尔值（满足条件返回true，否则返回false）

**验证需求: 6.1**

### 属性 17: 逻辑运算符真值表

*对于任意*使用AND、OR、NOT运算符的复合条件，评估结果应该符合布尔逻辑的真值表规则

**验证需求: 6.4**

### 属性 18: 条件评估频率

*对于任意*正常运行的宏引擎，条件评估的频率应该不低于每秒20次

**验证需求: 6.8**

### 属性 19: 条件满足触发动作

*对于任意*启用的宏脚本，当其条件被评估为满足时，宏引擎应该执行该脚本定义的动作序列

**验证需求: 7.1**

### 属性 20: 动作顺序保证

*对于任意*包含多个动作的宏脚本，动作的实际执行顺序应该与脚本中定义的顺序完全一致

**验证需求: 7.5**

### 属性 21: 动作执行延迟

*对于任意*条件满足的宏脚本，从条件满足到开始执行第一个动作的时间应该不超过10毫秒

**验证需求: 7.6**

### 属性 22: 延迟操作精度

*对于任意*指定延迟时间的delay动作，实际延迟时间应该在指定值的±5毫秒误差范围内

**验证需求: 7.4**

### 属性 23: 暂停时停止执行

*对于任意*处于暂停状态的宏引擎，不应该进行任何条件评估或动作执行

**验证需求: 8.3**

### 属性 24: 禁用脚本不执行

*对于任意*被标记为禁用的宏脚本，即使其条件满足，也不应该执行其动作

**验证需求: 8.5**

### 属性 25: 恢复执行延迟

*对于任意*从暂停状态恢复的宏引擎，应该在100毫秒内重新开始条件评估和动作执行

**验证需求: 8.7**

### 属性 26: 训练样本数量验证

*对于任意*技能图标类别，如果样本数量少于20个，训练操作应该被拒绝并返回错误提示

**验证需求: 9.3**

### 属性 27: 模型序列化往返

*对于任意*训练好的检测模型，导出到文件后再导入，应该能够产生相同的检测结果（对于相同的输入图像）

**验证需求: 9.6**

### 属性 28: 动作执行日志

*对于任意*执行的动作，系统应该在日志文件中记录该动作的类型、参数和执行时间戳

**验证需求: 10.3**

### 属性 29: 执行统计准确性

*对于任意*宏脚本，其执行统计数据（总执行次数、成功次数、失败次数、平均执行时间）应该与实际执行历史一致

**验证需求: 10.6**

### 属性 30: GPU加速使用

*对于任意*可用GPU的系统环境，检测模型应该在GPU设备上运行而不是CPU

**验证需求: 11.3**

### 属性 31: 资源释放及时性

*对于任意*终止操作，系统应该在2秒内释放所有占用的资源（内存、文件句柄、线程等）

**验证需求: 11.5**

### 属性 32: 连续失败暂停

*对于任意*屏幕捕获会话，如果连续失败次数达到10次，系统应该自动暂停监控并发出警告

**验证需求: 12.3**

### 属性 33: 错误日志记录

*对于任意*发生的错误，系统应该在日志文件中记录错误类型、详细信息和时间戳

**验证需求: 12.4**

### 属性 34: 脚本错误隔离

*对于任意*宏脚本执行失败，不应该影响其他脚本的正常执行，其他脚本应该继续运行

**验证需求: 12.6**

### 属性 35: 配置持久化往返

*对于任意*用户配置（包括宏脚本、检测设置、捕获区域），保存到文件后再加载，应该得到与原始配置等价的配置对象

**验证需求: 13.1, 13.2, 13.3**

### 属性 36: 配置文件切换

*对于任意*配置文件，切换到该配置文件后，系统应该加载并应用该配置文件中的所有设置

**验证需求: 13.6**

### 属性 37: 输入随机化范围

*对于任意*启用随机化的输入操作，实际延迟应该在配置的基准值±方差范围内，且多次执行应该产生不同的延迟值

**验证需求: 14.1, 14.2**

### 属性 38: 随机化参数可配置

*对于任意*有效的随机化参数（方差范围），设置后应该影响后续所有输入操作的随机化行为

**验证需求: 14.4**

### 属性 39: OpenCV遮罩识别精度

*对于任意*已知CD进度的测试图像，OpenCV遮罩识别算法返回的进度值应该在实际进度的±5%误差范围内

**验证需求: 3.1, 3.3**

### 属性 40: Buff层数OCR准确性

*对于任意*包含清晰数字（1-99）的技能图标区域，OCR识别应该返回正确的Buff层数，准确率不低于90%

**验证需求: 2.6**

### 属性 41: 高亮状态检测一致性

*对于任意*处于高亮状态的技能图标，特殊状态检测器应该能够识别出高亮状态，且连续多帧检测结果应保持一致

**验证需求: 2.6**

### 属性 42: 闪烁状态检测准确性

*对于任意*包含至少5帧历史的图标序列，如果图标亮度呈现周期性波动（标准差>20），闪烁检测应该返回true

**验证需求: 2.6**

### 属性 43: OCR预处理有效性

*对于任意*技能图标区域，经过OCR预处理后的图像应该具有更高的对比度和更清晰的数字边缘，便于OCR识别

**验证需求: 2.6**

### 属性 44: 数字区域提取准确性

*对于任意*包含Buff层数的技能图标，数字区域提取算法应该能够定位到包含数字的区域（右下角或右上角）

**验证需求: 2.6**

### 属性 45: 状态更新完整性

*对于任意*检测到的技能图标，游戏状态管理器应该同时更新技能状态、CD进度、Buff层数和特殊状态四个维度的信息

**验证需求: 4.1, 4.2**

### 属性 46: YOLO26检测性能

*对于任意*输入的游戏画面帧，YOLO26检测器在CPU上的推理时间应该比YOLO11减少至少30%（在相同硬件条件下）

**验证需求: 2.1**

### 属性 47: 多组件协同正确性

*对于任意*游戏画面帧，完整的检测流程（YOLO26定位 -> OpenCV识别CD -> OCR识别层数 -> 特殊状态检测）应该在100ms内完成

**验证需求: 2.1, 3.4**

## 错误处理

### 错误分类

系统错误分为以下几类：

1. **捕获错误**: 窗口未找到、捕获失败、窗口隐藏
2. **检测错误**: 模型加载失败、推理失败、GPU错误
3. **执行错误**: 输入模拟失败、动作执行超时
4. **配置错误**: 文件损坏、格式错误、验证失败
5. **资源错误**: 内存不足、CPU过载、磁盘空间不足
6. **内存读取错误**: 进程访问失败、地址无效、反外挂检测

### 错误处理策略

#### 1. 窗口未找到错误

```python
# 示例：需求 12.1
try:
    window = screen_capture.find_game_window("诛仙世界")
    if window is None:
        raise WindowNotFoundError("游戏窗口未找到")
except WindowNotFoundError as e:
    logger.error(f"窗口查找失败: {e}")
    ui.show_error("无法找到游戏窗口，请确保游戏正在运行")
    # 每5秒重试一次
    schedule_retry(find_game_window, delay=5.0)
```

#### 2. 模型加载失败

```python
# 示例：需求 12.2
try:
    detector.load_model(config.model_path)
except ModelLoadError as e:
    logger.error(f"模型加载失败: {e}")
    ui.show_error("检测模型加载失败，请重新安装模型文件")
    # 不重试，需要用户干预
```

#### 3. 连续捕获失败

```python
# 示例：需求 12.3
consecutive_failures = 0
MAX_FAILURES = 10

def on_capture_failure():
    global consecutive_failures
    consecutive_failures += 1
    if consecutive_failures >= MAX_FAILURES:
        logger.error(f"连续捕获失败{MAX_FAILURES}次，暂停监控")
        macro_engine.pause()
        ui.show_alert("屏幕捕获连续失败，已自动暂停")
        consecutive_failures = 0

def on_capture_success():
    global consecutive_failures
    consecutive_failures = 0
```

#### 4. GPU降级处理

```python
# 示例：需求 12.5
try:
    detector = SkillDetector(model_path, device='cuda')
except GPUError as e:
    logger.warning(f"GPU加速失败: {e}，切换到CPU模式")
    detector = SkillDetector(model_path, device='cpu')
    ui.show_notification("GPU不可用，已切换到CPU处理")
```

#### 5. 脚本执行错误隔离

```python
# 示例：需求 12.6
def execute_all_scripts():
    for script in active_scripts:
        try:
            if should_execute(script):
                execute_script(script)
        except ScriptExecutionError as e:
            logger.error(f"脚本 {script.name} 执行失败: {e}")
            # 继续执行其他脚本，不中断
            continue
```

#### 6. 配置文件损坏

```python
# 示例：需求 13.4
try:
    config = load_config("config.yaml")
except ConfigCorruptedError as e:
    logger.error(f"配置文件损坏: {e}")
    config = get_default_config()
    ui.show_warning("配置文件损坏，已加载默认设置")
    save_config(config)  # 保存默认配置
```

#### 7. 内存读取失败处理

```python
# 可选功能：内存读取CD时间
def read_cooldown_with_fallback(skill_id: str, icon_region: np.ndarray) -> float:
    """
    尝试从内存读取CD，失败时降级到图像识别
    """
    if config.memory_read_enabled:
        try:
            cooldown = memory_reader.read_cooldown_from_memory(skill_id)
            if cooldown is not None:
                return cooldown
        except MemoryAccessError as e:
            logger.warning(f"内存读取失败: {e}，降级到图像识别")
            # 不禁用功能，继续尝试下次读取
        except AntiCheatDetectedError as e:
            logger.error(f"检测到反外挂: {e}，禁用内存读取功能")
            config.memory_read_enabled = False
            ui.show_alert("检测到反外挂系统，已自动禁用内存读取功能")
    
    # 降级到图像识别（主要方案）
    return cooldown_recognizer.estimate_from_mask(icon_region)
```

### 安全性考虑

#### 内存读取功能的风险管理

**风险等级**: 高 - 可能导致游戏账号封禁

**安全措施**:

1. **默认禁用**: 内存读取功能默认关闭，需用户主动启用
2. **明确警告**: 
   - 启用前显示风险警告对话框
   - 说明可能触发反外挂检测
   - 要求用户确认理解风险
   - 提供免责声明
3. **降级机制**: 
   - 检测到反外挂时自动禁用
   - 失败时立即降级到图像识别
   - 不影响核心功能运行
4. **日志记录**: 
   - 记录所有内存访问尝试
   - 记录失败原因和降级事件
5. **用户教育**:
   - 文档中明确说明风险
   - 推荐使用图像识别方案
   - 说明内存读取仅用于需要极高精度的场景

**推荐使用场景**:
- 图像识别方案应作为主要和推荐方案
- 内存读取仅供高级用户在了解风险后使用
- 适用于需要毫秒级精度的竞技场景

### 错误恢复机制

1. **自动重试**: 对于临时性错误（如窗口未找到），使用指数退避重试
2. **降级运行**: 对于非关键功能失败（如GPU），降级到备用方案
3. **错误隔离**: 单个组件失败不影响其他组件
4. **状态保存**: 错误发生前保存当前状态，便于恢复
5. **用户通知**: 所有错误都通过UI和日志通知用户

### 日志记录

所有错误都记录到日志文件，格式如下：

```
[2024-01-15 10:30:45.123] [ERROR] [ScreenCapture] 窗口捕获失败: 窗口句柄无效
[2024-01-15 10:30:45.456] [ERROR] [MacroEngine] 脚本执行失败: script_id=skill_rotation, error=KeyError('skill_1')
[2024-01-15 10:30:50.789] [WARNING] [SkillDetector] GPU初始化失败，切换到CPU模式
```

## 测试策略

### 测试方法论

系统采用**双重测试方法**：单元测试和基于属性的测试（Property-Based Testing, PBT）相结合。

- **单元测试**: 验证特定示例、边缘情况和错误条件
- **属性测试**: 验证跨所有输入的通用属性
- **互补性**: 单元测试捕获具体错误，属性测试验证通用正确性

### 属性测试配置

**测试库选择**: Hypothesis (Python)

**配置要求**:
- 每个属性测试最少运行100次迭代
- 每个测试必须引用设计文档中的属性
- 标签格式: `# Feature: game-skill-monitor, Property {number}: {property_text}`

**示例**:

```python
from hypothesis import given, strategies as st
import hypothesis

# Feature: game-skill-monitor, Property 2: 捕获区域正确性
@given(
    width=st.integers(min_value=100, max_value=1920),
    height=st.integers(min_value=100, max_value=1080)
)
@hypothesis.settings(max_examples=100)
def test_capture_region_correctness(width, height):
    """
    对于任意设置的捕获区域，捕获的图像尺寸应该与指定区域的宽度和高度完全匹配
    """
    region = Region(left=0, top=0, width=width, height=height)
    capture = ScreenCapture()
    capture.set_capture_region(region)
    
    frame = capture.capture_frame()
    
    assert frame.shape[1] == width  # 图像宽度
    assert frame.shape[0] == height  # 图像高度
```

```python
# Feature: game-skill-monitor, Property 7.1: 遮罩识别精度
@given(
    cd_progress=st.floats(min_value=0.0, max_value=1.0)
)
@hypothesis.settings(max_examples=100)
def test_mask_recognition_accuracy(cd_progress):
    """
    对于任意已知CD进度的测试图像，遮罩识别算法返回的进度值应该在实际进度的±5%误差范围内
    """
    # 生成具有指定CD进度的测试图像
    test_image = generate_skill_icon_with_mask(cd_progress)
    
    recognizer = CooldownRecognizer()
    detected_progress = recognizer.estimate_from_mask(test_image)
    
    # 验证误差在±5%范围内
    assert abs(detected_progress - cd_progress) <= 0.05

# Feature: game-skill-monitor, Property 39: OpenCV遮罩识别精度
@given(
    cd_progress=st.floats(min_value=0.0, max_value=1.0)
)
@hypothesis.settings(max_examples=100)
def test_opencv_mask_recognition_accuracy(cd_progress):
    """
    对于任意已知CD进度的测试图像，OpenCV遮罩识别算法返回的进度值应该在实际进度的±5%误差范围内
    """
    # 生成具有指定CD进度的测试图像
    test_image = generate_skill_icon_with_mask(cd_progress)
    
    recognizer = CooldownRecognizer()
    detected_progress = recognizer.estimate_from_mask(test_image)
    
    # 验证误差在±5%范围内
    assert abs(detected_progress - cd_progress) <= 0.05

# Feature: game-skill-monitor, Property 40: Buff层数OCR准确性
@given(
    buff_count=st.integers(min_value=1, max_value=99)
)
@hypothesis.settings(max_examples=100)
def test_buff_count_ocr_accuracy(buff_count):
    """
    对于任意包含清晰数字（1-99）的技能图标区域，OCR识别应该返回正确的Buff层数
    """
    # 生成包含指定Buff层数的测试图像
    test_image = generate_skill_icon_with_buff_count(buff_count)
    
    recognizer = BuffCountRecognizer()
    detected_count = recognizer.recognize_count(test_image)
    
    # 验证识别结果正确
    assert detected_count == buff_count

# Feature: game-skill-monitor, Property 41: 高亮状态检测一致性
@given(
    is_highlighted=st.booleans()
)
@hypothesis.settings(max_examples=100)
def test_highlight_detection_consistency(is_highlighted):
    """
    对于任意处于高亮状态的技能图标，特殊状态检测器应该能够识别出高亮状态
    """
    # 生成高亮或正常状态的测试图像
    test_image = generate_skill_icon_with_highlight(is_highlighted)
    
    detector = SpecialStateDetector()
    detected_highlight = detector.detect_highlight(test_image)
    
    # 验证检测结果与实际状态一致
    assert detected_highlight == is_highlighted

# Feature: game-skill-monitor, Property 42: 闪烁状态检测准确性
@given(
    brightness_values=st.lists(
        st.floats(min_value=50, max_value=200),
        min_size=5,
        max_size=10
    )
)
@hypothesis.settings(max_examples=100)
def test_blink_detection_accuracy(brightness_values):
    """
    对于任意包含至少5帧历史的图标序列，如果图标亮度呈现周期性波动，闪烁检测应该返回true
    """
    # 生成具有指定亮度序列的图标历史
    icon_history = [generate_icon_with_brightness(b) for b in brightness_values]
    
    detector = SpecialStateDetector()
    is_blinking = detector.detect_blink(icon_history)
    
    # 计算亮度标准差
    std_dev = np.std(brightness_values)
    expected_blinking = std_dev > 20
    
    # 验证检测结果
    assert is_blinking == expected_blinking
```

```python
# Feature: game-skill-monitor, Property 15: 脚本序列化往返
@given(script=st.builds(MacroScript, ...))
@hypothesis.settings(max_examples=100)
def test_script_serialization_roundtrip(script):
    """
    对于任意有效的宏脚本，导出到文件后再导入，应该得到与原始脚本等价的脚本对象
    """
    # 导出
    export_path = "/tmp/test_script.json"
    editor.export_script(script.id, export_path)
    
    # 导入
    imported_script = editor.import_script(export_path)
    
    # 验证等价性
    assert imported_script.name == script.name
    assert imported_script.conditions == script.conditions
    assert imported_script.actions == script.actions
    assert imported_script.priority == script.priority
```

```python
# Feature: game-skill-monitor, Property 17: 逻辑运算符真值表
@given(
    cond1=st.booleans(),
    cond2=st.booleans(),
    operator=st.sampled_from([LogicalOperator.AND, LogicalOperator.OR, LogicalOperator.NOT])
)
@hypothesis.settings(max_examples=100)
def test_logical_operator_truth_table(cond1, cond2, operator):
    """
    对于任意使用AND、OR、NOT运算符的复合条件，评估结果应该符合布尔逻辑的真值表规则
    """
    # 构建复合条件
    if operator == LogicalOperator.NOT:
        condition = Condition(type=ConditionType.COMPOSITE, operator=operator, 
                            sub_conditions=[mock_condition(cond1)])
        expected = not cond1
    elif operator == LogicalOperator.AND:
        condition = Condition(type=ConditionType.COMPOSITE, operator=operator,
                            sub_conditions=[mock_condition(cond1), mock_condition(cond2)])
        expected = cond1 and cond2
    else:  # OR
        condition = Condition(type=ConditionType.COMPOSITE, operator=operator,
                            sub_conditions=[mock_condition(cond1), mock_condition(cond2)])
        expected = cond1 or cond2
    
    evaluator = ConditionEvaluator()
    result = evaluator.evaluate(condition, mock_game_state())
    
    assert result == expected
```

### 单元测试策略

**测试框架**: pytest

**覆盖范围**:

1. **特定示例测试**
   - 窗口最小化时暂停捕获（需求 1.2）
   - 窗口未找到时显示错误（需求 12.1）
   - 模型加载失败时提示重装（需求 12.2）
   - GPU失败时降级到CPU（需求 12.5）
   - 配置文件损坏时加载默认值（需求 13.4）
   - Buff层数OCR识别（新功能）
   - 高亮状态检测（新功能）
   - 闪烁状态检测（新功能）
   - YOLO26性能验证（新功能）
   - YOLO26双头架构切换（新功能）

2. **边缘情况测试**
   - 技能图标部分遮挡（需求 2.5）
   - OCR失败时返回None（新功能）
   - 无Buff层数的技能图标（新功能）
   - 空的宏脚本列表
   - 极小/极大的捕获区域
   - 特殊字符的技能名称
   - 低对比度的Buff数字（新功能）

3. **集成测试**
   - 完整的检测流程：捕获 -> YOLO26检测 -> OpenCV识别CD -> OCR识别层数 -> 特殊状态检测 -> 状态更新
   - 完整的宏执行流程：条件评估 -> 动作执行 -> 日志记录
   - 配置加载 -> 应用 -> 保存流程
   - 多组件协同工作测试（新功能）
   - YOLO26双头架构切换测试（新功能）

4. **性能测试**
   - 帧率基准测试（需求 1.1）
   - YOLO26检测延迟基准测试（需求 2.1）
   - YOLO26 CPU性能提升验证（相比YOLO11提升43%）
   - YOLO26 NMS-Free推理性能测试
   - OpenCV遮罩识别性能测试（新功能）
   - OCR识别性能测试（新功能）
   - 条件评估频率测试（需求 6.8）
   - 资源占用监控（需求 11.1, 11.2）
   - 完整流程端到端延迟测试（新功能）

**示例单元测试**:

```python
def test_pause_on_window_minimized():
    """需求 1.2: 窗口最小化时暂停捕获"""
    capture = ScreenCapture()
    capture.start_capture()
    
    # 模拟窗口最小化
    mock_window_minimized()
    
    # 验证捕获已暂停
    assert capture.is_paused() == True
    assert capture.get_frame_count() == 0  # 暂停期间不捕获

def test_window_not_found_error():
    """需求 12.1: 窗口未找到时显示错误并重试"""
    capture = ScreenCapture()
    
    with pytest.raises(WindowNotFoundError):
        capture.find_game_window("不存在的窗口")
    
    # 验证错误消息
    assert "游戏窗口未找到" in get_last_error_message()
    
    # 验证重试调度
    assert get_retry_delay() == 5.0

def test_partially_obscured_detection():
    """需求 2.5: 部分遮挡的技能图标仍能检测"""
    detector = SkillDetector("models/skills.pt")
    
    # 加载60%可见的技能图标图像
    frame = load_test_image("skill_60_percent_visible.png")
    
    detections = detector.detect_skills(frame)
    
    # 应该能检测到
    assert len(detections) > 0
    assert detections[0].skill_id == "expected_skill"

def test_mask_coverage_detection():
    """需求 3.1: 时钟式遮罩覆盖百分比识别（OpenCV实现）"""
    recognizer = CooldownRecognizer()
    
    # 测试不同CD进度的图标
    test_cases = [
        ("skill_cd_0.png", 0.0),    # 无遮罩，技能就绪
        ("skill_cd_25.png", 0.25),  # 25%遮罩
        ("skill_cd_50.png", 0.50),  # 50%遮罩
        ("skill_cd_75.png", 0.75),  # 75%遮罩
        ("skill_cd_100.png", 1.0),  # 完全遮罩
    ]
    
    for image_path, expected_progress in test_cases:
        icon_region = load_test_image(image_path)
        progress = recognizer.estimate_from_mask(icon_region)
        
        # 允许±5%误差
        assert abs(progress - expected_progress) < 0.05

def test_buff_count_recognition():
    """新功能: Buff层数OCR识别"""
    recognizer = BuffCountRecognizer(ocr_engine='paddleocr')
    
    # 测试不同层数的识别
    test_cases = [
        ("skill_buff_1.png", 1),
        ("skill_buff_5.png", 5),
        ("skill_buff_10.png", 10),
        ("skill_buff_99.png", 99),
    ]
    
    for image_path, expected_count in test_cases:
        icon_region = load_test_image(image_path)
        count = recognizer.recognize_count(icon_region)
        
        assert count == expected_count

def test_buff_count_no_number():
    """新功能: 无Buff层数时返回None"""
    recognizer = BuffCountRecognizer()
    
    # 加载没有Buff层数的技能图标
    icon_region = load_test_image("skill_no_buff.png")
    count = recognizer.recognize_count(icon_region)
    
    assert count is None

def test_highlight_detection():
    """新功能: 高亮状态检测"""
    detector = SpecialStateDetector()
    
    # 测试高亮图标
    highlighted_icon = load_test_image("skill_highlighted.png")
    is_highlighted = detector.detect_highlight(highlighted_icon)
    assert is_highlighted == True
    
    # 测试正常图标
    normal_icon = load_test_image("skill_normal.png")
    is_highlighted = detector.detect_highlight(normal_icon)
    assert is_highlighted == False

def test_blink_detection():
    """新功能: 闪烁状态检测"""
    detector = SpecialStateDetector()
    
    # 加载闪烁序列（亮度交替变化）
    blinking_sequence = [
        load_test_image(f"skill_blink_frame_{i}.png") 
        for i in range(5)
    ]
    
    is_blinking = detector.detect_blink(blinking_sequence)
    assert is_blinking == True
    
    # 加载静态序列（亮度不变）
    static_sequence = [
        load_test_image("skill_static.png") 
        for _ in range(5)
    ]
    
    is_blinking = detector.detect_blink(static_sequence)
    assert is_blinking == False

def test_ocr_preprocessing():
    """新功能: OCR预处理提高对比度"""
    recognizer = BuffCountRecognizer()
    
    # 加载低对比度的数字图像
    low_contrast = load_test_image("buff_number_low_contrast.png")
    
    # 预处理
    processed = recognizer.preprocess_for_ocr(low_contrast)
    
    # 验证预处理后对比度提高
    original_contrast = np.std(cv2.cvtColor(low_contrast, cv2.COLOR_BGR2GRAY))
    processed_contrast = np.std(processed)
    
    assert processed_contrast > original_contrast

def test_yolo26_performance():
    """新功能: YOLO26性能提升验证"""
    # 加载YOLO26模型（One-to-One头，NMS-Free）
    detector_v26 = SkillDetector("models/skills_yolo26.pt", use_one_to_many=False)
    
    # 加载测试图像
    test_frame = load_test_image("game_frame.png")
    
    # 测量推理时间
    import time
    start = time.time()
    detections = detector_v26.detect_skills(test_frame)
    inference_time = time.time() - start
    
    # 验证推理时间在50ms内（NMS-Free应该更快）
    assert inference_time < 0.05
    
    # 验证检测结果
    assert len(detections) > 0

def test_yolo26_cpu_performance():
    """新功能: YOLO26 CPU性能提升验证"""
    # 强制使用CPU
    detector_v26 = SkillDetector("models/skills_yolo26.pt", device='cpu')
    
    # 加载测试图像
    test_frame = load_test_image("game_frame.png")
    
    # 测量CPU推理时间
    import time
    start = time.time()
    detections = detector_v26.detect_skills(test_frame)
    cpu_inference_time = time.time() - start
    
    # YOLO26在CPU上应该有显著性能提升（相比YOLO11提升43%）
    # 验证推理时间合理
    assert cpu_inference_time < 0.1  # CPU模式下100ms内完成
    assert len(detections) > 0

def test_yolo26_dual_head():
    """新功能: YOLO26双头架构切换"""
    detector = SkillDetector("models/skills_yolo26.pt")
    test_frame = load_test_image("game_frame.png")
    
    # 测试One-to-One头（默认，NMS-Free）
    detector.set_detection_head(use_one_to_many=False)
    detections_o2o = detector.detect_skills(test_frame)
    assert len(detections_o2o) > 0
    assert len(detections_o2o) <= 300  # One-to-One头最多300个检测
    
    # 测试One-to-Many头（需要NMS）
    detector.set_detection_head(use_one_to_many=True)
    detections_o2m = detector.detect_skills(test_frame)
    assert len(detections_o2m) > 0
    
    # 两种头都应该能检测到技能图标
    assert len(detections_o2o) > 0 and len(detections_o2m) > 0

def test_multi_component_pipeline():
    """新功能: 多组件协同工作"""
    # 初始化所有组件（使用YOLO26）
    detector = SkillDetector("models/skills_yolo26.pt")
    cd_recognizer = CooldownRecognizer()
    buff_recognizer = BuffCountRecognizer()
    state_detector = SpecialStateDetector()
    
    # 加载测试图像
    frame = load_test_image("game_frame_full.png")
    
    # 完整流程
    import time
    start = time.time()
    
    # 1. YOLO26检测（NMS-Free，更快）
    detections = detector.detect_skills(frame)
    
    # 2. 对每个检测到的技能进行后续处理
    for det in detections:
        icon_region = extract_region(frame, det.bbox)
        
        # CD识别
        cd_progress = cd_recognizer.estimate_from_mask(icon_region)
        
        # Buff层数识别
        buff_count = buff_recognizer.recognize_count(icon_region)
        
        # 特殊状态检测
        special_state = state_detector.detect_highlight(icon_region)
    
    total_time = time.time() - start
    
    # 验证总时间在100ms内（YOLO26的NMS-Free架构应该更快）
    assert total_time < 0.1

def test_memory_read_fallback():
    """可选功能：内存读取失败时降级到图像识别"""
    recognizer = CooldownRecognizer()
    icon_region = load_test_image("skill_cd_50.png")
    
    # 模拟内存读取失败
    with mock.patch.object(recognizer, 'read_cooldown_from_memory', 
                          side_effect=MemoryAccessError("进程访问被拒绝")):
        progress = recognizer.estimate_from_mask(icon_region)
        
        # 应该降级到图像识别，仍能返回结果
        assert 0.0 <= progress <= 1.0
        assert abs(progress - 0.5) < 0.1  # 50% CD
```

### 测试数据生成

**Hypothesis策略定义**:

```python
# 区域生成器
regions = st.builds(
    Region,
    left=st.integers(min_value=0, max_value=1920),
    top=st.integers(min_value=0, max_value=1080),
    width=st.integers(min_value=50, max_value=500),
    height=st.integers(min_value=50, max_value=500)
)

# 技能状态生成器
skill_states = st.sampled_from([SkillState.READY, SkillState.COOLDOWN, 
                                SkillState.UNAVAILABLE, SkillState.UNKNOWN])

# 宏脚本生成器
macro_scripts = st.builds(
    MacroScript,
    id=st.uuids().map(str),
    name=st.text(min_size=1, max_size=50),
    enabled=st.booleans(),
    priority=st.integers(min_value=0, max_value=10),
    conditions=conditions_strategy,
    actions=st.lists(actions_strategy, min_size=1, max_size=10),
    cooldown_ms=st.integers(min_value=0, max_value=5000)
)
```

### 测试覆盖率目标

- **代码覆盖率**: 最低80%
- **分支覆盖率**: 最低70%
- **属性测试覆盖**: 所有47个正确性属性
- **单元测试覆盖**: 所有边缘情况和错误处理路径
- **新组件覆盖**: OpenCV遮罩识别、OCR识别、特殊状态检测

### 持续集成

- 每次提交自动运行所有测试
- 性能测试每日运行
- 测试失败阻止合并
- 覆盖率报告自动生成

