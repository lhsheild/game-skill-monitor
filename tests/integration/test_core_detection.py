#!/usr/bin/env python3
"""核心检测功能集成测试"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import pytest
import numpy as np
from src.detection import (
    ScreenCapture,
    SkillDetector,
    CooldownRecognizer,
    BuffCountRecognizer,
    SpecialStateDetector
)
from src.state import GameStateManager
from src.tracking import StateTracker


class TestCoreDetection:
    """核心检测功能测试"""
    
    def test_screen_capture_initialization(self):
        """测试屏幕捕获初始化"""
        screen_capture = ScreenCapture()
        assert screen_capture is not None
        print("✓ ScreenCapture 初始化成功")
    
    def test_cooldown_recognizer_initialization(self):
        """测试CD识别器初始化"""
        cd_recognizer = CooldownRecognizer()
        assert cd_recognizer is not None
        print("✓ CooldownRecognizer 初始化成功")
    
    def test_cooldown_recognizer_with_dummy_image(self):
        """测试CD识别器处理虚拟图像"""
        cd_recognizer = CooldownRecognizer()
        
        # 创建一个虚拟图像 (50x50 黑色图像)
        dummy_image = np.zeros((50, 50, 3), dtype=np.uint8)
        
        # 测试遮罩覆盖检测
        coverage = cd_recognizer.detect_mask_coverage(dummy_image)
        assert 0.0 <= coverage <= 1.0
        print(f"✓ 遮罩覆盖检测成功: {coverage:.2%}")
        
        # 测试技能就绪判断
        is_ready = cd_recognizer.is_skill_ready(dummy_image)
        assert isinstance(is_ready, bool)
        print(f"✓ 技能就绪判断成功: {is_ready}")
    
    def test_buff_count_recognizer_initialization(self):
        """测试Buff层数识别器初始化"""
        buff_recognizer = BuffCountRecognizer()
        assert buff_recognizer is not None
        print("✓ BuffCountRecognizer 初始化成功")
    
    def test_special_state_detector_initialization(self):
        """测试特殊状态检测器初始化"""
        special_detector = SpecialStateDetector()
        assert special_detector is not None
        print("✓ SpecialStateDetector 初始化成功")
    
    def test_special_state_detector_with_dummy_image(self):
        """测试特殊状态检测器处理虚拟图像"""
        special_detector = SpecialStateDetector()
        
        # 创建一个虚拟图像 (50x50 黑色图像)
        dummy_image = np.zeros((50, 50, 3), dtype=np.uint8)
        
        # 测试亮度分析
        brightness = special_detector.analyze_brightness(dummy_image)
        assert brightness >= 0
        print(f"✓ 亮度分析成功: {brightness:.2f}")
        
        # 测试高亮检测
        from src.models.skill_state import SpecialState
        highlight_state = special_detector.detect_highlight(dummy_image)
        assert isinstance(highlight_state, SpecialState)
        print(f"✓ 高亮检测成功: {highlight_state}")
    
    def test_game_state_manager_initialization(self):
        """测试游戏状态管理器初始化"""
        game_state = GameStateManager()
        assert game_state is not None
        print("✓ GameStateManager 初始化成功")
    
    def test_game_state_manager_operations(self):
        """测试游戏状态管理器操作"""
        game_state = GameStateManager()
        
        # 测试更新技能状态
        from src.models import SkillState
        game_state.update_skill_state("skill_1", SkillState.READY)
        
        # 测试查询技能状态
        state = game_state.get_skill_state("skill_1")
        assert state == SkillState.READY
        print(f"✓ 技能状态更新和查询成功: {state}")
        
        # 测试状态快照
        snapshot = game_state.get_state_snapshot()
        assert snapshot is not None
        # 检查快照中是否有技能状态
        assert hasattr(snapshot, 'skills')
        assert "skill_1" in snapshot.skills
        print("✓ 状态快照获取成功")


def run_tests():
    """运行所有测试"""
    print("=" * 60)
    print("核心检测功能集成测试")
    print("=" * 60)
    print()
    
    test_suite = TestCoreDetection()
    
    tests = [
        ("屏幕捕获初始化", test_suite.test_screen_capture_initialization),
        ("CD识别器初始化", test_suite.test_cooldown_recognizer_initialization),
        ("CD识别器处理虚拟图像", test_suite.test_cooldown_recognizer_with_dummy_image),
        ("Buff层数识别器初始化", test_suite.test_buff_count_recognizer_initialization),
        ("特殊状态检测器初始化", test_suite.test_special_state_detector_initialization),
        ("特殊状态检测器处理虚拟图像", test_suite.test_special_state_detector_with_dummy_image),
        ("游戏状态管理器初始化", test_suite.test_game_state_manager_initialization),
        ("游戏状态管理器操作", test_suite.test_game_state_manager_operations),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            print(f"\n测试: {name}")
            print("-" * 60)
            test_func()
            passed += 1
            print(f"✓ {name} - 通过")
        except Exception as e:
            failed += 1
            print(f"✗ {name} - 失败")
            print(f"  错误: {e}")
    
    print()
    print("=" * 60)
    print(f"测试结果: {passed} 通过, {failed} 失败")
    print("=" * 60)
    
    return failed == 0


if __name__ == "__main__":
    import sys
    success = run_tests()
    sys.exit(0 if success else 1)
