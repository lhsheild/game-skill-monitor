#!/usr/bin/env python3
"""检测流程集成测试 - 验证完整的检测流程"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))

import numpy as np
from src.detection import (
    ScreenCapture,
    CooldownRecognizer,
    BuffCountRecognizer,
    SpecialStateDetector
)
from src.state import GameStateManager


class TestDetectionPipeline:
    """检测流程集成测试"""
    
    def test_complete_detection_pipeline(self):
        """测试完整的检测流程"""
        print("\n测试完整检测流程...")
        
        # 1. 初始化所有组件
        screen_capture = ScreenCapture()
        cd_recognizer = CooldownRecognizer()
        buff_recognizer = BuffCountRecognizer()
        special_detector = SpecialStateDetector()
        game_state = GameStateManager()
        
        print("✓ 所有检测组件初始化成功")
        
        # 2. 创建虚拟技能图标图像
        dummy_icon = np.zeros((50, 50, 3), dtype=np.uint8)
        
        # 3. 执行检测流程
        # 3.1 CD识别
        cd_coverage = cd_recognizer.detect_mask_coverage(dummy_icon)
        is_ready = cd_recognizer.is_skill_ready(dummy_icon)
        print(f"✓ CD识别完成: 遮罩覆盖={cd_coverage:.2%}, 就绪={is_ready}")
        
        # 3.2 特殊状态检测
        from src.models.skill_state import SpecialState
        special_state = special_detector.get_special_state(dummy_icon, "test_skill")
        assert isinstance(special_state, SpecialState)
        print(f"✓ 特殊状态检测完成: {special_state}")
        
        # 3.3 更新游戏状态
        from src.models import SkillState
        game_state.update_skill_state(
            skill_id="test_skill",
            state=SkillState.READY,
            cooldown_progress=0.0,
            special_state=special_state
        )
        print("✓ 游戏状态更新完成")
        
        # 4. 验证状态查询
        state = game_state.get_skill_state("test_skill")
        cooldown = game_state.get_cooldown("test_skill")
        retrieved_special = game_state.get_special_state("test_skill")
        
        assert state == SkillState.READY
        assert cooldown == 0.0
        assert retrieved_special == special_state
        print(f"✓ 状态查询验证成功: state={state}, cd={cooldown}, special={retrieved_special}")
        
        return True
    
    def test_multi_skill_tracking(self):
        """测试多技能跟踪"""
        print("\n测试多技能跟踪...")
        
        game_state = GameStateManager()
        from src.models import SkillState
        
        # 添加多个技能
        skills = ["skill_1", "skill_2", "skill_3"]
        for skill_id in skills:
            game_state.update_skill_state(
                skill_id=skill_id,
                state=SkillState.READY,
                cooldown_progress=0.0
            )
        
        print(f"✓ 添加了 {len(skills)} 个技能")
        
        # 验证所有技能都被跟踪
        snapshot = game_state.get_state_snapshot()
        for skill_id in skills:
            assert skill_id in snapshot.skills
        
        print("✓ 所有技能都被正确跟踪")
        return True
    
    def test_cooldown_estimation(self):
        """测试CD估算功能"""
        print("\n测试CD估算功能...")
        
        cd_recognizer = CooldownRecognizer()
        
        # 测试不同遮罩覆盖率的图像
        test_cases = [
            (0.0, "完全无遮罩"),
            (0.5, "50%遮罩"),
            (1.0, "完全遮罩")
        ]
        
        for expected_coverage, description in test_cases:
            # 创建对应遮罩覆盖率的虚拟图像
            dummy_image = np.zeros((50, 50, 3), dtype=np.uint8)
            if expected_coverage > 0:
                # 添加一些白色区域模拟遮罩
                mask_height = int(50 * expected_coverage)
                dummy_image[:mask_height, :] = 255
            
            coverage = cd_recognizer.detect_mask_coverage(dummy_image)
            print(f"✓ {description}: 检测覆盖率={coverage:.2%}")
        
        return True


def run_tests():
    """运行所有测试"""
    print("=" * 60)
    print("检测流程集成测试")
    print("=" * 60)
    
    test_suite = TestDetectionPipeline()
    
    tests = [
        ("完整检测流程", test_suite.test_complete_detection_pipeline),
        ("多技能跟踪", test_suite.test_multi_skill_tracking),
        ("CD估算功能", test_suite.test_cooldown_estimation),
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
