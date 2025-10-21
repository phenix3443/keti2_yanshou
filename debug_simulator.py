#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GCL调试模拟器
用于调试GCL脚本的执行过程
"""

import os
import subprocess
import re
import time
import json
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import sys

# 添加yanshou目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from path_config import path_config


class DebugSimulator:
    """GCL调试模拟器类"""

    def __init__(self, gclts_file: str, chsimu_path: str = None):
        """
        初始化调试模拟器
        
        Args:
            gclts_file: GCLTS文件路径
            chsimu_path: chsimu可执行文件路径
        """
        self.gclts_file = gclts_file
        self.chsimu_path = chsimu_path or path_config.get_chsimu_path()
        self.process: Optional[subprocess.Popen] = None
        self.debug_commands = {
            # 信息查看命令
            "info locals": self._handle_info_locals,
            "info states": self._handle_info_states,
            "info breakpoints": self._handle_info_breakpoints,
            "info now": self._handle_info_now,

            # 打印命令
            "print local": self._handle_print_local,
            "print state": self._handle_print_state,

            # 断点管理
            "break": self._handle_break,
            "b": self._handle_break,
            "delete": self._handle_delete,

            # 执行控制
            "next": self._handle_next,
            "n": self._handle_next,
            "continue": self._handle_continue,
            "c": self._handle_continue,

            # 帮助命令
            "help": self._handle_help,
            "h": self._handle_help,
        }

        # 存储调试状态
        self.breakpoints = {}
        self.local_variables = {}
        self.state_variables = {}
        self.current_line = 0
        self.current_pos = 0

    def start_debugger(self):
        """启动调试器进程"""
        try:
            # 切换到chsimu目录
            chsimu_dir = os.path.dirname(self.chsimu_path)
            chsimu_name = os.path.basename(self.chsimu_path)

            # 检查chsimu是否存在
            if not os.path.exists(self.chsimu_path):
                print(f"❌ chsimu可执行文件不存在: {self.chsimu_path}")
                return False

            # 构建命令
            cmd = [
                "./" + chsimu_name,  # 使用相对路径
                "--stdout",
                "-count:4",
                "--debug",
                os.path.abspath(self.gclts_file)  # 使用绝对路径
            ]

            print(f"启动调试器: {' '.join(cmd)}")
            print(f"工作目录: {chsimu_dir}")

            # 使用pexpect启动进程
            cmd_str = f"{self.chsimu_path} --stdout -count:4 --debug {os.path.abspath(self.gclts_file)}"
            self.process = subprocess.Popen(
                cmd,
                cwd=chsimu_dir,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                bufsize=1,
                universal_newlines=True,
            )

            # 关闭命令回显
            # self.process.echo = False # pexpect specific

            return True
        except Exception as e:
            print(f"❌ 启动调试器时出错: {e}")
            return False

    def wait_for_prompt(self, timeout=10) -> Tuple[bool, str]:
        """等待chsimu显示>提示符

        Returns:
            Tuple[bool, str]: (是否成功, 响应内容或错误信息)
        """
        if not self.process or self.process.poll() is not None:
            return False, "调试器未运行"

        try:
            # 使用pexpect等待提示符
            # 等待包含 "> " 的行，这通常是调试器的提示符
            # 使用更宽松的匹配模式，避免匹配到初始化信息中的其他内容
            # self.process.expect(r">\s*$", timeout=timeout) # pexpect specific
            response = self.process.stdout.readline()
            if response.strip() == ">":
                return True, response.strip()
            return False, f"等待提示符超时（{timeout}秒）"
        except subprocess.TimeoutExpired:
            return False, f"等待提示符超时（{timeout}秒）"
        except Exception as e:
            return False, f"等待提示符时出错: {e}"

    def send_command(self, command: str, timeout=10) -> str:
        """发送命令到调试器并获取响应"""
        if not self.process or self.process.poll() is not None:
            return "调试器未运行"

        try:
            # 发送命令
            self.process.stdin.write(command + "\n")
            self.process.stdin.flush()

            # 等待响应，直到再次看到提示符
            success, response = self.wait_for_prompt(timeout=timeout)
            if not success:
                return response  # 返回错误信息
            return response

        except Exception as e:
            return f"发送命令失败: {e}"

    def _handle_info_locals(self, args: List[str]) -> str:
        """处理 info locals 命令"""
        response = self.send_command("info locals")
        # 解析本地变量
        if "Local variables:" in response:
            lines = response.split("\n")
            self.local_variables.clear()
            for line in lines[1:]:  # 跳过标题行
                if ":" in line and line.strip():
                    parts = line.strip().split(":")
                    if len(parts) == 2:
                        var_id = parts[0].strip()
                        var_name = parts[1].strip()
                        self.local_variables[var_id] = var_name
        return response

    def _handle_info_states(self, args: List[str]) -> str:
        """处理 info states 命令"""
        response = self.send_command("info states")
        # 解析状态变量
        if "State variables:" in response:
            lines = response.split("\n")
            self.state_variables.clear()
            for line in lines[1:]:  # 跳过标题行
                if ":" in line and line.strip():
                    parts = line.strip().split(":")
                    if len(parts) == 2:
                        var_id = parts[0].strip()
                        var_name = parts[1].strip()
                        self.state_variables[var_id] = var_name
        return response

    def _handle_info_breakpoints(self, args: List[str]) -> str:
        """处理 info breakpoints 命令"""
        response = self.send_command("info breakpoints")
        # 解析断点信息
        if "Current breakpoints:" in response:
            lines = response.split("\n")
            self.breakpoints.clear()
            for line in lines[1:]:  # 跳过标题行
                if ":" in line and line.strip():
                    parts = line.strip().split(":")
                    if len(parts) == 2:
                        bp_id = parts[0].strip()
                        bp_info = parts[1].strip()
                        self.breakpoints[bp_id] = bp_info
        return response

    def _handle_info_now(self, args: List[str]) -> str:
        """处理 info now 命令"""
        response = self.send_command("info now")
        # 解析当前位置信息
        if "break at Line" in response:
            match = re.search(r"break at Line (\d+), Pos (\d+)", response)
            if match:
                self.current_line = int(match.group(1))
                self.current_pos = int(match.group(2))
        return response

    def _handle_print_local(self, args: List[str]) -> str:
        """处理 print local 命令"""
        if not args:
            return "用法: print local <变量名>"
        var_name = args[0]
        return self.send_command(f"print local {var_name}")

    def _handle_print_state(self, args: List[str]) -> str:
        """处理 print state 命令"""
        if not args:
            return "用法: print state <变量名>"
        var_name = args[0]
        return self.send_command(f"print state {var_name}")

    def _handle_break(self, args: List[str]) -> str:
        """处理 break 命令"""
        if len(args) < 2:
            return "用法: break <行号> <位置>"
        line = args[0]
        pos = args[1]
        return self.send_command(f"b {line} {pos}")

    def _handle_delete(self, args: List[str]) -> str:
        """处理 delete 命令"""
        if not args:
            return "用法: delete <断点ID>"
        bp_id = args[0]
        return self.send_command(f"delete {bp_id}")

    def _handle_next(self, args: List[str]) -> str:
        """处理 next 命令"""
        return self.send_command("n")

    def _handle_continue(self, args: List[str]) -> str:
        """处理 continue 命令"""
        return self.send_command("c")

    def _handle_help(self, args: List[str]) -> str:
        """处理 help 命令"""
        help_text = """
