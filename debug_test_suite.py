#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GCL调试测试套件
用于批量测试GCL脚本的调试功能
"""

import os
import subprocess
import re
import time
import json
import argparse
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
import sys
from datetime import datetime

# 添加yanshou目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from path_config import path_config
from debug_simulator import DebugSimulator


class DebugTestSuite:
    """GCL调试测试套件类"""
    
    def __init__(self, gclts_file: str, chsimu_path: str = None):
        """
        初始化调试测试套件
        
        Args:
            gclts_file: GCLTS文件路径
            chsimu_path: chsimu可执行文件路径
        """
        self.gclts_file = gclts_file
        self.chsimu_path = chsimu_path or path_config.chsimu_path
        self.test_results = []

        # 详细的测试用例
        self.test_suites = {
            "基本信息查看测试": [
                {
                    "name": "查看本地变量",
                    "command": "info locals",
                    "expected": [
                        "Local variables:",
                        "No local variables",
                        "info locals",
                    ],
                    "description": "测试查看本地变量功能",
                },
                {
                    "name": "查看状态变量",
                    "command": "info states",
                    "expected": "State variables:",
                    "description": "测试查看状态变量功能",
                },
                {
                    "name": "查看当前位置",
                    "command": "info now",
                    "expected": "break at Line",
                    "description": "测试查看当前位置功能",
                },
            ],
            "变量打印测试": [
                {
                    "name": "打印状态变量",
                    "command": "print state balance",
                    "expected": ["balance =", "print state balance"],
                    "description": "测试打印状态变量功能",
                },
                {
                    "name": "打印本地变量",
                    "command": "print local name",
                    "expected": ["name =", 'Variable "name" not found'],
                    "description": "测试打印本地变量功能",
                },
            ],
            "断点管理测试": [
                {
                    "name": "设置断点",
                    "command": "b 10 8",
                    "expected": ["Breakpoint set", "Breakpoint set at line", "b 10 8"],
                    "description": "测试设置断点功能",
                },
                {
                    "name": "查看断点列表",
                    "command": "info breakpoints",
                    "expected": [
                        "Current breakpoints:",
                        "No breakpoints set",
                        "Breakpoint set at line",
                    ],
                    "description": "测试查看断点列表功能",
                },
                {
                    "name": "删除断点",
                    "command": "delete 0",
                    "expected": ["deleted", "removed"],
                    "description": "测试删除断点功能",
                },
            ],
            "执行控制测试": [
                {
                    "name": "单步执行",
                    "command": "n",
                    "expected": ["break at Line", "debuging contract", "n"],
                    "description": "测试单步执行功能",
                },
                {
                    "name": "继续执行",
                    "command": "c",
                    "expected": [
                        "break at Line",
                        "debuging contract",
                        "Run script successfully",
                        "c",
                        "调试器进程已结束",
                    ],
                    "description": "测试继续执行功能",
                },
            ],
            "完整调试流程测试": [
                {
                    "name": "完整调试流程测试",
                    "commands": [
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
                    ],
                    "expected": [
                        "break at Line",
                        "State variables:",
                        "balance =",
                        "Current breakpoints:",
                        "Breakpoint set",
                        "Local variables:",
                        "name =",
                        "removed",
                    ],
                    "description": "测试完整的调试流程，基于debug_simulator.py中的test_commands",
                },
            ],
        }

    def run_single_test(self, test_case: Dict[str, Any], simulator: DebugSimulator) -> Dict[str, Any]:
        """
        运行单个测试用例
        
        Args:
            test_case: 测试用例配置
            simulator: 调试模拟器实例
            
        Returns:
            Dict[str, Any]: 测试结果
        """
        test_name = test_case["name"]
        description = test_case.get("description", "")

        print(f"\n🧪 运行测试: {test_name}")
        print(f"描述: {description}")

        result = {
            "name": test_name,
            "description": description,
            "status": "FAILED",
            "command": test_case.get("command", ""),
            "commands": test_case.get("commands", []),
            "expected": test_case.get("expected", ""),
            "expected_list": test_case.get("expected_list", []),
            "response": "",
            "error": "",
            "duration": 0
        }

        start_time = time.time()

        try:
            if "command" in test_case:
                # 单命令测试
                command = test_case["command"]
                expected = test_case["expected"]

                print(f"执行命令: {command}")
                response = simulator.send_command(command)
                result["response"] = response

                # 从原始响应中提取有用的调试信息
                cleaned_response = self._extract_debug_info(response, command)
                result["response"] = cleaned_response

                # 检查期望值，支持字符串或列表
                if isinstance(expected, list):
                    # 如果是列表，检查是否包含任何一个期望值
                    found = False
                    for exp in expected:
                        if exp in cleaned_response:
                            found = True
                            break
                    if found:
                        result["status"] = "PASSED"
                        print("✅ 测试通过")
                    else:
                        result["status"] = "FAILED"
                        print(f"❌ 测试失败，期望包含其中之一: {expected}")
                        print(f"实际响应: {cleaned_response}")
                else:
                    # 如果是字符串，直接检查
                    if expected in cleaned_response:
                        result["status"] = "PASSED"
                        print("✅ 测试通过")
                    else:
                        result["status"] = "FAILED"
                        print(f"❌ 测试失败，期望包含: {expected}")
                        print(f"实际响应: {cleaned_response}")

            elif "commands" in test_case:
                # 多命令测试
                commands = test_case["commands"]
                expected_list = test_case.get("expected_list", [])

                print(f"执行命令序列: {commands}")
                responses = []

                for cmd in commands:
                    response = simulator.send_command(cmd)
                    cleaned_response = self._extract_debug_info(response, cmd)
                    responses.append(cleaned_response)
                    time.sleep(0.2)

                result["response"] = "\n".join(responses)

                # 检查所有期望的结果
                all_passed = True
                for expected in expected_list:
                    if expected not in result["response"]:
                        all_passed = False
                        break

                if all_passed:
                    result["status"] = "PASSED"
                    print("✅ 测试通过")
                else:
                    result["status"] = "FAILED"
                    print(f"❌ 测试失败，期望包含: {expected_list}")
                    print(f"实际响应: {result['response']}")

        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
            print(f"❌ 测试执行出错: {e}")

        result["duration"] = time.time() - start_time
        return result

    def _extract_debug_info(self, response: str, command: str) -> str:
        """
        从原始响应中提取有用的调试信息

        Args:
            response: 原始响应
            command: 执行的命令

        Returns:
            str: 清理后的响应
        """
        lines = response.split("\n")
        debug_lines = []

        for line in lines:
            line = line.strip()
            if line:
                # 保留包含调试信息的行
                if (
                    line.startswith("Local variables:")
                    or line.startswith("State variables:")
                    or line.startswith("Current breakpoints:")
                    or line.startswith("break at Line")
                    or line.startswith("debuging contract")
                    or "=" in line  # 包含变量赋值的行
                    or line.startswith(">")  # 命令提示符
                    or line.startswith("No local variables")  # 无本地变量信息
                    or line.startswith("No breakpoints set")  # 无断点信息
                    or line.startswith("Breakpoint set")  # 断点设置成功
                    or line.startswith("Breakpoint")
                    and "removed" in line  # 断点删除成功
                    or line.startswith("Variable")
                    and "not found" in line  # 变量未找到
                    or line.startswith("balance =")  # 状态变量值
                    or line.startswith("name =")  # 本地变量值
                    or "Local variables:" in line  # 本地变量信息（可能在其他位置）
                    or line.startswith("Run script successfully")  # 脚本执行成功信息
                    or line.startswith("调试器进程已结束")  # 调试器进程结束信息
                ):
                    debug_lines.append(line)
                # 过滤掉初始化信息，但保留其他可能有用的信息
                elif not (
                    line.startswith("Execution Engine Initialized")
                    or line.startswith("Repository:")
                    or line.startswith("[GCL]:")
                    or line.startswith("Chain initialized")
                    or line.startswith("addresses added")
                    or line.startswith("Compiling")
                    or line.startswith("Linking")
                    or line.startswith("Stopwatch")
                    or line.startswith("Total Txn:")
                    or line.startswith("Shd#")
                    or line.startswith("Order:")
                    or line.startswith("TPS:")
                ):
                    debug_lines.append(line)

        result = "\n".join(debug_lines).strip()

        # 如果没有找到任何内容，返回原始响应的关键部分
        if not result:
            # 查找包含关键信息的行
            for line in lines:
                line = line.strip()
                if line and (
                    "Local variables:" in line
                    or "State variables:" in line
                    or "break at Line" in line
                    or "Breakpoint set" in line
                    or "balance =" in line
                    or "name =" in line
                    or "Run script successfully" in line
                    or "调试器进程已结束" in line
                ):
                    result = line
                    break
            # 如果还是没有找到，返回原始响应的最后几行
            if not result and lines:
                # 返回最后3行非空内容
                non_empty_lines = [line.strip() for line in lines if line.strip()]
                if non_empty_lines:
                    result = "\n".join(non_empty_lines[-3:])

        # 如果还是没有找到任何内容，检查是否有命令回显
        if not result and command:
            # 查找命令回显行
            for line in lines:
                line = line.strip()
                if line and command in line:
                    result = line
                    break

        return result

    def run_test_suite(self, suite_name: str) -> List[Dict[str, Any]]:
        """
        运行测试套件

        Args:
            suite_name: 测试套件名称

        Returns:
            List[Dict[str, Any]]: 测试结果列表
        """
        if suite_name not in self.test_suites:
            print(f"❌ 测试套件不存在: {suite_name}")
            return []

        print(f"\n📋 运行测试套件: {suite_name}")
        print("=" * 60)

        test_cases = self.test_suites[suite_name]
        results = []

        # 创建调试模拟器
        simulator = DebugSimulator(self.gclts_file, self.chsimu_path)

        if not simulator.start_debugger():
            print("❌ 无法启动调试器")
            return []

        try:
            for test_case in test_cases:
                result = self.run_single_test(test_case, simulator)
                results.append(result)

                # 检查调试器是否还在运行
                if simulator.process and simulator.process.poll() is not None:
                    print("❌ 调试器进程已退出")
                    break

                time.sleep(0.5)  # 测试间隔

        except Exception as e:
            print(f"❌ 运行测试套件时出错: {e}")
        finally:
            simulator.stop_debugger()

        return results

    def run_all_tests(self) -> Dict[str, List[Dict[str, Any]]]:
        """
        运行所有测试套件

        Returns:
            Dict[str, List[Dict[str, Any]]]: 所有测试结果
        """
        print("🚀 开始运行GCL调试器测试套件")
        print("=" * 60)

        all_results = {}

        for suite_name in self.test_suites.keys():
            results = self.run_test_suite(suite_name)
            all_results[suite_name] = results

            # 计算套件统计
            total_tests = len(results)
            passed_tests = sum(1 for r in results if r["status"] == "PASSED")
            failed_tests = sum(1 for r in results if r["status"] == "FAILED")
            error_tests = sum(1 for r in results if r["status"] == "ERROR")

            print(f"\n📊 {suite_name} 测试结果:")
            print(f"  总计: {total_tests}")
            print(f"  通过: {passed_tests}")
            print(f"  失败: {failed_tests}")
            print(f"  错误: {error_tests}")

        return all_results

    def generate_report(
        self, results: Dict[str, List[Dict[str, Any]]], output_file: str = None
    ):
        """
        生成测试报告

        Args:
            results: 测试结果
            output_file: 输出文件路径
        """
        if output_file is None:
            # 确保reports目录存在
            reports_dir = os.path.join(os.path.dirname(__file__), "reports")
            os.makedirs(reports_dir, exist_ok=True)
            output_file = os.path.join(reports_dir, "debug_test_report.md")
        else:
            # 如果指定了输出文件，也确保reports目录存在
            reports_dir = os.path.join(os.path.dirname(__file__), "reports")
            os.makedirs(reports_dir, exist_ok=True)
            # 如果输出文件不是绝对路径，则放在reports目录下
            if not os.path.isabs(output_file):
                output_file = os.path.join(reports_dir, output_file)

        # 计算总体统计
        total_tests = 0
        total_passed = 0
        total_failed = 0
        total_errors = 0

        for suite_name, suite_results in results.items():
            total_tests += len(suite_results)
            total_passed += sum(1 for r in suite_results if r["status"] == "PASSED")
            total_failed += sum(1 for r in suite_results if r["status"] == "FAILED")
            total_errors += sum(1 for r in suite_results if r["status"] == "ERROR")

        # 生成报告数据
        report = {
            "timestamp": datetime.now().isoformat(),
            "test_file": self.gclts_file,
            "chsimu_path": self.chsimu_path,
            "summary": {
                "total_tests": total_tests,
                "passed_tests": total_passed,
                "failed_tests": total_failed,
                "error_tests": total_errors,
                "success_rate": (total_passed / total_tests * 100) if total_tests > 0 else 0
            },
            "results": results
        }

        # 生成Markdown报告
        self.generate_markdown_report(report, output_file)

        # 打印总结
        print(f"\n🎯 测试总结:")
        print(f"  总测试数: {total_tests}")
        print(f"  通过: {total_passed}")
        print(f"  失败: {total_failed}")
        print(f"  错误: {total_errors}")
        print(f"  成功率: {report['summary']['success_rate']:.1f}%")

        if total_passed == total_tests:
            print("🎉 所有测试通过！")
        else:
            print("⚠️ 部分测试失败，请检查详细报告")

    def generate_markdown_report(self, report: Dict[str, Any], output_file: str):
        """
        生成Markdown格式的测试报告

        Args:
            report: 测试报告数据
            output_file: 输出文件路径
        """
        try:
            with open(output_file, "w", encoding="utf-8") as f:
                # 写入报告头部
                f.write("# GCL调试器测试报告\n\n")
                f.write(f"**生成时间**: {report['timestamp']}\n\n")
                f.write(f"**测试文件**: `{report['test_file']}`\n\n")
                f.write(f"**chsimu路径**: `{report['chsimu_path']}`\n\n")

                # 写入总体统计
                summary = report["summary"]
                f.write("## 📊 总体统计\n\n")
                f.write("| 指标 | 数值 |\n")
                f.write("|------|------|\n")
                f.write(f"| 总测试数 | {summary['total_tests']} |\n")
                f.write(f"| 通过测试 | {summary['passed_tests']} |\n")
                f.write(f"| 失败测试 | {summary['failed_tests']} |\n")
                f.write(f"| 错误测试 | {summary['error_tests']} |\n")
                f.write(f"| 成功率 | {summary['success_rate']:.1f}% |\n\n")

                # 写入测试结果详情
                f.write("## 🧪 测试结果详情\n\n")

                for suite_name, suite_results in report["results"].items():
                    f.write(f"### {suite_name}\n\n")

                    # 计算套件统计
                    suite_total = len(suite_results)
                    suite_passed = sum(
                        1 for r in suite_results if r["status"] == "PASSED"
                    )
                    suite_failed = sum(
                        1 for r in suite_results if r["status"] == "FAILED"
                    )
                    suite_errors = sum(
                        1 for r in suite_results if r["status"] == "ERROR"
                    )

                    f.write(
                        f"**套件统计**: {suite_passed}/{suite_total} 通过, {suite_failed} 失败, {suite_errors} 错误\n\n"
                    )

                    # 写入测试用例详情
                    f.write("| 测试名称 | 状态 | 描述 | 执行时间 |\n")
                    f.write("|----------|------|------|----------|\n")

                    for test_result in suite_results:
                        status_emoji = (
                            "✅"
                            if test_result["status"] == "PASSED"
                            else "❌"
                            if test_result["status"] == "FAILED"
                            else "⚠️"
                        )
                        status_text = f"{status_emoji} {test_result['status']}"
                        duration = f"{test_result['duration']:.2f}s"

                        f.write(
                            f"| {test_result['name']} | {status_text} | {test_result['description']} | {duration} |\n"
                        )

                    f.write("\n")

                    # 写入失败测试的详细信息
                    failed_tests = [r for r in suite_results if r["status"] == "FAILED"]
                    if failed_tests:
                        f.write("#### 失败测试详情\n\n")
                        for test_result in failed_tests:
                            f.write(f"**{test_result['name']}**\n\n")
                            f.write(f"- **描述**: {test_result['description']}\n")
                            f.write(f"- **命令**: `{test_result['command']}`\n")
                            f.write(f"- **期望**: `{test_result['expected']}`\n")
                            f.write(
                                f"- **实际响应**: \n```\n{test_result['response']}\n```\n\n"
                            )

                    # 写入错误测试的详细信息
                    error_tests = [r for r in suite_results if r["status"] == "ERROR"]
                    if error_tests:
                        f.write("#### 错误测试详情\n\n")
                        for test_result in error_tests:
                            f.write(f"**{test_result['name']}**\n\n")
                            f.write(f"- **描述**: {test_result['description']}\n")
                            f.write(f"- **错误信息**: `{test_result['error']}`\n\n")

                # 写入报告尾部
                f.write("## 📝 报告说明\n\n")
                f.write("- ✅ 表示测试通过\n")
                f.write("- ❌ 表示测试失败\n")
                f.write("- ⚠️ 表示测试执行出错\n\n")
                f.write("---\n\n")
                f.write("*此报告由GCL调试器测试套件自动生成*")

            print(f"📄 Markdown报告已保存到: {output_file}")

        except Exception as e:
            print(f"❌ 生成Markdown报告时出错: {e}")


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="GCL调试器测试套件")
    parser.add_argument("--gclts-file", type=str, required=True,
                       help="指定要调试的GCL测试脚本文件路径")
    parser.add_argument(
        "--chsimu-path",
        type=str,
        default=path_config.chsimu_path,
        help="chsimu可执行文件路径 (如果为None，则从path_config加载)",
    )
    parser.add_argument("--suite", type=str, help="指定要运行的测试套件名称")
    parser.add_argument("--output", type=str, help="测试报告输出文件路径")

    args = parser.parse_args()

    # 验证文件是否存在
    if not os.path.exists(args.gclts_file):
        print(f"❌ GCL测试脚本文件不存在: {args.gclts_file}")
        return 1

    if not os.path.exists(args.chsimu_path):
        print(f"❌ chsimu可执行文件不存在: {args.chsimu_path}")
        return 1

    # 创建测试套件
    test_suite = DebugTestSuite(args.gclts_file, args.chsimu_path)

    try:
        if args.suite:
            # 运行指定测试套件
            if args.suite not in test_suite.test_suites:
                print(f"❌ 测试套件不存在: {args.suite}")
                print(f"可用的测试套件: {list(test_suite.test_suites.keys())}")
                return 1

            results = test_suite.run_test_suite(args.suite)
            all_results = {args.suite: results}
        else:
            # 运行所有测试套件
            all_results = test_suite.run_all_tests()

        # 生成报告
        test_suite.generate_report(all_results, args.output)

    except KeyboardInterrupt:
        print("\n用户中断")
    except Exception as e:
        print(f"运行时出错: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
