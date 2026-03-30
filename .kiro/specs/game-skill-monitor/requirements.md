# 需求文档

## 介绍

游戏宏工具是一个智能游戏辅助软件，结合AI图像识别技术和宏脚本引擎，用于实时监测诛仙世界游戏客户端的画面，识别技能图标状态和冷却时间（CD），并根据用户定义的宏规则自动执行技能释放操作。该工具类似于传统的取色宏软件，但使用现代AI技术替代传统的像素识别方法。

## 术语表

- **Game_Client**: 诛仙世界游戏客户端程序
- **Macro_System**: 游戏宏工具系统（本软件）
- **Skill_Icon**: 游戏界面中显示的技能图标
- **Cooldown_Timer**: 技能冷却时间倒计时
- **Screen_Capture**: 屏幕截图模块
- **Detection_Model**: 基于 AI 的图像识别模型
- **Skill_State**: 技能状态（可用、冷却中、不可用）
- **Macro_Script**: 用户定义的宏脚本，包含条件和动作
- **Macro_Engine**: 宏脚本执行引擎
- **Condition**: 宏脚本中的条件判断（如技能可用、CD时间、血量等）
- **Action**: 宏脚本中的动作（如按键、鼠标点击、延迟等）
- **Macro_Editor**: 宏脚本编辑器
- **Game_State**: 游戏状态信息（技能状态、角色状态等）
- **Input_Simulator**: 输入模拟器，用于执行键盘鼠标操作

## 需求

### 需求 1: 屏幕捕获

**用户故事:** 作为玩家，我希望系统能够捕获游戏画面，以便进行技能状态分析和宏条件判断。

#### 验收标准

1. THE Screen_Capture SHALL capture the Game_Client window at a minimum rate of 20 frames per second
2. WHEN the Game_Client window is minimized or hidden, THE Screen_Capture SHALL pause capture operations
3. THE Screen_Capture SHALL capture only the game window region, not the entire screen
4. THE Screen_Capture SHALL complete each capture operation within 30ms
5. THE Screen_Capture SHALL support capturing specific regions of interest for performance optimization

### 需求 2: AI图像识别

**用户故事:** 作为玩家，我希望系统能够使用AI识别技能图标的位置和状态，以便准确判断技能可用性。

#### 验收标准

1. WHEN a captured frame is provided, THE Detection_Model SHALL identify all visible Skill_Icons within 50ms
2. THE Detection_Model SHALL report the bounding box coordinates for each detected Skill_Icon
3. THE Detection_Model SHALL classify each Skill_Icon into one of the Skill_State categories
4. THE Detection_Model SHALL achieve a minimum detection accuracy of 95% for trained skill icons
5. WHERE a Skill_Icon is partially obscured, THE Detection_Model SHALL still detect it if at least 60% is visible
6. THE Detection_Model SHALL support detecting custom game UI elements beyond skill icons

### 需求 3: 冷却时间识别

**用户故事:** 作为玩家，我希望系统能够识别技能的剩余冷却时间，以便规划技能使用顺序。

#### 验收标准

1. WHEN a Skill_Icon is in cooldown state, THE Detection_Model SHALL extract the Cooldown_Timer value
2. THE Detection_Model SHALL recognize numeric characters displayed on the Cooldown_Timer with 90% accuracy
3. IF the Cooldown_Timer cannot be read, THEN THE Monitor_System SHALL estimate remaining time based on the cooldown overlay percentage
4. THE Monitor_System SHALL update Cooldown_Timer values at least 10 times per second

### 需求 4: 游戏状态管理

**用户故事:** 作为玩家，我希望系统能够维护完整的游戏状态信息，以便宏脚本可以基于这些信息做出决策。

#### 验收标准

1. THE Macro_System SHALL maintain a real-time Game_State containing all detected skill states
2. THE Game_State SHALL include Cooldown_Timer values for all skills in cooldown
3. THE Game_State SHALL update at least 10 times per second
4. THE Macro_System SHALL expose Game_State to Macro_Scripts for condition evaluation
5. THE Game_State SHALL persist skill state history for the last 10 seconds for advanced macro logic

### 需求 5: 宏脚本编辑器

**用户故事:** 作为玩家，我希望能够通过可视化编辑器创建和编辑宏脚本，以便定义自动化的技能释放逻辑。

#### 验收标准

1. THE Macro_Editor SHALL provide a graphical interface for creating Macro_Scripts
2. THE Macro_Editor SHALL support defining Conditions based on Skill_State, Cooldown_Timer, and custom game elements
3. THE Macro_Editor SHALL support defining Actions including key press, mouse click, and delay operations
4. THE Macro_Editor SHALL allow users to combine multiple Conditions using logical operators (AND, OR, NOT)
5. THE Macro_Editor SHALL provide a text-based scripting mode for advanced users
6. THE Macro_Editor SHALL validate Macro_Scripts for syntax errors before saving
7. THE Macro_System SHALL support importing and exporting Macro_Scripts as files

### 需求 6: 宏条件系统

**用户故事:** 作为玩家，我希望能够定义复杂的条件判断，以便精确控制技能释放时机。

#### 验收标准

1. THE Macro_Engine SHALL evaluate Conditions based on current Game_State
2. THE Macro_Engine SHALL support skill availability conditions (skill is ready, skill is on cooldown)
3. THE Macro_Engine SHALL support cooldown time conditions (CD less than X seconds, CD greater than X seconds)
4. THE Macro_Engine SHALL support composite conditions using AND, OR, NOT operators
5. THE Macro_Engine SHALL support time-based conditions (every X seconds, after X seconds)
6. THE Macro_Engine SHALL support sequence conditions (skill A used, then skill B ready)
7. WHERE custom game elements are detected, THE Macro_Engine SHALL support conditions based on their states
8. THE Macro_Engine SHALL evaluate all active Conditions at least 20 times per second