GCL调试器命令帮助:

信息查看命令:
  info locals          - 显示本地变量
  info states          - 显示状态变量
  info breakpoints     - 显示断点列表
  info now             - 显示当前位置

打印命令:
  print local <变量名>  - 打印本地变量值
  print state <变量名>  - 打印状态变量值

断点管理:
  break <行号> <位置>   - 设置断点
  delete <断点ID>       - 删除断点

执行控制:
  next (n)             - 执行下一条指令
  continue (c)         - 继续执行直到断点

其他:
  help (h)             - 显示此帮助信息
  quit                 - 退出调试器
        """
        return help_text

    def run_interactive(self):
        """运行交互式调试会话"""
        if not self.start_debugger():
            return

        print("\n=== GCL调试器交互式会话 ===")
        print("输入 'help' 查看可用命令，输入 'quit' 退出")

        try:
            # 等待初始提示符
            print("等待调试器启动...")
            success, initial_response = self.wait_for_prompt()
            if not success:
                print(f"❌ {initial_response}")
                return

            while True:
                # 读取用户输入
                try:
                    user_input = input("> ").strip()
                except (EOFError, KeyboardInterrupt):
                    print("\n退出调试器")
                    break

                if not user_input:
                    continue

                # 处理退出命令
                if user_input.lower() in ["quit", "exit", "q"]:
                    print("退出调试器")
                    break

                # 解析命令
                parts = user_input.split()
                command = parts[0].lower()
                args = parts[1:] if len(parts) > 1 else []

                # 执行命令
                if command in self.debug_commands:
                    try:
                        response = self.debug_commands[command](args)
                        # print(response)
                    except Exception as e:
                        print(f"执行命令时出错: {e}")
                else:
                    # 尝试直接发送命令
                    response = self.send_command(user_input)
                    # print(response)

                # 检查进程是否还在运行
                if self.process.poll() is not None:
                    print("❌ 调试器进程已退出")
                    break

        except Exception as e:
            print(f"交互式会话出错: {e}")
        finally:
            self.stop_debugger()

    def run_test_sequence(self):
        """运行测试序列，模拟debug.png中的交互过程"""
        if not self.start_debugger():
            return

        print("\n=== 运行测试序列 ===")

        print("等待调试器提示符...")
        success, _ = self.wait_for_prompt(timeout=30)
        if not success:
            print("❌ 调试器初始化失败")
            return

        # 测试命令序列
        test_commands = [
            "info now",
            "info states",
            "print state balance",
            "info breakpoints",
            "b 6 8",
            "info breakpoints",
            "c",
            "b 10 8",
            "c",
            "info locals",
            "print local name",
            "print state balance",
            "n",
            "info now",
            "delete 0",
            "info breakpoints",
            "c",
        ]

        for i, cmd in enumerate(test_commands, 1):
            # print(f"\n> {cmd}")  # 显示真实的调试器提示符格式
            try:
                # 执行命令
                response = self.send_command(cmd)

                # 检查进程是否还在运行
                if self.process.poll() is not None:
                    print("❌ 调试器进程已退出")
                    break

                time.sleep(0.5)  # 等待响应

            except Exception as e:
                print(f"❌ 执行命令 '{cmd}' 时出错: {e}")
                time.sleep(0.5)

                # 如果进程已退出，停止测试
                if self.process.poll() is not None:
                    print("❌ 调试器进程已退出")
                    break

        print("\n=== 测试序列完成 ===")
        self.stop_debugger()

    def stop_debugger(self):
        """停止调试器进程"""
        if self.process:
            try:
                self.process.terminate()
                self.process.wait()
            except Exception as e:
                print(f"停止调试器时出错: {e}")
            finally:
                self.process = None


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="GCL调试器交互式测试脚本")
    parser.add_argument("--gclts-file", type=str, required=True,
                       help="指定要调试的GCL测试脚本文件路径")
    parser.add_argument("--chsimu-path", type=str, default=None,
                       help="chsimu可执行文件路径 (如果为None，则从path_config加载)")
    parser.add_argument("--mode", type=str, choices=["interactive", "test"],
                       default="interactive",
                       help="运行模式: interactive(交互式模式) 或 test(运行测试序列)")

    args = parser.parse_args()

    # 验证文件是否存在
    if not os.path.exists(args.gclts_file):
        print(f"❌ GCL测试脚本文件不存在: {args.gclts_file}")
        return 1

    # 如果chsimu_path为None，则从path_config加载
    if args.chsimu_path is None:
        chsimu_path = path_config.get_chsimu_path()
        if not os.path.exists(chsimu_path):
            print(f"❌ chsimu可执行文件不存在 (从path_config加载): {chsimu_path}")
            return 1
    else:
        if not os.path.exists(args.chsimu_path):
            print(f"❌ chsimu可执行文件不存在: {args.chsimu_path}")
            return 1

    # 创建调试模拟器
    simulator = DebugSimulator(args.gclts_file, args.chsimu_path)

    try:
        if args.mode == "interactive":
            simulator.run_interactive()
        else:
            simulator.run_test_sequence()
    except KeyboardInterrupt:
        print("\n用户中断")
    except Exception as e:
        print(f"运行时出错: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())

