# Bug修复总结

## 问题1: 启动画面QPaintDevice错误
**错误**: `QPaintDevice: Cannot destroy paint device that is being painted`

**原因**: 启动画面在绘制过程中被销毁

**修复**:
1. 修改 `src/ui/splash_screen.py` 的 `_draw_content()` 方法，确保QPainter正确结束
2. 修改 `main.py` 的 `run_gui_mode()` 函数，在创建主窗口后再关闭启动画面

## 问题2: BuffCountRecognizer初始化参数错误
**错误**: `BuffCountRecognizer.__init__() got an unexpected keyword argument 'engine'`

**原因**: 参数名称错误，应该是 `ocr_engine` 而不是 `engine`

**修复**: 修改 `main.py` 第156行，将 `engine="paddleocr"` 改为 `ocr_engine="paddleocr"`

## 问题3: SettingsDialog配置属性不匹配
**错误**: `'Config' object has no attribute 'window_title'`

**原因**: SettingsDialog使用的属性名与Config模型不一致

**修复**: 修改 `src/ui/settings_dialog.py` 的 `_load_config()` 和 `_save_config()` 方法

### 属性映射表:

| SettingsDialog旧属性 | Config模型正确属性 |
|---------------------|-------------------|
| window_title | game_window_title |
| capture_region_x | capture_region.left |
| capture_region_y | capture_region.top |
| confidence_threshold | detection_confidence |
| cd_mask_threshold | mask_threshold |
| enable_special_state_detection | special_state_enabled |
| macro_eval_frequency | evaluation_rate_hz |
| enable_input_randomization | randomization_enabled |
| input_delay_variance_ms | delay_variance_ms |
| cpu_limit_percent | max_cpu_percent |
| memory_limit_mb | max_memory_mb |
| hotkey_toggle | toggle_hotkey |
| hotkey_pause | pause_hotkey |

## 问题4: Region模型参数错误
**错误**: `Region.__init__() got an unexpected keyword argument 'x'`

**原因**: Region模型使用 `left/top` 而不是 `x/y`

**修复**: 修改 `src/ui/settings_dialog.py`，使用正确的参数名:
- `x` → `left`
- `y` → `top`

## 问题5: 类型转换错误
**错误**: `setValue(self, val: int): argument 1 has unexpected type 'float'`

**原因**: QSpinBox.setValue() 需要int类型，但Config中的值是float

**修复**: 在 `_load_config()` 中添加类型转换:
```python
self.cpu_limit_spinbox.setValue(int(self.config.max_cpu_percent))
self.memory_limit_spinbox.setValue(int(self.config.max_memory_mb))
```

## 测试结果

✅ 所有导入测试通过 (8/8)
✅ 基础组件测试通过 (5/5)
✅ 系统健康检查通过
✅ SettingsDialog单元测试通过
✅ 应用程序成功启动
✅ 主窗口正常显示
✅ 设置对话框正常打开

## 相关文件

- `src/ui/splash_screen.py` - 启动画面修复
- `main.py` - 初始化流程修复
- `src/ui/settings_dialog.py` - 配置属性映射修复
- `src/detection/skill_detector.py` - 模型自动下载支持
- `test_settings_dialog.py` - 新增单元测试

## 下一步

系统已经可以正常运行，可以继续：
1. 测试各个功能模块
2. 完成剩余任务（29.2-29.4, 30, 31）
3. 进行集成测试
4. 优化性能和用户体验
