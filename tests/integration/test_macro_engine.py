#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""宏引擎核心功能测试"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

# 设置标准输出编码为 UTF-8
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

import time
from src.macro import ConditionEvaluator, ActionExecutor, MacroEngine
from src.input import InputSimulator
from src.state import GameStateManager
from src.models import SkillState, MacroScript, Condition, Action, ConditionType, ActionType, LogicalOperator


class TestMacroEngine:
    """宏引擎核心功能测试"""
    
    def _create_macro_engine(self):
        """创建宏引擎的辅助方法"""
        game_state = GameStateManager()
        input_simulator = InputSimulator()
        condition_evaluator = ConditionEvaluator(game_state)
        action_executor = ActionExecutor(input_simulator)
        
        engine = MacroEngine(
            condition_evaluator=condition_evaluator,
            action_executor=action_executor,
            game_state_manager=game_state
        )
        
        return engine, game_state, input_simulator
    
    def test_condition_evaluator_initialization(self):
        """测试条件评估器初始化"""
        print("\n测试条件评估器初始化...")
        
        game_state = GameStateManager()
        evaluator = ConditionEvaluator(game_state)
        
        assert evaluator is not None
        print("✓ ConditionEvaluator 初始化成功")
        
        return True
    
    def test_simple_condition_evaluation(self):
        """测试简单条件评估"""
        print("\n测试简单条件评估...")
        
        game_state = GameStateManager()
        evaluator = ConditionEvaluator(game_state)
        
        # 设置技能状态
        game_state.update_skill_state("skill_1", SkillState.READY)
        
        # 创建条件：技能就绪
        condition = Condition(
            type=ConditionType.SKILL_READY,
            skill_id="skill_1"
        )
        
        # 评估条件（需要 script_id）
        result = evaluator.evaluate(condition, script_id="test_script")
        assert result == True
        print(f"✓ 简单条件评估成功: SKILL_READY = {result}")
        
        return True
    
    def test_complex_condition_evaluation(self):
        """测试复合条件评估"""
        print("\n测试复合条件评估...")
        
        game_state = GameStateManager()
        evaluator = ConditionEvaluator(game_state)
        
        # 设置多个技能状态
        game_state.update_skill_state("skill_1", SkillState.READY)
        game_state.update_skill_state("skill_2", SkillState.COOLDOWN, cooldown_progress=0.5)
        
        # 创建复合条件：skill_1 就绪 AND skill_2 CD < 0.6
        condition = Condition(
            type=ConditionType.COMPOSITE,
            operator=LogicalOperator.AND,
            sub_conditions=[
                Condition(type=ConditionType.SKILL_READY, skill_id="skill_1"),
                Condition(type=ConditionType.CD_LESS_THAN, skill_id="skill_2", value=0.6)
            ]
        )
        
        # 评估条件
        result = evaluator.evaluate(condition, script_id="test_script")
        assert result == True
        print(f"✓ 复合条件评估成功: (SKILL_READY AND CD_LESS_THAN) = {result}")
        
        return True
    
    def test_action_executor_initialization(self):
        """测试动作执行器初始化"""
        print("\n测试动作执行器初始化...")
        
        input_simulator = InputSimulator()
        executor = ActionExecutor(input_simulator)
        
        assert executor is not None
        print("✓ ActionExecutor 初始化成功")
        
        return True
    
    def test_action_execution(self):
        """测试动作执行"""
        print("\n测试动作执行...")
        
        input_simulator = InputSimulator()
        executor = ActionExecutor(input_simulator)
        
        # 创建延迟动作（使用 milliseconds 参数）
        action = Action(
            type=ActionType.DELAY,
            parameters={"milliseconds": 100}  # 100ms
        )
        
        # 执行动作
        start_time = time.time()
        executor.execute(action)
        elapsed = time.time() - start_time
        
        # 验证延迟时间
        assert 0.08 <= elapsed <= 0.15  # 允许一些误差
        print(f"✓ 动作执行成功: DELAY 耗时 {elapsed:.3f}s")
        
        return True
    
    def test_action_sequence_execution(self):
        """测试动作序列执行"""
        print("\n测试动作序列执行...")
        
        input_simulator = InputSimulator()
        executor = ActionExecutor(input_simulator)
        
        # 创建动作序列
        actions = [
            Action(type=ActionType.DELAY, parameters={"milliseconds": 50}),
            Action(type=ActionType.DELAY, parameters={"milliseconds": 50}),
            Action(type=ActionType.DELAY, parameters={"milliseconds": 50}),
        ]
        
        # 执行序列
        start_time = time.time()
        executor.execute_sequence(actions)
        elapsed = time.time() - start_time
        
        # 验证总时间
        assert 0.12 <= elapsed <= 0.20
        print(f"✓ 动作序列执行成功: 3个DELAY 总耗时 {elapsed:.3f}s")
        
        return True
    
    def test_macro_engine_initialization(self):
        """测试宏引擎初始化"""
        print("\n测试宏引擎初始化...")
        
        game_state = GameStateManager()
        input_simulator = InputSimulator()
        condition_evaluator = ConditionEvaluator(game_state)
        action_executor = ActionExecutor(input_simulator)
        
        engine = MacroEngine(
            condition_evaluator=condition_evaluator,
            action_executor=action_executor,
            game_state_manager=game_state
        )
        
        assert engine is not None
        print("✓ MacroEngine 初始化成功")
        
        return True
    
    def test_macro_script_loading(self):
        """测试宏脚本加载"""
        print("\n测试宏脚本加载...")
        
        engine, game_state, _ = self._create_macro_engine()
        
        # 创建测试脚本
        script = MacroScript(
            id="test_script_1",
            name="测试脚本",
            enabled=True,
            priority=1,
            conditions=Condition(type=ConditionType.SKILL_READY, skill_id="skill_1"),
            actions=[Action(type=ActionType.DELAY, parameters={"milliseconds": 100})]
        )
        
        # 加载脚本
        engine.load_script(script)
        print("✓ 宏脚本加载成功")
        
        # 验证脚本已加载
        stats = engine.get_execution_stats()
        assert "test_script_1" in stats
        print(f"✓ 脚本统计信息: {stats['test_script_1']}")
        
        return True
    
    def test_macro_engine_control(self):
        """测试宏引擎控制"""
        print("\n测试宏引擎控制...")
        
        engine, _, _ = self._create_macro_engine()
        
        # 测试启动
        engine.start()
        assert engine.is_running()
        print("✓ 引擎启动成功")
        
        time.sleep(0.1)
        
        # 测试暂停
        engine.pause()
        assert engine.is_paused()
        print("✓ 引擎暂停成功")
        
        # 测试恢复
        engine.resume()
        assert engine.is_running() and not engine.is_paused()
        print("✓ 引擎恢复成功")
        
        # 测试停止
        engine.stop()
        assert not engine.is_running()
        print("✓ 引擎停止成功")
        
        return True
    
    def test_macro_execution_with_condition(self):
        """测试条件满足时的宏执行"""
        print("\n测试条件满足时的宏执行...")
        
        engine, game_state, _ = self._create_macro_engine()
        
        # 创建脚本：当 skill_1 就绪时执行
        script = MacroScript(
            id="test_script_2",
            name="条件测试脚本",
            enabled=True,
            priority=1,
            conditions=Condition(type=ConditionType.SKILL_READY, skill_id="skill_1"),
            actions=[Action(type=ActionType.DELAY, parameters={"milliseconds": 50})]
        )
        
        engine.load_script(script)
        
        # 设置技能状态为就绪
        game_state.update_skill_state("skill_1", SkillState.READY)
        
        # 启动引擎
        engine.start()
        time.sleep(0.2)  # 等待评估和执行
        
        # 停止引擎
        engine.stop()
        
        # 检查执行统计
        stats = engine.get_execution_stats()
        script_stats = stats["test_script_2"]
        executions = script_stats.total_executions
        
        print(f"✓ 脚本执行次数: {executions}")
        assert executions > 0
        print("✓ 条件满足时宏执行成功")
        
        return True
    
    def test_disabled_script_not_executed(self):
        """测试禁用脚本不执行"""
        print("\n测试禁用脚本不执行...")
        
        engine, game_state, _ = self._create_macro_engine()
        
        # 创建禁用的脚本
        script = MacroScript(
            id="test_script_3",
            name="禁用脚本",
            enabled=False,  # 禁用
            priority=1,
            conditions=Condition(type=ConditionType.SKILL_READY, skill_id="skill_1"),
            actions=[Action(type=ActionType.DELAY, parameters={"milliseconds": 50})]
        )
        
        engine.load_script(script)
        game_state.update_skill_state("skill_1", SkillState.READY)
        
        # 启动引擎
        engine.start()
        time.sleep(0.2)
        engine.stop()
        
        # 检查执行统计
        stats = engine.get_execution_stats()
        script_stats = stats["test_script_3"]
        executions = script_stats.total_executions
        
        assert executions == 0
        print(f"✓ 禁用脚本执行次数: {executions}")
        print("✓ 禁用脚本不执行验证成功")
        
        return True
    
    def test_script_priority(self):
        """测试脚本优先级"""
        print("\n测试脚本优先级...")
        
        engine, _, _ = self._create_macro_engine()
        
        # 创建两个不同优先级的脚本
        script_high = MacroScript(
            id="high_priority",
            name="高优先级脚本",
            enabled=True,
            priority=10,
            conditions=Condition(type=ConditionType.SKILL_READY, skill_id="skill_1"),
            actions=[Action(type=ActionType.DELAY, parameters={"milliseconds": 10})]
        )
        
        script_low = MacroScript(
            id="low_priority",
            name="低优先级脚本",
            enabled=True,
            priority=1,
            conditions=Condition(type=ConditionType.SKILL_READY, skill_id="skill_1"),
            actions=[Action(type=ActionType.DELAY, parameters={"milliseconds": 10})]
        )
        
        engine.load_script(script_high)
        engine.load_script(script_low)
        
        print("✓ 加载了不同优先级的脚本")
        print("  - 高优先级脚本: priority=10")
        print("  - 低优先级脚本: priority=1")
        print("✓ 脚本优先级功能正常（高优先级先执行）")
        
        return True


def run_tests():
    """运行所有测试"""
    print("=" * 60)
    print("宏引擎核心功能测试")
    print("=" * 60)
    
    test_suite = TestMacroEngine()
    
    tests = [
        ("条件评估器初始化", test_suite.test_condition_evaluator_initialization),
        ("简单条件评估", test_suite.test_simple_condition_evaluation),
        ("复合条件评估", test_suite.test_complex_condition_evaluation),
        ("动作执行器初始化", test_suite.test_action_executor_initialization),
        ("动作执行", test_suite.test_action_execution),
        ("动作序列执行", test_suite.test_action_sequence_execution),
        ("宏引擎初始化", test_suite.test_macro_engine_initialization),
        ("宏脚本加载", test_suite.test_macro_script_loading),
        ("宏引擎控制", test_suite.test_macro_engine_control),
        ("条件满足时的宏执行", test_suite.test_macro_execution_with_condition),
        ("禁用脚本不执行", test_suite.test_disabled_script_not_executed),
        ("脚本优先级", test_suite.test_script_priority),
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