### 需求 7: 宏动作执行

**用户故事:** 作为玩家，我希望系统能够自动执行宏定义的动作，以便实现自动化技能释放。

#### 验收标准

1. WHEN a Macro_Script's Conditions are satisfied, THE Macro_Engine SHALL execute the defined Actions
2. THE Input_Simulator SHALL support keyboard key press and release operations
3. THE Input_Simulator SHALL support mouse click operations at specified coordinates
4. THE Input_Simulator SHALL support delay operations with millisecond precision
5. THE Macro_Engine SHALL execute Actions in the defined sequence order
6. THE Macro_Engine SHALL complete Action execution within 10ms of condition satisfaction
7. THE Input_Simulator SHALL send input events to the Game_Client window only
8. THE Macro_Engine SHALL support action loops and conditional branching within scripts

### 需求 8: 宏执行控制

**用户故事:** 作为玩家，我希望能够控制宏的启动、暂停和停止，以便在需要时接管手动操作。

#### 验收标准

1. THE Macro_System SHALL provide controls to start, pause, and stop macro execution
2. THE Macro_System SHALL support global hotkeys for toggling macro execution
3. WHEN macro execution is paused, THE Macro_Engine SHALL stop evaluating Conditions and executing Actions
4. THE Macro_System SHALL display the current execution status (running, paused, stopped)
5. THE Macro_System SHALL allow users to enable or disable individual Macro_Scripts
6. WHEN the Game_Client loses focus, THE Macro_System SHALL automatically pause macro execution
7. THE Macro_System SHALL resume macro execution within 100ms when unpaused

### 需求 9: 模型训练和配置

**用户故事:** 作为玩家，我希望能够训练系统识别新的技能图标和游戏元素，以便适应不同职业和技能配置。

#### 验收标准

1. THE Macro_System SHALL provide a training mode for capturing Skill_Icon samples
2. WHEN in training mode, THE Macro_System SHALL allow users to label captured Skill_Icons and game elements
3. THE Macro_System SHALL require a minimum of 20 samples per Skill_Icon for training
4. THE Macro_System SHALL retrain the Detection_Model using the new samples
5. THE Macro_System SHALL validate the Detection_Model accuracy after training and report results to the user
6. THE Macro_System SHALL support exporting and importing trained models for sharing

### 需求 10: 宏脚本调试

**用户故事:** 作为玩家，我希望能够调试宏脚本，以便发现和修复逻辑错误。

#### 验收标准

1. THE Macro_Editor SHALL provide a debug mode for testing Macro_Scripts
2. WHEN in debug mode, THE Macro_System SHALL display real-time Condition evaluation results
3. THE Macro_System SHALL log all Action executions with timestamps
4. THE Macro_Editor SHALL support step-by-step execution of Macro_Scripts
5. THE Macro_System SHALL highlight which Conditions are currently satisfied
6. THE Macro_System SHALL display execution statistics (actions per minute, success rate)

### 需求 11: 性能和资源管理

**用户故事:** 作为玩家，我希望宏工具不影响游戏性能，以便流畅游戏。

#### 验收标准

1. THE Macro_System SHALL consume no more than 15% of CPU resources during normal operation
2. THE Macro_System SHALL consume no more than 500MB of RAM during normal operation
3. WHERE a GPU is available, THE Detection_Model SHALL utilize GPU acceleration
4. WHEN system resources are constrained, THE Macro_System SHALL reduce capture frame rate to maintain game performance
5. THE Macro_System SHALL release all resources within 2 seconds when terminated
6. THE Macro_Engine SHALL execute all active Macro_Scripts without introducing input lag to the Game_Client

### 需求 12: 错误处理

**用户故事:** 作为玩家，我希望系统能够处理异常情况，以便持续稳定运行。

#### 验收标准

1. IF the Game_Client window cannot be found, THEN THE Macro_System SHALL display a clear error message and retry every 5 seconds
2. IF the Detection_Model fails to load, THEN THE Macro_System SHALL log the error and prompt the user to reinstall model files
3. WHEN capture operations fail consecutively for 10 times, THE Macro_System SHALL pause monitoring and alert the user
4. THE Macro_System SHALL log all errors to a log file with timestamps and error details
5. IF GPU acceleration fails, THEN THE Macro_System SHALL fall back to CPU processing and notify the user
6. IF a Macro_Script execution fails, THEN THE Macro_System SHALL log the error and continue executing other scripts

### 需求 13: 配置持久化

**用户故事:** 作为玩家，我希望系统能够保存我的配置和宏脚本，以便下次启动时自动加载。

#### 验收标准

1. THE Macro_System SHALL save user configuration to a local configuration file
2. WHEN the Macro_System starts, THE Macro_System SHALL load the saved configuration
3. THE Macro_System SHALL save all Macro_Scripts, skill detection settings, and capture region settings
4. IF the configuration file is corrupted, THEN THE Macro_System SHALL load default settings and notify the user
5. THE Macro_System SHALL save configuration changes within 1 second of user modification
6. THE Macro_System SHALL support multiple configuration profiles for different game scenarios

### 需求 14: 安全和防检测

**用户故事:** 作为玩家，我希望宏工具能够安全运行，以便避免被游戏反外挂系统误判。

#### 验收标准

1. THE Input_Simulator SHALL introduce random micro-delays between actions to simulate human behavior
2. THE Input_Simulator SHALL vary keystroke timing within a configurable range
3. THE Macro_System SHALL provide a disclaimer about game terms of service compliance
4. THE Macro_System SHALL allow users to configure action randomization parameters
5. THE Macro_System SHALL not inject code into the Game_Client process
6. THE Macro_System SHALL operate entirely through standard operating system input APIs
