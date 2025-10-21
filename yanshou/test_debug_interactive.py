#!/usr/bin/env python3
"""
测试交互式调试器的修改
验证是否正确等待chsimu的>提示符
"""

import os
import sys
import subprocess
import time

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from path_config import path_config
from debug_simulator import DebugSimulator

def test_debug_interactive():
    """测试交互式调试器"""

    # 测试文件路径
    gclts_file = "/data/home/liushangliang/github/idea/auto_test_case/data/chain_simulator/debug/debugger.gclts"
    chsimu_path = path_config.chsimu_path

    # 检查文件是否存在
    if not os.path.exists(gclts_file):
        print(f"❌ GCL测试脚本文件不存在: {gclts_file}")
        return False

    if not os.path.exists(chsimu_path):
        print(f"❌ chsimu可执行文件不存在: {chsimu_path}")
        return False

    print("🚀 开始测试交互式调试器...")
    print(f"GCL文件: {gclts_file}")
    print(f"chsimu路径: {chsimu_path}")
    print("-" * 50)

    # 创建调试模拟器
    simulator = DebugSimulator(gclts_file, chsimu_path)

    try:
        # 启动调试器
        if not simulator.start_debugger():
            print("❌ 调试器启动失败")
            return False

        print("✅ 调试器启动成功")

        # 等待初始提示符
        print("等待初始提示符...")
        initial_response = simulator.wait_for_prompt()
        print(f"初始响应: {initial_response}")

        # 测试几个基本命令
        test_commands = [
            "help",
            "info locals",
            "info states"
        ]

        for cmd in test_commands:
            print(f"\n测试命令: {cmd}")
            response = simulator.send_command(cmd)
            print(f"命令响应: {response}")
            time.sleep(0.5)

        print("\n✅ 测试完成")
        return True

    except Exception as e:
        print(f"❌ 测试过程中出错: {e}")
        return False
    finally:
        simulator.stop_debugger()

if __name__ == "__main__":
    success = test_debug_interactive()
    sys.exit(0 if success else 1)
