#!/usr/bin/env python3
"""后端核心功能完整性测试 - 端到端集成测试"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import time
import numpy as np
from src.detection import CooldownRecognizer, SpecialStateDetector
from src.state import GameStateManager
from src.macro import ConditionEvaluator, ActionExecutor, MacroEngine
from src.input import InputSimulator
from src.models import (
    SkillState, MacroScript, Condition, Action,
    ConditionType, ActionType, LogicalOperator
)


class TestBackendSystem:
    """后端核心功能完整性测试"""
    
    def test_end_to_end_workflow(self):
        """测试端到端工作流程"""
        print("\n测试端到端工作流程...")
        print("  场景：检测到技能就绪 -> 评估条件 -> 执行动作")
        
        # 1. 初始化所有后端组件
        game_state = GameStateManager()
        input_simulator = InputSimulator()
        condition_evaluator = ConditionEvaluator(game_state)
        action_executor = ActionExecutor(input_simulator)
        macro_engine = MacroEngine(
            condition_evaluator=condition_evaluator,
            action_executor=action_executor,
            game_state_manager=game_state
        )
        
        print("  ✓ 所有后端组件初始化成功")
        
        # 2. 创建宏脚本：当 skill_1 就绪时，执行延迟动作
        script = MacroScript(
            id="test_workflow",
            name="端到端测试脚本",
            enabled=True,
            priority=1,
            conditions=Condition(
                type=ConditionType.SKILL_READY,
                skill_id="skill_1"
            ),
            actions=[
                Action(type=ActionType.DELAY, parameters={"milliseconds": 50})
            ]
        )
        
        macro_engine.load_script(script)
        print("  ✓ 宏脚本加载成功")
        
        # 3. 模拟检测流程：更新技能状态
        game_state.update_skill_state("skill_1", SkillState.READY)
        print("  ✓ 技能状态更新为 READY")
        
        # 4. 启动宏引擎
        macro_engine.start()
        time.sleep(0.3)  # 等待执行
        macro_engine.stop()
        
        # 5. 验证执行结果
        stats = macro_engine.get_execution_stats()
        script_stats = stats["test_workflow"]
        
        assert script_stats.total_executions > 0
        print(f"  ✓ 脚本执行次数: {script_stats.total_executions}")
        print(f"  ✓ 成功执行次数: {script_stats.successful_executions}")
        print("✓ 端到端工作流程验证成功")
        
        return True
    
    def test_detection_to_action_pipeline(self):
        """测试检测到动作的完整流程"""
        print("\n测试检测到动作的完整流程...")
        
        # 初始化组件
        cd_recognizer = CooldownRecognizer()
        special_detector = SpecialStateDetector()
        game_state = GameStateManager()
        
        # 模拟检测流程
        test_icon = np.zeros((50, 50, 3), dtype=np.uint8)
        
        # 1. CD识别
        cd_coverage = cd_recognizer.detect_mask_coverage(test_icon)
        is_ready = cd_recognizer.is_skill_ready(test_icon)
        print(f"  ✓ CD识别: 覆盖率={cd_coverage:.2%}, 就绪={is_ready}")
        
        # 2. 特殊状态检测
        special_state = special_detector.get_special_state(test_icon, "skill_1")
        print(f"  ✓ 特殊状态检测: {special_state}")
        
        # 3. 更新游戏状态
        game_state.update_skill_state(
            skill_id="skill_1",
            state=SkillState.READY if is_ready else SkillState.COOLDOWN,
            cooldown_progress=cd_coverage,
            special_state=special_state
        )
        print("  ✓ 游戏状态更新成功")
        
        # 4. 验证状态
        state = game_state.get_skill_state("skill_1")
        assert state is not None
        print(f"  ✓ 状态验证: {state}")
        
        print("✓ 检测到动作流程验证成功")
        
        return True
    
    def test_multi_script_coordination(self):
        """测试多脚本协调"""
        print("\n测试多脚本协调...")
        
        game_state = GameStateManager()
        input_simulator = InputSimulator()
        condition_evaluator = ConditionEvaluator(game_state)
        action_executor = ActionExecutor(input_simulator)
        macro_engine = MacroEngine(
            condition_evaluator=condition_evaluator,
            action_executor=action_executor,
            game_state_manager=game_state
        )
        
        # 创建多个脚本
        scripts = [
            MacroScript(
                id=f"script_{i}",
                name=f"测试脚本{i}",
                enabled=True,
                priority=i,
                conditions=Condition(
                    type=ConditionType.SKILL_READY,
                    skill_id=f"skill_{i}"
                ),
                actions=[
                    Action(type=ActionType.DELAY, parameters={"milliseconds": 10})
                ]
            )
            for i in range(3)
        ]
        
        for script in scripts:
            macro_engine.load_script(script)
        
        print(f"  ✓ 加载了 {len(scripts)} 个脚本")
        
        # 设置所有技能为就绪
        for i in range(3):
            game_state.update_skill_state(f"skill_{i}", SkillState.READY)
        
        # 启动引擎
        macro_engine.start()
        time.sleep(0.2)
        macro_engine.stop()
        
        # 验证所有脚本都执行了
        stats = macro_engine.get_execution_stats()
        for i in range(3):
            script_stats = stats[f"script_{i}"]
            assert script_stats.total_executions > 0
            print(f"  ✓ script_{i} 执行次数: {script_stats.total_executions}")
        
        print("✓ 多脚本协调验证成功")
        
        return True
    
    def test_complex_condition_workflow(self):
        """测试复杂条件工作流"""
        print("\n测试复杂条件工作流...")
        
        game_state = GameStateManager()
        input_simulator = InputSimulator()
        condition_evaluator = ConditionEvaluator(game_state)
        action_executor = ActionExecutor(input_simulator)
        macro_engine = MacroEngine(
            condition_evaluator=condition_evaluator,
            action_executor=action_executor,
            game_state_manager=game_state
        )
        
        # 创建复杂条件脚本：skill_1 就绪 AND skill_2 CD < 0.5
        script = MacroScript(
            id="complex_condition",
            name="复杂条件脚本",
            enabled=True,
            priority=1,
            conditions=Condition(
                type=ConditionType.COMPOSITE,
                operator=LogicalOperator.AND,
                sub_conditions=[
                    Condition(type=ConditionType.SKILL_READY, skill_id="skill_1"),
                    Condition(type=ConditionType.CD_LESS_THAN, skill_id="skill_2", value=0.5)
                ]
            ),
            actions=[
                Action(type=ActionType.DELAY, parameters={"milliseconds": 20})
            ]
        )
        
        macro_engine.load_script(script)
        print("  ✓ 复杂条件脚本加载成功")
        
        # 设置状态：skill_1 就绪，skill_2 CD=0.3
        game_state.update_skill_state("skill_1", SkillState.READY)
        game_state.update_skill_state("skill_2", SkillState.COOLDOWN, cooldown_progress=0.3)
        print("  ✓ 技能状态设置: skill_1=READY, skill_2=CD(0.3)")
        
        # 启动引擎
        macro_engine.start()
        time.sleep(0.2)
        macro_engine.stop()
        
        # 验证执行
        stats = macro_engine.get_execution_stats()
        script_stats = stats["complex_condition"]
        
        assert script_stats.total_executions > 0
        print(f"  ✓ 复杂条件满足，脚本执行次数: {script_stats.total_executions}")
        print("✓ 复杂条件工作流验证成功")
        
        return True
    
    def test_state_change_detection(self):
        """测试状态变化检测"""
        print("\n测试状态变化检测...")
        
        game_state = GameStateManager()
        
        # 添加状态变化监听器
        state_changes = []
        
        def on_state_change(skill_id, old_value, new_value):
            state_changes.append((skill_id, old_value, new_value))
        
        game_state.add_listener("state_changed", on_state_change)
        print("  ✓ 状态变化监听器添加成功")
        
        # 触发状态变化
        game_state.update_skill_state("skill_1", SkillState.READY)
        game_state.update_skill_state("skill_1", SkillState.COOLDOWN)
        game_state.update_skill_state("skill_1", SkillState.READY)
        
        # 验证监听器被触发
        assert len(state_changes) >= 2
        print(f"  ✓ 检测到 {len(state_changes)} 次状态变化")
        
        for skill_id, old_val, new_val in state_changes:
            print(f"    - {skill_id}: {old_val} -> {new_val}")
        
        print("✓ 状态变化检测验证成功")
        
        return True
    
    def test_performance_under_load(self):
        """测试负载下的性能"""
        print("\n测试负载下的性能...")
        
        game_state = GameStateManager()
        input_simulator = InputSimulator()
        condition_evaluator = ConditionEvaluator(game_state)
        action_executor = ActionExecutor(input_simulator)
        macro_engine = MacroEngine(
            condition_evaluator=condition_evaluator,
            action_executor=action_executor,
            game_state_manager=game_state
        )
        
        # 创建10个脚本
        num_scripts = 10
        for i in range(num_scripts):
            script = MacroScript(
                id=f"perf_script_{i}",
                name=f"性能测试脚本{i}",
                enabled=True,
                priority=i,
                conditions=Condition(
                    type=ConditionType.SKILL_READY,
                    skill_id=f"skill_{i % 3}"  # 3个技能轮流
                ),
                actions=[
                    Action(type=ActionType.DELAY, parameters={"milliseconds": 5})
                ]
            )
            macro_engine.load_script(script)
        
        print(f"  ✓ 加载了 {num_scripts} 个脚本")
        
        # 设置技能状态
        for i in range(3):
            game_state.update_skill_state(f"skill_{i}", SkillState.READY)
        
        # 测试性能
        start_time = time.time()
        macro_engine.start()
        time.sleep(0.5)
        macro_engine.stop()
        elapsed = time.time() - start_time
        
        # 统计执行次数
        stats = macro_engine.get_execution_stats()
        total_executions = sum(
            stats[f"perf_script_{i}"].total_executions
            for i in range(num_scripts)
        )
        
        print(f"  ✓ 总执行次数: {total_executions}")
        print(f"  ✓ 测试时间: {elapsed:.2f}s")
        print(f"  ✓ 平均执行频率: {total_executions/elapsed:.1f} 次/秒")
        
        assert total_executions > 0
        print("✓ 负载性能测试通过")
        
        return True
    
    def test_error_recovery(self):
        """测试错误恢复"""
        print("\n测试错误恢复...")
        
        game_state = GameStateManager()
        
        # 测试不存在的技能查询
        state = game_state.get_skill_state("non_existent")
        assert state is None
        print("  ✓ 不存在的技能查询返回 None")
        
        # 测试空状态更新
        try:
            game_state.update_skill_state("test_skill", None)
            print("  ✓ 空状态更新处理正常")
        except Exception as e:
            print(f"  ⚠ 空状态更新异常: {e}")
        
        print("✓ 错误恢复测试通过")
        
        return True


def run_tests():
    """运行所有测试"""
    print("=" * 60)
    print("后端核心功能完整性测试")
    print("=" * 60)
    
    test_suite = TestBackendSystem()
    
    tests = [
        ("端到端工作流程", test_suite.test_end_to_end_workflow),
        ("检测到动作流程", test_suite.test_detection_to_action_pipeline),
        ("多脚本协调", test_suite.test_multi_script_coordination),
        ("复杂条件工作流", test_suite.test_complex_condition_workflow),
        ("状态变化检测", test_suite.test_state_change_detection),
        ("负载性能测试", test_suite.test_performance_under_load),
        ("错误恢复", test_suite.test_error_recovery),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            print(f"\n{'='*60}")
            print(f"测试: {name}")
            print('='*60)
            result = test_func()
            if result:
                passed += 1
                print(f"\n✓ {name} - 通过")
        except Exception as e:
            failed += 1
            print(f"\n✗ {name} - 失败")
            print(f"  错误: {e}")
            import traceback
            traceback.print_exc()
    
    print()
    print("=" * 60)
    print(f"测试结果: {passed} 通过, {failed} 失败")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
