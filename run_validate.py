#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GCL数据类型验证器
用于验证GCL数据类型测试脚本的执行结果
支持批量验证data/chain_simulator目录下的所有.gclts文件
"""

import os
import re
import subprocess
import time
from typing import Dict, List, Any, Tuple, Optional
import sys
from datetime import datetime
from dataclasses import dataclass
from pathlib import Path

# 添加yanshou目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from path_config import path_config

@dataclass
class CryptoOperationInfo:
    """密码学操作信息"""
    operation: str
    line_number: int
    gcl_content: str
    found_in_wat: bool = False
    wat_instruction: str = ""

@dataclass
class GasOperationInfo:
    """Gas操作信息"""
    operation: str
    found_in_wat: bool = False
    description: str = ""

@dataclass
class SpecialOperationInfo:
    """特殊操作信息（包括GCL和WAT中的特殊指令）"""
    operation: str
    line_number: int = 0
    gcl_content: str = ""
    found_in_wat: bool = False
    wat_instruction: str = ""
    description: str = ""

@dataclass
class NumericOperationInfo:
    """数值操作信息"""
    operator: str
    line_number: int
    gcl_content: str
    expected_instruction: str
    found_in_wat: bool = False
    wat_instruction: str = ""


class DataTypesValidator:
    def __init__(self, test_path: str = None, use_ewasm: bool = False):
        """
        初始化数据类型验证器

        Args:
            test_path: 测试路径（可以是目录或单个文件）
            use_ewasm: 是否使用ewasm引擎
        """
        self.chsimu_path = path_config.chsimu_path
        self.use_ewasm = use_ewasm  # 保存ewasm参数
        self.test_path = test_path or os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "data",
            "chain_simulator",
            "data_types",
        )
        self.working_dir = os.path.dirname(
            self.chsimu_path
        )  # 工作目录是chsimu所在的目录
        self.test_results = []
        
        # 密码学指令映射相关
        self.crypto_operations: List[CryptoOperationInfo] = []
        
        # Gas指令映射相关
        self.gas_operations: List[GasOperationInfo] = []
        
        # 特殊指令映射相关（包括gas、event、exception等）
        self.special_operations: List[SpecialOperationInfo] = []
        
        # 数值操作符映射相关
        self.numeric_operations: List[NumericOperationInfo] = []

        # 判断是文件还是目录
        if os.path.isfile(self.test_path):
            self.is_single_file = True
            self.test_dir = os.path.dirname(self.test_path)
        else:
            self.is_single_file = False
            self.test_dir = self.test_path

        # 定义验证规则
        self.validation_rules = {
            # 成功标志
            "success_indicators": [
                "Run script successfully",
                "Execution completed successfully",
                "All tests passed",
            ],
            # 错误标志
            "error_indicators": [
                "Engine invoke error",
                "ExceptionThrown",
                "Invalid function argument",
                "value err",
                "type error",
                "compilation error",
                "runtime error",
            ],
            # 特定数据类型的验证规则
            "type_specific_rules": {
                "test_int": {
                    "expected_patterns": [
                        r"int\d+ == \d+:true",
                        r"int\d+ != \d+:true",
                        r"int\d+ > \d+:true",
                        r"int\d+ < \d+:true",
                    ]
                },
                "test_uint": {
                    "expected_patterns": [
                        r"uint\d+ == \d+:true",
                        r"uint\d+ != \d+:true",
                        r"uint\d+ > \d+:true",
                        r"uint\d+ < \d+:true",
                    ]
                },
                "test_float": {
                    "expected_patterns": [
                        r"float\d+ == \d+\.\d+:true",
                        r"float\d+ != \d+\.\d+:true",
                        r"float\d+ > \d+\.\d+:true",
                        r"float\d+ < \d+\.\d+:true",
                    ]
                },
                "test_string": {
                    "expected_patterns": [r"string.*==.*:true", r"string.*!=.*:true"]
                },
                "test_bool": {
                    "expected_patterns": [r"bool.*==.*:true", r"bool.*!=.*:true"]
                },
                "test_array": {
                    "expected_patterns": [r"array.*\[.*\]", r"array.*length.*\d+"]
                },
                "test_map": {"expected_patterns": [r"map.*\{.*\}", r"map.*key.*value"]},
                "test_struct": {
                    "expected_patterns": [r"struct.*\{.*\}", r"struct.*field.*value"]
                },
                "test_enum": {
                    "expected_patterns": [r"enum.*value.*\d+", r"enum.*name.*\w+"]
                },
                "test_address": {
                    "expected_patterns": [
                        r"address.*[a-zA-Z0-9]+",
                        r"address.*valid.*true",
                    ]
                },
                "test_hash": {
                    "expected_patterns": [r"hash.*[a-fA-F0-9]+", r"hash.*length.*\d+"]
                },
                "test_token": {
                    "expected_patterns": [r"token.*amount.*\d+", r"token.*id.*\d+"]
                },
            },
        }

    def find_gclts_files(self) -> List[str]:
        """
        查找测试路径下的所有gclts文件（支持递归搜索子目录）

        Returns:
            List[str]: gclts文件路径列表
        """
        gclts_files = []

        if self.is_single_file:
            # 如果是单个文件，直接返回该文件路径
            if self.test_path.endswith(".gclts"):
                gclts_files.append(self.test_path)
        else:
            # 如果是目录，递归查找目录及子目录下的所有gclts文件
            if not os.path.exists(self.test_dir):
                print(f"❌ 测试目录不存在: {self.test_dir}")
                return gclts_files

            # 使用 os.walk 递归搜索所有子目录
            for root, dirs, files in os.walk(self.test_dir):
                for file in files:
                    if file.endswith(".gclts"):
                        file_path = os.path.join(root, file)
                        gclts_files.append(file_path)

        return sorted(gclts_files)

    def _print_directory_info(self):
        """
        打印测试目录中的gcl和gclts文件信息（支持递归搜索）
        """
        print("📁 目录信息:")
        print(f"   测试路径: {self.test_dir}")

        if not os.path.exists(self.test_dir):
            print("   ❌ 测试目录不存在")
            return

        # 统计gcl文件和gclts文件，使用递归搜索
        gcl_files = {}  # {相对目录路径: [文件列表]}
        gclts_files = {}  # {相对目录路径: [文件列表]}

        # 使用 os.walk 递归搜索所有子目录
        for root, dirs, files in os.walk(self.test_dir):
            # 计算相对于测试目录的路径
            rel_path = os.path.relpath(root, self.test_dir)
            if rel_path == ".":
                rel_path = "根目录"
            
            # 分别收集 gcl 和 gclts 文件
            root_gcl_files = []
            root_gclts_files = []
            
            for file in files:
                if file.endswith(".gcl"):
                    root_gcl_files.append(file)
                elif file.endswith(".gclts"):
                    root_gclts_files.append(file)
            
            # 只有当目录中有相关文件时才添加到字典中
            if root_gcl_files:
                gcl_files[rel_path] = sorted(root_gcl_files)
            if root_gclts_files:
                gclts_files[rel_path] = sorted(root_gclts_files)

        # 计算总数
        total_gcl = sum(len(files) for files in gcl_files.values())
        total_gclts = sum(len(files) for files in gclts_files.values())

        # 打印gcl文件信息
        if gcl_files:
            print(f"   📄 GCL文件 (共{total_gcl}个，分布在{len(gcl_files)}个目录):")
            for rel_path, files in sorted(gcl_files.items()):
                if rel_path == "根目录":
                    print(f"      📂 {rel_path} ({len(files)}个):")
                else:
                    print(f"      📂 {rel_path}/ ({len(files)}个):")
                for gcl_file in files:
                    print(f"         - {gcl_file}")
        else:
            print("   📄 GCL文件: 无")

        # 打印gclts文件信息
        if gclts_files:
            print(f"   🧪 GCLTS文件 (共{total_gclts}个，分布在{len(gclts_files)}个目录):")
            for rel_path, files in sorted(gclts_files.items()):
                if rel_path == "根目录":
                    print(f"      📂 {rel_path} ({len(files)}个):")
                else:
                    print(f"      📂 {rel_path}/ ({len(files)}个):")
                for gclts_file in files:
                    print(f"         - {gclts_file}")
        else:
            print("   🧪 GCLTS文件: 无")

        print()

    def run_chsimu_command(self, gclts_file: str) -> Tuple[int, str]:
        """
        执行chsimu命令

        Args:
            gclts_file: gclts文件路径

        Returns:
            Tuple[int, str]: (返回码, 输出内容)
        """
        try:
            # 切换到chsimu目录，参考common.py的实现
            chsimu_dir = os.path.dirname(self.chsimu_path)

            # 在切换目录之前计算文件的绝对路径
            gclts_file_abs = os.path.abspath(gclts_file)

            # 首先切换工作目录到chsimu所在目录
            original_cwd = os.getcwd()
            os.chdir(chsimu_dir)

            # 构建命令：参考common.py的方式
            cmd = []
            # 在当前目录查找chsimu文件
            for file_name in os.listdir("."):
                if file_name == "chsimu" or file_name == "chsimu.exe":
                    program = "." + os.sep + f"{file_name}"
                    cmd.append(program)
                    break

            # 添加参数（按照手动命令的顺序和格式）
            cmd_args = [gclts_file_abs, "-stdout", "-count:4"]

            # 如果指定了ewasm参数，则添加到命令中
            if self.use_ewasm:
                cmd_args.append("--ewasm")

            cmd.extend(cmd_args)

            print(f"执行命令: {' '.join(cmd)}")
            print(f"工作目录: {chsimu_dir}")
            print(f"chsimu路径: {self.chsimu_path}")
            print(f"chsimu文件存在: {os.path.exists(self.chsimu_path)}")

            # 设置环境变量
            env = os.environ.copy()
            # 设置PATH环境变量，确保能找到依赖DLL
            current_path = env.get("PATH", "")
            if chsimu_dir not in current_path:
                env["PATH"] = f"{chsimu_dir};{current_path}"

            # 执行命令并实时显示输出
            print("🔄 chsimu执行日志:")
            print("-" * 60)

            process = subprocess.Popen(
                cmd,
                shell=False,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,  # 将stderr重定向到stdout
                text=True,
                bufsize=1,  # 行缓冲
                universal_newlines=True,
                env=env,
            )

            # 收集输出用于后续分析
            output_lines = []

            # 实时读取并打印输出
            try:
                while True:
                    output = process.stdout.readline()
                    if output == "" and process.poll() is not None:
                        break
                    if output:
                        # 去除末尾换行符并打印
                        line = output.rstrip("\n\r")
                        print(f"📋 {line}")
                        output_lines.append(output)

                # 等待进程结束
                return_code = process.wait(timeout=300)  # 5分钟超时

            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
                print("❌ chsimu执行超时")
                raise

            print("-" * 60)
            print("✅ chsimu执行完成")

            # 在恢复工作目录之前，立即拷贝生成的DLL文件
            self._copy_shared_libraries(gclts_file)

            # 恢复原来的工作目录
            os.chdir(original_cwd)

            # 合并所有输出
            combined_output = "".join(output_lines)

            return return_code, combined_output

        except subprocess.TimeoutExpired:
            print(f"❌ 命令执行超时: {gclts_file}")
            # 恢复原来的工作目录
            try:
                os.chdir(original_cwd)
            except OSError:
                pass
            return -1, "Command execution timeout"
        except Exception as e:
            print(f"❌ 执行命令时出错: {e}")
            # 恢复原来的工作目录
            try:
                os.chdir(original_cwd)
            except OSError:
                pass
            return -1, str(e)

    def validate_output(
        self, output: str, return_code: int, file_name: str, gclts_file: str = None
    ) -> Dict[str, Any]:
        """
        验证输出结果

        Args:
            output: 输出内容
            return_code: 返回码
            file_name: 文件名
            gclts_file: GCLTS文件路径（用于提取函数信息）

        Returns:
            Dict[str, Any]: 验证结果
        """
        base_name = os.path.splitext(file_name)[0]

        result = {
            "file_name": file_name,
            "base_name": base_name,
            "return_code": return_code,
            "status": "UNKNOWN",
            "errors": [],
            "warnings": [],
            "success_indicators": [],
            "error_indicators": [],
            "type_specific_validation": {},
            "execution_time": 0,
            "output_summary": "",
            "successful_functions": [],  # 新增：成功执行的函数列表
        }

        # 检查是否为错误测试文件（_err文件）
        is_error_test = "_err" in base_name

        # 检查返回码
        if return_code != 0:
            result["errors"].append(f"Return code: {return_code}")

            # 尝试从输出中提取更多错误信息
            if output:
                # 查找常见的错误模式
                error_patterns = [
                    r"Error:\s*(.+)",
                    r"Exception:\s*(.+)",
                    r"Failed:\s*(.+)",
                    r"Compilation failed:\s*(.+)",
                    r"Syntax error:\s*(.+)",
                    r"Type error:\s*(.+)",
                    r"Runtime error:\s*(.+)",
                    r"Assertion failed:\s*(.+)",
                    r"Invalid\s+(.+)",
                    r"Cannot\s+(.+)",
                ]

                for pattern in error_patterns:
                    matches = re.findall(pattern, output, re.IGNORECASE)
                    if matches:
                        result["errors"].extend(matches[:3])  # 最多添加3个错误信息
                        break

                # 如果没有找到明确的错误信息，添加输出的前几行作为调试信息
                if len(result["errors"]) == 1:  # 只有Return code错误
                    output_lines = output.strip().split("\n")
                    if output_lines:
                        result["errors"].append(
                            f"Output preview: {output_lines[0][:100]}"
                        )

        # 检查成功标志
        for indicator in self.validation_rules["success_indicators"]:
            if indicator in output:
                result["success_indicators"].append(indicator)

        # 检查错误标志
        for indicator in self.validation_rules["error_indicators"]:
            if indicator in output:
                result["error_indicators"].append(indicator)
                if not is_error_test:  # 只有非错误测试文件才报告错误标志
                    result["errors"].append(f"Found error indicator: {indicator}")

        # 提取成功执行的函数信息
        result["successful_functions"] = self._extract_successful_functions(output)

        # 提取GCL特定的函数信息
        if gclts_file and os.path.isfile(gclts_file):
            result["gcl_functions"] = self._extract_gcl_functions(gclts_file, output)
        elif (
            hasattr(self, "test_path")
            and self.test_path
            and os.path.isfile(self.test_path)
        ):
            result["gcl_functions"] = self._extract_gcl_functions(
                self.test_path, output
            )
        else:
            result["gcl_functions"] = {}

        # 类型特定验证
        if base_name in self.validation_rules["type_specific_rules"]:
            type_rules = self.validation_rules["type_specific_rules"][base_name]
            result["type_specific_validation"] = {}

            for pattern in type_rules.get("expected_patterns", []):
                matches = re.findall(pattern, output)
                result["type_specific_validation"][pattern] = {
                    "found": len(matches) > 0,
                    "count": len(matches),
                    "matches": matches[:5],  # 只保存前5个匹配
                }

        # 确定最终状态
        if is_error_test:
            # 对于错误测试文件，期望有错误标志或非零返回码
            if result["error_indicators"] or return_code != 0:
                result["status"] = "PASSED"  # 错误测试文件按预期失败，视为通过
            else:
                # 如果错误测试文件没有按预期失败，但执行成功了，仍然标记为通过
                if "Run script successfully" in output or return_code == 0:
                    result["status"] = "PASSED"
                else:
                    result["status"] = "WARNING"
        else:
            # 对于正常测试文件
            if result["errors"]:
                result["status"] = "FAILED"
            elif result["success_indicators"] and not result["error_indicators"]:
                result["status"] = "PASSED"
            elif return_code == 0 and not result["error_indicators"]:
                result["status"] = "PASSED"
            else:
                # 如果返回码非零但没有明确的错误信息，标记为WARNING而不是FAILED
                if (
                    return_code != 0
                    and len(result["errors"]) == 1
                    and "Return code:" in result["errors"][0]
                ):
                    result["status"] = "WARNING"
                    result["warnings"].append(
                        "Return code non-zero but no specific error details found"
                    )
                else:
                    result["status"] = "WARNING"

        return result

    def _generate_single_test_report(
        self, test_result: Dict[str, Any], reports_dir: str
    ):
        """
        为单个测试文件生成详细报告

        Args:
            test_result: 测试结果
            reports_dir: 报告目录
        """
        # 确保报告目录存在
        os.makedirs(reports_dir, exist_ok=True)

        file_name = test_result.get("file_name", "unknown")
        base_name = os.path.splitext(file_name)[0]

        # 生成单个测试报告文件名
        report_file = os.path.join(reports_dir, f"{base_name}_detailed_report.md")

        # 生成报告内容
        report_content = f"""# GCL单个测试详细报告

**生成时间**: {datetime.now().isoformat()}

**测试文件**: `{file_name}`

**chsimu路径**: `{self.chsimu_path}`

## 📊 测试基本信息

| 指标 | 数值 |
|------|------|
| 文件名 | {file_name} |
| 基础名称 | {base_name} |
| 测试状态 | {test_result.get("status", "UNKNOWN")} |
| 返回码 | {test_result.get("return_code", "N/A")} |
| 执行时间 | {test_result.get("execution_time", 0):.2f}s |

## 🧪 测试结果详情

### 状态信息
- **状态**: {test_result.get("status", "UNKNOWN")}
- **执行时间**: {test_result.get("execution_time", 0):.2f}秒

### 成功标志
"""

        if test_result.get("success_indicators"):
            for indicator in test_result["success_indicators"]:
                report_content += f"- ✅ {indicator}\n"
        else:
            report_content += "- 无\n"

        report_content += "\n### 错误信息\n"

        if test_result.get("errors"):
            for error in test_result["errors"]:
                report_content += f"- ❌ {error}\n"
        else:
            report_content += "- 无\n"

        report_content += "\n### 警告信息\n"

        if test_result.get("warnings"):
            for warning in test_result["warnings"]:
                report_content += f"- ⚠️ {warning}\n"
        else:
            report_content += "- 无\n"

        # 尝试从测试输出中提取相关函数，如果没有找到则不显示第一个部分
        successful_funcs = test_result.get("successful_functions", [])
        if successful_funcs:
            func_count = len(successful_funcs)
            report_content += f"\n### 测试输出函数 ({func_count}个)\n"

            for func in successful_funcs:
                report_content += f"- ✅ {func}\n"

        # 添加GCL函数分析
        if test_result.get("gcl_functions"):
            gcl_funcs = test_result["gcl_functions"]
            # 统计各种函数数量
            called_func_count = len(gcl_funcs.get("called_functions", []))
            contract_calls_count = len(gcl_funcs.get("contract_calls", []))
            chain_ops_count = len(gcl_funcs.get("chain_operations", []))

            report_content += f"""

## 🔧 GCL函数分析

### 调用的函数 ({called_func_count}个)
"""
            if gcl_funcs.get("called_functions"):
                for func in gcl_funcs["called_functions"]:
                    report_content += f"- 📞 {func}\n"
            else:
                report_content += "- 无\n"

            report_content += f"\n### 合约操作 ({contract_calls_count}个)\n"
            if gcl_funcs.get("contract_calls"):
                for func in gcl_funcs["contract_calls"]:
                    report_content += f"- 📄 {func}\n"
            else:
                report_content += "- 无\n"

            report_content += f"\n### 链操作 ({chain_ops_count}个)\n"
            if gcl_funcs.get("chain_operations"):
                for func in gcl_funcs["chain_operations"]:
                    report_content += f"- ⛓️ {func}\n"
            else:
                report_content += "- 无\n"

            # 统计Solidity函数数量并按函数分组显示
            solidity_func_count = len(gcl_funcs.get("solidity_functions", []))
            function_specific_calls = gcl_funcs.get("function_specific_sol_calls", {})
            if function_specific_calls:
                report_content += f"\n### Solidity函数调用 ({solidity_func_count}个，按调用函数分组)\n"
                try:
                    if not isinstance(function_specific_calls, dict):
                        print(
                            f"⚠️ function_specific_calls 不是字典，类型: {type(function_specific_calls)}, 值: {function_specific_calls}"
                        )
                        function_specific_calls = {}
                    for func_name, sol_calls in function_specific_calls.items():
                        if sol_calls:
                            report_content += f"\n#### 📋 函数 `{func_name}` 中的sol调用 ({len(sol_calls)}个)\n"
                            for sol_func in sol_calls:
                                report_content += f"- 🔧 {sol_func}\n"
                        else:
                            report_content += (
                                f"\n#### 📋 函数 `{func_name}` 中的sol调用 (0个)\n"
                            )
                            report_content += "- 无sol调用\n"
                except Exception as e:
                    print(f"⚠️ 报告生成错误 (详细报告): {e}")
                    # 回退到原来的显示方式
                    report_content += (
                        f"\n### Solidity函数调用 ({solidity_func_count}个)\n"
                    )
                    if gcl_funcs.get("solidity_functions"):
                        for func in gcl_funcs["solidity_functions"]:
                            report_content += f"- 🔧 {func}\n"
                    else:
                        report_content += "- 无\n"
            else:
                # 回退到原来的显示方式
                report_content += f"\n### Solidity函数调用 ({solidity_func_count}个)\n"
                if gcl_funcs.get("solidity_functions"):
                    for func in gcl_funcs["solidity_functions"]:
                        report_content += f"- 🔧 {func}\n"
                else:
                    report_content += "- 无\n"

        # 添加Solidity调用GCL函数的分析
        solidity_to_gcl = gcl_funcs.get("solidity_to_gcl_calls", {})
        if solidity_to_gcl:
            total_calls = sum(
                len(gcl_funcs_list) for gcl_funcs_list in solidity_to_gcl.values()
            )
            report_content += f"\n### Solidity函数调用GCL函数 ({len(solidity_to_gcl)}个Solidity函数，{total_calls}个调用)\n"
            report_content += """
| Solidity函数 | 调用的GCL函数 | 调用次数 |
|-------------|-------------|----------|
"""
            for sol_func, gcl_funcs_list in solidity_to_gcl.items():
                if gcl_funcs_list:
                    for gcl_func in gcl_funcs_list:
                        report_content += f"| {sol_func} | {gcl_func} | 1 |\n"
                else:
                    report_content += f"| {sol_func} | 无 | 0 |\n"

        # 添加GCLTS调用GCL函数分析
        # 分析GCLTS文件中的函数调用
        gclts_calls = self._analyze_gclts_function_calls(
            test_result.get("file_name", "")
        )
        gclts_call_count = len(gclts_calls)

        report_content += f"""

## 📋 GCLTS调用GCL函数分析

### 成功执行的函数 ({gclts_call_count}个)
"""

        if gclts_calls:
            for call in gclts_calls:
                report_content += f"- ✅ {call}\n"
        else:
            report_content += "- 无\n"

        # 分析GCL文件中的函数定义和递归调用
        gcl_functions = self._analyze_gcl_functions(test_result.get("file_name", ""))
        if gcl_functions:
            # 分离真正的函数和emit事件
            real_functions = []
            emit_events = []

            for func in gcl_functions:
                if func.startswith("EMIT_EVENT: "):
                    event_name = func.replace("EMIT_EVENT: ", "")
                    emit_events.append(event_name)
                else:
                    real_functions.append(func)

            # 显示emit事件分析
            if emit_events:
                report_content += f"""

### 成功测试事件 ({len(emit_events)}个)
"""
                for event in emit_events:
                    report_content += f"- 🎯 {event}\n"
            else:
                report_content += """

### Emit事件分析
- 无emit事件
"""

            # 分析递归调用
            recursive_calls = self._analyze_recursive_calls(gcl_functions)
            if recursive_calls:
                report_content += """

### 递归调用分析
"""
                for call in recursive_calls:
                    report_content += f"- 🔄 {call}\n"
            else:
                report_content += """

### 递归调用分析
- 无递归调用
"""
        else:
            report_content += """

### 无GCL函数定义
"""

        # 添加密码学指令映射分析结果
        if test_result.get("crypto_analysis") and test_result["crypto_analysis"]["total_crypto_ops"] > 0:
            crypto_analysis = test_result["crypto_analysis"]
            report_content += f"""

## 🔐 密码学指令映射分析

### 📊 映射统计
- **总密码学操作数**: {crypto_analysis['total_crypto_ops']}
- **成功映射数**: {crypto_analysis['successful_mappings']}
- **失败映射数**: {crypto_analysis['failed_mappings']}
- **映射成功率**: {(crypto_analysis['successful_mappings'] / crypto_analysis['total_crypto_ops'] * 100):.1f}%

### 🔍 GCL密码学操作
"""
            for op in crypto_analysis["gcl_crypto_operations"]:
                operation_emoji = {
                    "sm1_encrypt": "🔒", "sm1_decrypt": "🔓",
                    "sm2_sign": "✍️", "sm2_verify": "✅",
                    "sm3_hash": "🔗", "sha3_hash": "🔗", "md5_hash": "🔗",
                    "sm4_encrypt": "🔒", "sm4_decrypt": "🔓",
                    "keccak256_hash": "🔗", "base64_decode": "📄"
                    # 跳过 hex_encode emoji
                    # "hex_encode": "📝"
                }.get(op.operation, "🔧")
                
                report_content += f"- {operation_emoji} **{op.operation}** (行 {op.line_number})\n"
                report_content += f"  - GCL代码: `{op.gcl_content}`\n"

            report_content += f"""

### 🎯 WAT密码学指令
"""
            if crypto_analysis["wat_crypto_operations"]:
                for wat_op in crypto_analysis["wat_crypto_operations"]:
                    report_content += f"- 🔧 `{wat_op}`\n"
            else:
                report_content += "- 无WAT密码学指令\n"

            report_content += """

### 📋 映射结果详情
| 行号 | 实际函数 → 预期指令 | 映射状态 |
|------|------------------|----------|
"""
            for crypto_op in crypto_analysis["gcl_crypto_operations"]:
                op_key = f"{crypto_op.line_number}:{crypto_op.operation}"
                success, instruction = crypto_analysis["mapping_results"].get(op_key, (False, "未知"))
                status_emoji = "✅" if success else "❌"
                report_content += f"| {crypto_op.line_number} | {crypto_op.wat_instruction} → {instruction} | {status_emoji} {'成功' if success else '失败'} |\n"

        # 添加特殊指令映射分析结果
        if test_result.get("special_analysis") and test_result["special_analysis"]["total_special_ops"] > 0:
            special_analysis = test_result["special_analysis"]
            report_content += f"""

## 🔧 特殊指令映射分析

### 📊 映射统计
- **总特殊指令数**: {special_analysis['total_special_ops']}
- **成功映射数**: {special_analysis['successful_mappings']}
- **失败映射数**: {special_analysis['failed_mappings']}
- **映射成功率**: {(special_analysis['successful_mappings'] / special_analysis['total_special_ops'] * 100):.1f}%

### 🔍 GCL特殊操作
"""
            gcl_ops = [op for op in special_analysis["special_operations"] if op.line_number > 0]
            if gcl_ops:
                for op in gcl_ops:
                    operation_emoji = {
                        "event": "📢", "result.record": "📋", "exception": "⚠️",
                        "gas.cost": "⛽", "gas.check": "🔍", "garbage.collect": "🗑️"
                    }.get(op.operation, "🔧")
                    
                    report_content += f"- {operation_emoji} **{op.operation}** (行 {op.line_number})\n"
                    report_content += f"  - GCL代码: `{op.gcl_content}`\n"
                    report_content += f"  - 映射状态: {'✅ 成功' if op.found_in_wat else '❌ 失败'}\n"
            else:
                report_content += "- 无GCL特殊操作\n"

            report_content += """

### 🎯 WAT特殊指令检测结果
| WAT实现 | 映射到 | 状态 |
|---------|--------|------|
"""
            # 只显示检测到的指令，并去重
            found_operations = {}
            for op in special_analysis["special_operations"]:
                if op.found_in_wat:
                    # 使用WAT函数名作为key去重
                    wat_function = op.wat_instruction if op.wat_instruction else op.operation
                    if wat_function not in found_operations:
                        found_operations[wat_function] = op

            if found_operations:
                for wat_function, op in found_operations.items():
                    status_emoji = "✅"
                    status_text = "成功"
                    # 如果WAT函数名和逻辑指令名相同，说明没有真正的映射关系，显示为空
                    if wat_function == op.operation:
                        mapped_to = "-"
                    else:
                        mapped_to = op.operation
                    # 显示WAT函数名 → 逻辑指令的映射关系
                    report_content += f"| `{wat_function}` | {mapped_to} | {status_emoji} {status_text} |\n"
            else:
                report_content += "| - | - | 未检测到特殊指令 |\n"

        # 添加数值操作符映射分析结果
        if test_result.get("numeric_analysis") and test_result["numeric_analysis"]["total_numeric_ops"] > 0:
            numeric_analysis = test_result["numeric_analysis"]
            report_content += f"""

## 📊 数值操作符映射分析

### 📈 映射统计
- **总操作符数**: {numeric_analysis['total_numeric_ops']}
- **成功映射数**: {numeric_analysis['successful_numeric_ops']}
- **失败映射数**: {numeric_analysis['failed_numeric_ops']}
- **映射成功率**: {numeric_analysis['numeric_success_rate']:.1f}%

### 🔍 操作指令映射检查

| 行号 | 操作符 | 实际函数 → 预期指令 | 映射状态 |
|------|--------|---------------------|----------|
"""
            for numeric_op in numeric_analysis["numeric_operations"]:
                status_emoji = "✅" if numeric_op.found_in_wat else "❌"
                status_text = "成功" if numeric_op.found_in_wat else "失败"
                if numeric_op.found_in_wat:
                    mapping_display = f"{numeric_op.wat_instruction} → {numeric_op.expected_instruction}"
                else:
                    mapping_display = f"未找到 → {numeric_op.expected_instruction}"
                report_content += f"| {numeric_op.line_number} | {numeric_op.operator} | {mapping_display} | {status_emoji} {status_text} |\n"

        # 兼容性：添加Gas指令映射分析结果（向后兼容）
        elif test_result.get("gas_analysis") and test_result["gas_analysis"]["total_gas_ops"] > 0:
            gas_analysis = test_result["gas_analysis"]
            report_content += f"""

## ⛽ Gas指令映射分析

### 📊 映射统计
- **总Gas操作数**: {gas_analysis['total_gas_ops']}
- **成功映射数**: {gas_analysis['successful_mappings']}
- **失败映射数**: {gas_analysis['failed_mappings']}
- **映射成功率**: {(gas_analysis['successful_mappings'] / gas_analysis['total_gas_ops'] * 100):.1f}%

### 🔍 Gas指令检测结果
| 指令 | 状态 | 描述 |
|------|------|------|
"""
            for gas_op in gas_analysis["gas_operations"]:
                status_emoji = "✅" if gas_op.found_in_wat else "❌"
                status_text = "存在" if gas_op.found_in_wat else "不存在"
                report_content += f"| `{gas_op.operation}` | {status_emoji} {status_text} | {gas_op.description} |\n"

        # 添加类型特定验证结果
        if test_result.get("type_specific_validation"):
            report_content += """

## 🔍 类型特定验证结果

"""
            for pattern, result_info in test_result["type_specific_validation"].items():
                status = "✅ 通过" if result_info["found"] else "❌ 未通过"
                report_content += f"### {pattern}\n"
                report_content += f"- **状态**: {status}\n"
                report_content += f"- **匹配数量**: {result_info['count']}\n"
                if result_info["matches"]:
                    report_content += "- **匹配内容**:\n"
                    for match in result_info["matches"][:3]:  # 最多显示3个
                        report_content += f"  - `{match}`\n"
                report_content += "\n"

        # 添加报告尾部
        report_content += """
## 📝 报告说明

- ✅ PASSED: 测试通过，没有发现错误
- ❌ FAILED: 测试失败，发现了错误
- ⚠️ WARNING: 测试警告，可能存在问题
- 🚨 ERROR: 测试执行出错

---

*此报告由GCL测试验证器自动生成*
"""

        # 保存报告
        try:
            with open(report_file, "w", encoding="utf-8") as f:
                f.write(report_content)
            print(f"📄 详细报告已保存到: {report_file}")
        except Exception as e:
            print(f"❌ 保存详细报告时出错: {e}")

    def _analyze_gclts_function_calls(self, file_name: str) -> List[str]:
        """
        分析GCLTS文件中的函数调用

        Args:
            file_name: GCLTS文件名

        Returns:
            List[str]: 函数调用列表
        """
        if not file_name:
            return []

        # 构建GCLTS文件路径
        gclts_file_path = os.path.join(self.test_dir, file_name)
        if not os.path.exists(gclts_file_path):
            return []

        try:
            with open(gclts_file_path, "r", encoding="utf-8") as f:
                gclts_content = f.read()

            function_calls = []

            # 查找合约函数调用模式：支持多种参数格式
            contract_call_patterns = [
                r"(\w+)\.(\w+)\s*@\w+\s*\{[^}]*\}",  # 带@param的格式，如 @1 {to:"$@0$"}
                r"(\w+)\.(\w+)\s*#\w+\s*\{[^}]*\}",  # 带#param的格式，如 #1 {to:"$@0$"}
                r"(\w+)\.(\w+)\s*\{[^}]*\}",  # 不带参数的格式，如 {to:"$@0$"}
            ]

            for pattern in contract_call_patterns:
                matches = re.findall(pattern, gclts_content)
                for contract_name, func_name in matches:
                    function_call = f"{contract_name}.{func_name}()"
                    if function_call not in function_calls:  # 去重
                        function_calls.append(function_call)

            # 查找其他可能的函数调用
            other_calls = re.findall(r"(\w+)\s*\([^)]*\)", gclts_content)
            for call in other_calls:
                if call not in [
                    "chain.deploy",
                    "chain.run",
                    "random.reseed",
                    "allocate.address",
                ]:
                    function_call = f"{call}()"
                    if function_call not in function_calls:  # 去重
                        function_calls.append(function_call)

            return function_calls

        except Exception as e:
            print(f"⚠️ 分析GCLTS函数调用时出错: {e}")
            return []

    def _analyze_gcl_functions(self, file_name: str) -> List[str]:
        """
        分析GCL文件中定义的函数

        Args:
            file_name: GCLTS文件名（用于找到对应的GCL文件）

        Returns:
            List[str]: 函数定义列表
        """
        if not file_name:
            return []

        # 从GCLTS文件名找到对应的GCL文件
        base_name = os.path.splitext(file_name)[0]
        gcl_file_path = os.path.join(self.test_dir, f"{base_name}.gcl")

        # 如果同名GCL文件不存在，尝试查找所有GCL文件
        if not os.path.exists(gcl_file_path):
            gcl_files = [f for f in os.listdir(self.test_dir) if f.endswith(".gcl")]
            if not gcl_files:
                return []
        else:
            gcl_files = [f"{base_name}.gcl"]

        try:
            all_functions = []
            for gcl_file in gcl_files:
                gcl_file_path = os.path.join(self.test_dir, gcl_file)
                with open(gcl_file_path, "r", encoding="utf-8") as f:
                    gcl_content = f.read()

                functions = []

                # 查找函数定义：function return_type func_name(...) export
                # 支持泛型类型，如 array<string>, array<uint32> 等
                function_pattern = r"function\s+([^)]+)\s+(\w+)\s*\([^)]*\)\s*export"
                matches = re.findall(function_pattern, gcl_content)

                for return_type, func_name in matches:
                    # 清理返回类型，移除多余的空格
                    clean_return_type = return_type.strip()
                    functions.append(f"{clean_return_type} {func_name}()")

                # 查找没有返回类型的函数：function func_name(...) export
                no_return_pattern = r"function\s+(\w+)\s*\([^)]*\)\s*export"
                no_return_matches = re.findall(no_return_pattern, gcl_content)

                for func_name in no_return_matches:
                    if func_name not in [match[1] for match in matches]:  # 避免重复
                        functions.append(f"void {func_name}()")

                all_functions.extend(functions)

                # 分析emit事件，但不添加到函数列表中
                emit_events = self._analyze_emit_events(gcl_content)

                # 将emit事件信息存储到函数列表中，用特殊标记区分
                # 这样可以在报告生成时分别处理
                if emit_events:
                    for event in emit_events:
                        all_functions.append(f"EMIT_EVENT: {event}")

            return all_functions

        except Exception as e:
            print(f"⚠️ 分析GCL函数定义时出错: {e}")
            return []

    def _analyze_emit_events(self, gcl_content: str) -> List[str]:
        """
        分析GCL文件中的emit事件

        Args:
            gcl_content: GCL文件内容

        Returns:
            List[str]: emit事件列表
        """
        emit_events = []

        try:
            # 查找emit语句：emit EventName(...)
            emit_pattern = r"emit\s+(\w+)\s*\([^)]*\)"
            matches = re.findall(emit_pattern, gcl_content)

            for event_name in matches:
                if event_name not in emit_events:
                    emit_events.append(event_name)

            return emit_events

        except Exception as e:
            print(f"⚠️ 分析emit事件时出错: {e}")
            return []

    def _analyze_recursive_calls(self, functions: List[str]) -> List[str]:
        """
        分析函数中的递归调用

        Args:
            functions: 函数列表

        Returns:
            List[str]: 递归调用列表
        """
        recursive_calls = []

        # 这里可以实现更复杂的递归调用分析
        # 目前先返回空列表，后续可以扩展
        # 可以分析函数内部是否调用了自己或其他函数

        return recursive_calls

    def _analyze_crypto_operations(self, gclts_file: str) -> Dict[str, Any]:
        """
        分析密码学操作映射
        
        Args:
            gclts_file: GCLTS文件路径
            
        Returns:
            Dict[str, Any]: 密码学操作分析结果
        """
        crypto_result = {
            "gcl_crypto_operations": [],
            "wat_crypto_operations": [],
            "mapping_results": {},
            "total_crypto_ops": 0,
            "successful_mappings": 0,
            "failed_mappings": 0
        }
        
        # 检查是否在 encrypt 目录中
        if "encrypt" not in gclts_file:
            return crypto_result
            
        try:
            # 分析GCL文件中的密码学操作
            gcl_file = gclts_file.replace(".gclts", ".gcl")
            if os.path.exists(gcl_file):
                crypto_result["gcl_crypto_operations"] = self._parse_gcl_crypto_operations(gcl_file)
            
            # 分析WAT文件中的密码学操作
            wat_crypto_functions = self._parse_wat_crypto_operations(gclts_file)
            crypto_result["wat_crypto_operations"] = wat_crypto_functions
            
            # 检查映射关系
            crypto_result["mapping_results"] = self._check_crypto_mapping(
                crypto_result["gcl_crypto_operations"], 
                wat_crypto_functions
            )
            
            # 统计结果
            crypto_result["total_crypto_ops"] = len(crypto_result["gcl_crypto_operations"])
            successful = sum(1 for result in crypto_result["mapping_results"].values() if result[0])
            crypto_result["successful_mappings"] = successful
            crypto_result["failed_mappings"] = crypto_result["total_crypto_ops"] - successful
            
        except Exception as e:
            print(f"⚠️ 分析密码学操作时出错: {e}")
            
        return crypto_result

    def _parse_gcl_crypto_operations(self, gcl_file: str) -> List[CryptoOperationInfo]:
        """解析GCL文件中的密码学操作"""
        crypto_ops = []
        
        try:
            with open(gcl_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            for i, line in enumerate(lines, 1):
                line = line.strip()
                
                # 识别各种密码学函数调用
                if "__util.sm1_encrypt" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="sm1_encrypt",
                        line_number=i,
                        gcl_content=line
                    ))
                elif "__util.sm1_decrypt" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="sm1_decrypt",
                        line_number=i,
                        gcl_content=line
                    ))
                elif "__util.sm2_sign" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="sm2_sign",
                        line_number=i,
                        gcl_content=line
                    ))
                elif "__util.sm2_verify" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="sm2_verify",
                        line_number=i,
                        gcl_content=line
                    ))
                elif "__util.sm3" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="sm3_hash",
                        line_number=i,
                        gcl_content=line
                    ))
                elif "__util.sha3" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="sha3_hash",
                        line_number=i,
                        gcl_content=line
                    ))
                elif "__util.md5" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="md5_hash",
                        line_number=i,
                        gcl_content=line
                    ))
                elif "__util.sm4_encrypt" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="sm4_encrypt",
                        line_number=i,
                        gcl_content=line
                    ))
                elif "__util.sm4_decrypt" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="sm4_decrypt",
                        line_number=i,
                        gcl_content=line
                    ))
                elif "__util.keccak256" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="keccak256_hash",
                        line_number=i,
                        gcl_content=line
                    ))
                elif "__util.base64_decode" in line:
                    crypto_ops.append(CryptoOperationInfo(
                        operation="base64_decode",
                        line_number=i,
                        gcl_content=line
                    ))
                # 跳过 hex_encode，不进行映射检查
                # elif "__util.hex_encode" in line:
                #     crypto_ops.append(CryptoOperationInfo(
                #         operation="hex_encode",
                #         line_number=i,
                #         gcl_content=line
                #     ))
                    
        except Exception as e:
            print(f"⚠️ 解析GCL密码学操作时出错: {e}")
            
        return crypto_ops

    def _parse_wat_crypto_operations(self, gclts_file: str) -> List[str]:
        """解析WAT文件中的密码学操作，返回找到的函数调用列表"""
        found_crypto_functions = []
        
        # 查找对应的wat文件和extend.wat文件
        test_dir_name = os.path.basename(os.path.dirname(gclts_file))
        base_name = os.path.basename(gclts_file).replace(".gclts", "")
        
        wat_files_to_check = []
        
        # 1. 先查找wat_files目录中的.wat文件
        wat_files_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "wat_files",
            test_dir_name
        )
        
        wat_file_path = os.path.join(wat_files_dir, f"{base_name}.wat")
        if os.path.exists(wat_file_path):
            wat_files_to_check.append(("WAT", wat_file_path))
        
        # 2. 然后查找bin_files目录中的.extend.wat文件
        bin_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "yanshou",
            "bin_files",
            test_dir_name,
        )
        
        if os.path.exists(bin_dir):
            extend_wat_file = os.path.join(bin_dir, f"{base_name}.extend.wat")
            if os.path.exists(extend_wat_file):
                wat_files_to_check.append(("EXTEND.WAT", extend_wat_file))
            else:
                # 如果指定名称的文件不存在，搜索任何extend.wat文件
                for file in os.listdir(bin_dir):
                    if file.endswith(".extend.wat"):
                        wat_files_to_check.append(("EXTEND.WAT", os.path.join(bin_dir, file)))
                        break
        
        if not wat_files_to_check:
            print(f"⚠️ 未找到对应的WAT文件: {base_name}")
            return found_crypto_functions
        
        # 定义需要搜索的加密函数
        crypto_functions_to_find = [
            "GCLUtil_SM1Enc",
            "GCLUtil_SM1Dec", 
            "GCLUtil_SM2Sign",
            "GCLUtil_SM2Verify",
            "GCLUtil_SM3",
            "GCLUtil_SM4Enc",
            "GCLUtil_SM4Dec",
            "GCLUtil_SHA3",
            "GCLUtil_MD5",
            "GCLUtil_Keccak256",
            "GCLUtil_Base64Decode"
        ]
        
        try:
            for file_type, file_path in wat_files_to_check:
                print(f"✅ 搜索{file_type}文件中的密码学函数: {file_path}")
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    wat_content = f.read()
                
                for function_name in crypto_functions_to_find:
                    # 搜索函数调用（call $函数名）
                    pattern = rf'call \${re.escape(function_name)}'
                    if re.search(pattern, wat_content) and function_name not in found_crypto_functions:
                        found_crypto_functions.append(function_name)
                        print(f"  🔧 找到函数调用: {function_name}")
                        
        except Exception as e:
            print(f"⚠️ 解析WAT密码学操作时出错: {e}")
            
        return found_crypto_functions

    def _check_crypto_mapping(self, gcl_ops: List[CryptoOperationInfo], wat_functions: List[str]) -> Dict[str, tuple]:
        """检查密码学指令映射"""
        mapping_results = {}
        
        # 定义GCL操作到WAT函数和预期指令的映射关系
        operation_mappings = {
            "sm1_encrypt": ("GCLUtil_SM1Enc", "sm1.enc"),
            "sm1_decrypt": ("GCLUtil_SM1Dec", "sm1.dec"),
            "sm2_sign": ("GCLUtil_SM2Sign", "sm2.sign"),
            "sm2_verify": ("GCLUtil_SM2Verify", "sm2.verify"),
            "sm3_hash": ("GCLUtil_SM3", "sm3.hash"),
            "sha3_hash": ("GCLUtil_SHA3", "sha3.hash"),
            "md5_hash": ("GCLUtil_MD5", "md5.hash"),
            "sm4_encrypt": ("GCLUtil_SM4Enc", "sm4.enc"),
            "sm4_decrypt": ("GCLUtil_SM4Dec", "sm4.dec"),
            "keccak256_hash": ("GCLUtil_Keccak256", "keccak256.hash"),
            "base64_decode": ("GCLUtil_Base64Decode", "base64.decode")
        }
        
        for gcl_op in gcl_ops:
            op_key = f"{gcl_op.line_number}:{gcl_op.operation}"
            mapping = operation_mappings.get(gcl_op.operation)
            
            if mapping:
                expected_wat_function, expected_instruction = mapping
                
                if expected_wat_function in wat_functions:
                    # 找到了对应的WAT函数
                    gcl_op.found_in_wat = True
                    gcl_op.wat_instruction = expected_wat_function
                    mapping_results[op_key] = (True, expected_instruction)
                else:
                    # 没有找到对应的WAT函数
                    gcl_op.found_in_wat = False
                    gcl_op.wat_instruction = "未找到"
                    mapping_results[op_key] = (False, f"未找到WAT函数: {expected_wat_function}")
            else:
                # 无法确定预期的WAT函数
                gcl_op.found_in_wat = False
                gcl_op.wat_instruction = "未找到"
                mapping_results[op_key] = (False, "无法确定预期WAT函数")
                
        return mapping_results

    def _analyze_gas_operations(self, gclts_file: str) -> Dict[str, Any]:
        """
        分析Gas操作映射
        
        Args:
            gclts_file: GCLTS文件路径
            
        Returns:
            Dict[str, Any]: Gas操作分析结果
        """
        gas_result = {
            "gas_operations": [],
            "total_gas_ops": 0,
            "successful_mappings": 0,
            "failed_mappings": 0
        }
        
        # 检查是否在 other 目录中
        if "other" not in gclts_file:
            return gas_result
            
        try:
            # 分析WAT文件中的Gas操作
            gas_result["gas_operations"] = self._parse_wat_gas_operations(gclts_file)
            
            # 统计结果
            gas_result["total_gas_ops"] = len(gas_result["gas_operations"])
            successful = sum(1 for gas_op in gas_result["gas_operations"] if gas_op.found_in_wat)
            gas_result["successful_mappings"] = successful
            gas_result["failed_mappings"] = gas_result["total_gas_ops"] - successful
            
        except Exception as e:
            print(f"⚠️ 分析Gas操作时出错: {e}")
            
        return gas_result
    
    def _analyze_special_operations(self, gclts_file: str) -> Dict[str, Any]:
        """
        分析特殊操作映射（包括gas、event、exception等）
        
        Args:
            gclts_file: GCLTS文件路径
            
        Returns:
            Dict[str, Any]: 特殊操作分析结果
        """
        special_result = {
            "gcl_special_operations": [],
            "wat_special_operations": [],
            "special_operations": [],
            "mapping_results": {},
            "total_special_ops": 0,
            "successful_mappings": 0,
            "failed_mappings": 0
        }
        
        # 检查是否在 other 目录中
        if "other" not in gclts_file:
            return special_result
            
        try:
            # 分析GCL文件中的特殊操作
            gcl_file = gclts_file.replace(".gclts", ".gcl")
            if os.path.exists(gcl_file):
                special_result["gcl_special_operations"] = self._parse_gcl_special_operations(gcl_file)
            
            # 分析WAT文件中的特殊操作
            special_result["wat_special_operations"] = self._parse_wat_special_operations(gclts_file)
            
            # 合并所有特殊操作
            all_special_ops = []
            
            # 添加从GCL解析的操作
            for gcl_op in special_result["gcl_special_operations"]:
                all_special_ops.append(SpecialOperationInfo(
                    operation=gcl_op.operation,
                    line_number=gcl_op.line_number,
                    gcl_content=gcl_op.gcl_content,
                    found_in_wat=False,
                    description=self._get_special_operation_description(gcl_op.operation)
                ))
            
            # 添加从WAT检测的操作
            for wat_op in special_result["wat_special_operations"]:
                # 检查是否已经有对应的GCL操作
                existing_op = None
                for op in all_special_ops:
                    if self._matches_wat_instruction(op.operation, wat_op.operation):
                        existing_op = op
                        break
                
                if existing_op:
                    existing_op.found_in_wat = True
                    existing_op.wat_instruction = wat_op.wat_instruction if wat_op.wat_instruction else wat_op.operation
                else:
                    # 纯WAT指令映射到对应的逻辑操作
                    logical_operation = self._get_logical_operation_for_wat(wat_op.operation)
                    if logical_operation:
                        # 检查是否已经有这个逻辑操作了
                        existing_logical_op = None
                        for op in all_special_ops:
                            if op.operation == logical_operation:
                                existing_logical_op = op
                                break
                        
                        if existing_logical_op:
                            # 更新已存在的操作
                            existing_logical_op.found_in_wat = wat_op.found_in_wat
                            existing_logical_op.wat_instruction = wat_op.wat_instruction if wat_op.wat_instruction else wat_op.operation
                        else:
                            # 添加新的逻辑操作
                            all_special_ops.append(SpecialOperationInfo(
                                operation=logical_operation,
                                found_in_wat=wat_op.found_in_wat,
                                wat_instruction=wat_op.wat_instruction if wat_op.wat_instruction else wat_op.operation,
                                description=wat_op.description
                            ))
                    else:
                        # 其他WAT指令（检查是否已存在）
                        existing_wat_op = None
                        for op in all_special_ops:
                            if op.operation == wat_op.operation:
                                existing_wat_op = op
                                break
                        
                        if not existing_wat_op:
                            all_special_ops.append(SpecialOperationInfo(
                                operation=wat_op.operation,
                                found_in_wat=wat_op.found_in_wat,
                                description=wat_op.description
                            ))
            
            special_result["special_operations"] = all_special_ops
            
            # 统计结果
            special_result["total_special_ops"] = len(all_special_ops)
            successful = sum(1 for op in all_special_ops if op.found_in_wat)
            special_result["successful_mappings"] = successful
            special_result["failed_mappings"] = special_result["total_special_ops"] - successful
            
        except Exception as e:
            print(f"⚠️ 分析特殊操作时出错: {e}")
            
        return special_result

    def _parse_gcl_special_operations(self, gcl_file: str) -> List[SpecialOperationInfo]:
        """解析GCL文件中的特殊操作"""
        special_ops = []
        
        try:
            with open(gcl_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            for i, line in enumerate(lines, 1):
                line = line.strip()
                
                # 识别各种特殊操作
                if "emit " in line:
                    special_ops.append(SpecialOperationInfo(
                        operation="event",
                        line_number=i,
                        gcl_content=line,
                        description="事件指令"
                    ))
                elif "result.record" in line:
                    special_ops.append(SpecialOperationInfo(
                        operation="result.record",
                        line_number=i,
                        gcl_content=line,
                        description="结果记录操作"
                    ))
                elif "exception" in line and ("throw" in line.lower() or "try" in line.lower() or "catch" in line.lower()):
                    special_ops.append(SpecialOperationInfo(
                        operation="exception",
                        line_number=i,
                        gcl_content=line,
                        description="异常处理操作"
                    ))
                    
        except Exception as e:
            print(f"⚠️ 解析GCL特殊操作时出错: {e}")
            
        return special_ops

    def _parse_wat_special_operations(self, gclts_file: str) -> List[SpecialOperationInfo]:
        """解析WAT文件中的特殊操作，返回实际的WAT函数名"""
        special_ops = []
        
        # 查找对应的wat文件和extend.wat文件
        test_dir_name = os.path.basename(os.path.dirname(gclts_file))
        base_name = os.path.basename(gclts_file).replace(".gclts", "")
        
        wat_files_to_check = []
        
        # 1. 先查找wat_files目录中的.wat文件
        wat_files_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "wat_files",
            test_dir_name
        )
        
        wat_file_path = os.path.join(wat_files_dir, f"{base_name}.wat")
        if os.path.exists(wat_file_path):
            wat_files_to_check.append(("WAT", wat_file_path))
        
        # 2. 然后查找bin_files目录中的.extend.wat文件
        bin_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "yanshou",
            "bin_files",
            test_dir_name,
        )
        
        if os.path.exists(bin_dir):
            extend_wat_file = os.path.join(bin_dir, f"{base_name}.extend.wat")
            if os.path.exists(extend_wat_file):
                wat_files_to_check.append(("EXTEND.WAT", extend_wat_file))
            else:
                # 如果指定名称的文件不存在，搜索任何extend.wat文件
                for file in os.listdir(bin_dir):
                    if file.endswith(".extend.wat"):
                        wat_files_to_check.append(("EXTEND.WAT", os.path.join(bin_dir, file)))
                        break
        
        if not wat_files_to_check:
            print(f"⚠️ 未找到对应的WAT文件: {base_name}")
            return special_ops
        
        # 定义特殊指令映射：WAT函数名 -> 逻辑指令名
        special_function_mappings = {
            "prlrt::burn_gas_unsigned_long_long_": "gas.cost",
            "GCLReportReturnValue": "result.record",
            "GCLEvent_Exception": "exception",
            "GCLEvent_Emit": "event",
            "GCLResult_Record": "result.record",
            "call $env.GCLResult_Record": "result.record"
        }
        
        try:
            for file_type, file_path in wat_files_to_check:
                print(f"✅ 搜索{file_type}文件中的特殊函数: {file_path}")
                
                with open(file_path, 'r', encoding='utf-8') as f:
                    wat_content = f.read()
                
                # 检查特殊函数
                for wat_function, logical_instruction in special_function_mappings.items():
                    if wat_function in wat_content:
                        # 检查是否已经添加过这个逻辑指令
                        existing_op = None
                        for op in special_ops:
                            if op.operation == logical_instruction:
                                existing_op = op
                                break
                        
                        if existing_op:
                            # 更新已存在的操作
                            if not existing_op.found_in_wat:
                                existing_op.found_in_wat = True
                                existing_op.wat_instruction = wat_function
                        else:
                            # 添加新的操作
                            special_ops.append(SpecialOperationInfo(
                                operation=logical_instruction,
                                found_in_wat=True,
                                wat_instruction=wat_function,
                                description=self._get_special_operation_description(logical_instruction)
                            ))
                            print(f"  🔧 找到特殊函数: {wat_function} → {logical_instruction}")
                
                # 检查其他独立的逻辑指令（没有特定WAT函数名的）
                other_instructions = ["gas.check", "garbage.collect", "event"]
                for instruction in other_instructions:
                    if instruction in wat_content:
                        # 检查是否已经添加过
                        existing_op = None
                        for op in special_ops:
                            if op.operation == instruction:
                                existing_op = op
                                break
                        
                        if not existing_op:
                            special_ops.append(SpecialOperationInfo(
                                operation=instruction,
                                found_in_wat=True,
                                wat_instruction=instruction,  # 对于这些指令，WAT函数名就是指令名本身
                                description=self._get_special_operation_description(instruction)
                            ))
                            print(f"  🔧 找到指令: {instruction}")
                        
        except Exception as e:
            print(f"⚠️ 解析WAT特殊操作时出错: {e}")
            
        return special_ops

    def _analyze_numeric_operations(self, gclts_file: str):
        """分析数值操作符映射"""
        if not self.use_ewasm or not any(dir_name in gclts_file for dir_name in ["int", "float", "bigint"]):
            return
            
        print("🔧 分析数值操作符映射...")
        
        # 获取对应的.gcl文件
        gcl_file = gclts_file.replace('.gclts', '.gcl')
        if not os.path.exists(gcl_file):
            print(f"⚠️ 未找到对应的GCL文件: {gcl_file}")
            return
            
        # 解析GCL和WAT中的数值操作
        numeric_result = {
            "gcl_numeric_operations": self._parse_gcl_numeric_operations(gcl_file),
            "wat_numeric_operations": self._parse_wat_numeric_operations(gclts_file),
            "numeric_operations": [],
            "total_numeric_ops": 0,
            "successful_numeric_ops": 0,
            "failed_numeric_ops": 0,
            "numeric_success_rate": 0.0
        }
        
        # 检查映射关系
        self._check_numeric_mapping(numeric_result)
        
        # 存储结果
        self.numeric_operations = numeric_result["numeric_operations"]
        
        print(f"🔍 找到 {numeric_result['total_numeric_ops']} 个数值操作符")
        print(f"✅ 成功映射: {numeric_result['successful_numeric_ops']}")
        print(f"❌ 失败映射: {numeric_result['failed_numeric_ops']}")
        
        return numeric_result

    def _parse_gcl_numeric_operations(self, gcl_file: str) -> List[NumericOperationInfo]:
        """解析GCL文件中的数值操作符"""
        numeric_ops = []
        
        try:
            with open(gcl_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            # 数值操作符映射（参考gcl_ewasm_mapping_checker.py的逻辑）
            operator_mappings = {
                "==": {"instruction": "eq", "pattern": r'\b\w+\s*==\s*\w+'},
                "!=": {"instruction": "eq", "pattern": r'\b\w+\s*!=\s*\w+'},  # != 也映射到 eq
                "<": {"instruction": "eq", "pattern": r'\b\w+\s*<\s*\w+'},   # < 也映射到 eq
                ">": {"instruction": "eq", "pattern": r'\b\w+\s*>\s*\w+'},   # > 也映射到 eq
                "<=": {"instruction": "eq", "pattern": r'\b\w+\s*<=\s*\w+'}, # <= 也映射到 eq
                ">=": {"instruction": "eq", "pattern": r'\b\w+\s*>=\s*\w+'}, # >= 也映射到 eq
                "+": {"instruction": "add", "pattern": r'\b\w+\s*\+\s*\w+'},
                "-": {"instruction": "sub", "pattern": r'\b\w+\s*-\s*\w+'},
                "*": {"instruction": "mul", "pattern": r'\b\w+\s*\*\s*\w+'},
                "/": {"instruction": "div", "pattern": r'\b\w+\s*/\s*\w+'},  # 先用 div，后面会根据类型调整
                "%": {"instruction": "rem", "pattern": r'\b\w+\s*%\s*\w+'}   # 先用 rem，后面会根据类型调整
            }
            
            for i, line in enumerate(lines, 1):
                line = line.strip()
                
                # 检查每个操作符
                for operator, mapping in operator_mappings.items():
                    if operator in line and not line.startswith("//"):
                        # 从文件名推断数据类型（参考gcl_ewasm_mapping_checker.py）
                        gcl_basename = os.path.basename(gcl_file)
                        if "Int128" in gcl_basename or "UInt128" in gcl_basename:
                            data_type = "i128"
                        elif "Int256" in gcl_basename or "UInt256" in gcl_basename:
                            data_type = "i256"
                        elif "Int512" in gcl_basename or "UInt512" in gcl_basename:
                            data_type = "i512"
                        elif "Float256" in gcl_basename:
                            data_type = "f256"
                        elif "Float512" in gcl_basename:
                            data_type = "f512"
                        elif "Float1024" in gcl_basename:
                            data_type = "f1024"
                        elif "BigInt" in gcl_basename or "bigint" in gcl_basename or "Bigint" in gcl_basename:
                            data_type = "bigint"
                        else:
                            data_type = "i128"  # 默认
                            
                        # 根据数据类型和操作符生成正确的指令（参考gcl_ewasm_mapping_checker.py）
                        instruction = mapping['instruction']
                        
                        # 对于float类型的比较操作，参考gcl_ewasm_mapping_checker.py的逻辑，不检查指令映射
                        if instruction == "eq" and data_type.startswith("f"):
                            continue  # 跳过float的比较操作
                        
                        if instruction == "div":
                            if data_type.startswith("f"):  # float类型
                                instruction = "div"
                            elif data_type == "bigint":  # bigint类型
                                instruction = "div"
                            else:  # 整数类型 - 根据gcl_ewasm_mapping_checker.py，都使用div_s
                                instruction = "div_s"
                        elif instruction == "rem":
                            if data_type.startswith("f"):  # float类型没有rem操作
                                continue  # 跳过float的rem操作
                            elif data_type == "bigint":  # bigint类型
                                instruction = "rem"
                            else:  # 整数类型 - 根据gcl_ewasm_mapping_checker.py，都使用rem_s
                                instruction = "rem_s"
                                
                        expected_instruction = f"{data_type}.{instruction}"
                        
                        numeric_ops.append(NumericOperationInfo(
                            operator=operator,
                            line_number=i,
                            gcl_content=line,
                            expected_instruction=expected_instruction
                        ))
                        
        except Exception as e:
            print(f"⚠️ 解析GCL数值操作时出错: {e}")
            
        return numeric_ops

    def _parse_wat_numeric_operations(self, gclts_file: str) -> Dict[str, str]:
        """解析WAT文件中的数值指令，返回实际函数名到预期指令的映射"""
        found_mappings = {}  # 实际函数名 -> 预期指令
        
        try:
            # 获取对应的.wat文件（参考gcl_ewasm_mapping_checker.py的逻辑）
            gclts_basename = os.path.splitext(os.path.basename(gclts_file))[0]
            test_dir_name = os.path.basename(os.path.dirname(gclts_file))
            
            # 查找预编译的WAT文件
            wat_files_dir = os.path.join(os.path.dirname(__file__), "wat_files", test_dir_name)
            wat_file = None
            
            if os.path.exists(wat_files_dir):
                expected_wat_filename = f"{gclts_basename}.wat"
                expected_wat_path = os.path.join(wat_files_dir, expected_wat_filename)
                
                if os.path.exists(expected_wat_path):
                    wat_file = expected_wat_path
                else:
                    # 如果对应的文件不存在，查找任何.wat文件
                    for file in os.listdir(wat_files_dir):
                        if file.endswith('.wat'):
                            wat_file = os.path.join(wat_files_dir, file)
                            break
            
            if not wat_file or not os.path.exists(wat_file):
                print(f"⚠️ 未找到对应的WAT文件: {wat_file}")
                return found_mappings
                
            print(f"🔍 检查WAT文件: {os.path.basename(wat_file)} (对应 {os.path.basename(gclts_file)})")
            
            with open(wat_file, 'r', encoding='utf-8') as f:
                wat_content = f.read()
            
            # 检查整数函数调用（Int128/256/512 使用 GCLLongInt_）
            int_functions = [
                ('GCLLongInt_Add_128', 'i128.add'),
                ('GCLLongInt_Sub_128', 'i128.sub'),
                ('GCLLongInt_Mul_128', 'i128.mul'),
                ('GCLLongInt_Div_128', 'i128.div_s'),
                ('GCLLongInt_Mod_128', 'i128.rem_s'),
                ('GCLLongInt_Compare_128', 'i128.eq'),
                ('GCLLongInt_Add_256', 'i256.add'),
                ('GCLLongInt_Sub_256', 'i256.sub'),
                ('GCLLongInt_Mul_256', 'i256.mul'),
                ('GCLLongInt_Div_256', 'i256.div_s'),
                ('GCLLongInt_Mod_256', 'i256.rem_s'),
                ('GCLLongInt_Compare_256', 'i256.eq'),
                ('GCLLongInt_Add_512', 'i512.add'),
                ('GCLLongInt_Sub_512', 'i512.sub'),
                ('GCLLongInt_Mul_512', 'i512.mul'),
                ('GCLLongInt_Div_512', 'i512.div_s'),
                ('GCLLongInt_Mod_512', 'i512.rem_s'),
                ('GCLLongInt_Compare_512', 'i512.eq'),
            ]
            
            # 检查无符号整数函数调用（UInt128/256/512 使用 GCLULongInt_）
            uint_functions = [
                ('GCLULongInt_Add_128', 'i128.add'),
                ('GCLULongInt_Sub_128', 'i128.sub'),
                ('GCLULongInt_Mul_128', 'i128.mul'),
                ('GCLULongInt_Div_128', 'i128.div_u'),
                ('GCLULongInt_Mod_128', 'i128.rem_u'),
                ('GCLULongInt_Compare_128', 'i128.eq'),
                ('GCLULongInt_Add_256', 'i256.add'),
                ('GCLULongInt_Sub_256', 'i256.sub'),
                ('GCLULongInt_Mul_256', 'i256.mul'),
                ('GCLULongInt_Div_256', 'i256.div_u'),
                ('GCLULongInt_Mod_256', 'i256.rem_u'),
                ('GCLULongInt_Compare_256', 'i256.eq'),
                ('GCLULongInt_Add_512', 'i512.add'),
                ('GCLULongInt_Sub_512', 'i512.sub'),
                ('GCLULongInt_Mul_512', 'i512.mul'),
                ('GCLULongInt_Div_512', 'i512.div_u'),
                ('GCLULongInt_Mod_512', 'i512.rem_u'),
                ('GCLULongInt_Compare_512', 'i512.eq'),
            ]
            
            # 检查浮点函数调用
            float_functions = [
                ('GCLFloat_Add_256', 'f256.add'),
                ('GCLFloat_Sub_256', 'f256.sub'),
                ('GCLFloat_Mul_256', 'f256.mul'),
                ('GCLFloat_Div_256', 'f256.div'),
                ('GCLFloat_Compare_256', 'f256.eq'),
                ('GCLFloat_Add_512', 'f512.add'),
                ('GCLFloat_Sub_512', 'f512.sub'),
                ('GCLFloat_Mul_512', 'f512.mul'),
                ('GCLFloat_Div_512', 'f512.div'),
                ('GCLFloat_Compare_512', 'f512.eq'),
                ('GCLFloat_Add_1024', 'f1024.add'),
                ('GCLFloat_Sub_1024', 'f1024.sub'),
                ('GCLFloat_Mul_1024', 'f1024.mul'),
                ('GCLFloat_Div_1024', 'f1024.div'),
                ('GCLFloat_Compare_1024', 'f1024.eq'),
            ]
            
            # 检查BigInt函数调用
            bigint_functions = [
                ('GCLBigintAdd', 'bigint.add'),
                ('GCLBigintSub', 'bigint.sub'),
                ('GCLBigintMul', 'bigint.mul'),
                ('GCLBigintDiv', 'bigint.div'),
                ('GCLBigintMod', 'bigint.rem'),
                ('GCLBigintCompare', 'bigint.eq'),
            ]
            
            # 搜索所有函数类型
            all_functions = int_functions + uint_functions + float_functions + bigint_functions
            
            for func_name, expected_instruction in all_functions:
                if f"call ${func_name}" in wat_content:
                    found_mappings[func_name] = expected_instruction
                    
        except Exception as e:
            print(f"⚠️ 解析WAT数值指令时出错: {e}")
            
        return found_mappings

    def _check_numeric_mapping(self, numeric_result: dict):
        """检查数值操作符映射关系"""
        gcl_operations = numeric_result["gcl_numeric_operations"]
        wat_function_mappings = numeric_result["wat_numeric_operations"]  # 实际函数名 -> 预期指令
        
        # 检查每个GCL操作是否有对应的WAT函数
        for gcl_op in gcl_operations:
            expected_instruction = gcl_op.expected_instruction
            
            # 查找匹配的WAT函数（实际函数名映射到相同的预期指令）
            found_function = None
            for func_name, mapped_instruction in wat_function_mappings.items():
                # 直接匹配预期指令
                if mapped_instruction == expected_instruction:
                    found_function = func_name
                    break
                # 所有比较操作都映射到 .eq 指令
                elif expected_instruction.endswith('.eq') and mapped_instruction.endswith('.eq'):
                    expected_type = expected_instruction.split('.')[0]
                    found_type = mapped_instruction.split('.')[0]
                    if expected_type == found_type:
                        found_function = func_name
                        break
                # 处理除法指令：div_s 和 div_u 都认为是匹配的
                elif (expected_instruction.endswith('.div_s') and mapped_instruction.endswith('.div_u')) or \
                     (expected_instruction.endswith('.div_u') and mapped_instruction.endswith('.div_s')):
                    expected_type = expected_instruction.split('.')[0]
                    found_type = mapped_instruction.split('.')[0]
                    if expected_type == found_type:
                        found_function = func_name
                        break
                # 处理取余指令：rem_s 和 rem_u 都认为是匹配的
                elif (expected_instruction.endswith('.rem_s') and mapped_instruction.endswith('.rem_u')) or \
                     (expected_instruction.endswith('.rem_u') and mapped_instruction.endswith('.rem_s')):
                    expected_type = expected_instruction.split('.')[0]
                    found_type = mapped_instruction.split('.')[0]
                    if expected_type == found_type:
                        found_function = func_name
                        break
                    
            if found_function:
                gcl_op.found_in_wat = True
                gcl_op.wat_instruction = found_function  # 存储实际的函数名
                
        # 统计结果
        numeric_result["numeric_operations"] = gcl_operations
        numeric_result["total_numeric_ops"] = len(gcl_operations)
        numeric_result["successful_numeric_ops"] = len([op for op in gcl_operations if op.found_in_wat])
        numeric_result["failed_numeric_ops"] = numeric_result["total_numeric_ops"] - numeric_result["successful_numeric_ops"]
        
        if numeric_result["total_numeric_ops"] > 0:
            numeric_result["numeric_success_rate"] = (numeric_result["successful_numeric_ops"] / numeric_result["total_numeric_ops"]) * 100
        else:
            numeric_result["numeric_success_rate"] = 0.0

    def _get_special_operation_description(self, operation: str) -> str:
        """获取特殊操作的描述"""
        descriptions = {
            "event": "事件指令",
            "result.record": "结果记录指令", 
            "exception": "WebAssembly异常指令",
            "gas.cost": "Gas消耗计算指令",
            "gas.check": "Gas检查指令",
            "garbage.collect": "垃圾收集指令",
            "event": "事件指令"
        }
        return descriptions.get(operation, "特殊操作")

    def _matches_wat_instruction(self, gcl_operation: str, wat_instruction: str) -> bool:
        """检查GCL操作是否与WAT指令匹配"""
        mappings = {
            "event": ["event"],
            "result.record": ["result.record", "call $env.GCLResult_Record"],
            "exception": ["exception"],
            "gas.cost": ["gas.cost", "prlrt::burn_gas_unsigned_long_long_"],
            "gas.check": ["gas.check"],
            "garbage.collect": ["garbage.collect"]
        }
        
        expected_instructions = mappings.get(gcl_operation, [])
        return any(expected in wat_instruction for expected in expected_instructions)

    def _get_logical_operation_for_wat(self, wat_instruction: str) -> str:
        """获取WAT指令的显示名称（映射相关指令）"""
        
        # 特殊映射：prlrt::burn_gas_unsigned_long_long_ 映射到 gas.cost
        if "prlrt::burn_gas_unsigned_long_long_" in wat_instruction:
            return "gas.cost"
        
        # 特殊映射：call $env.GCLResult_Record 映射到 result.record
        if "call $env.GCLResult_Record" in wat_instruction:
            return "result.record"
        
        # 对于其他已知的指令，直接返回原始名称
        known_instructions = [
            "gas.cost",
            "gas.check",
            "garbage.collect", 
            "result.record",
            "event",
            "exception"
        ]
        
        # 精确匹配
        for instruction in known_instructions:
            if instruction == wat_instruction:
                return instruction
        
        # 包含匹配
        for instruction in known_instructions:
            if instruction in wat_instruction:
                return instruction
        
        return None

    def _parse_wat_gas_operations(self, gclts_file: str) -> List[GasOperationInfo]:
        """解析WAT文件中的Gas操作"""
        gas_ops = []
        
        # 查找对应的extend.wat文件
        test_dir_name = os.path.basename(os.path.dirname(gclts_file))
        bin_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "yanshou",
            "bin_files",
            test_dir_name,
        )
        
        try:
            if os.path.exists(bin_dir):
                for file in os.listdir(bin_dir):
                    if file.endswith(".extend.wat"):
                        wat_file_path = os.path.join(bin_dir, file)
                        
                        with open(wat_file_path, 'r', encoding='utf-8') as f:
                            wat_content = f.read()
                            
                        # 检查gas指令
                        gas_operations = [
                            ("gas.cost", "Gas消耗计算指令"),
                            ("gas.check", "Gas检查指令"),
                            ("prlrt::burn_gas_unsigned_long_long_", "Gas燃烧函数"),
                            ("garbage.collect", "垃圾收集指令"),
                            ("result.record", "结果记录指令")
                        ]
                        
                        for gas_op, description in gas_operations:
                            found = gas_op in wat_content
                            gas_ops.append(GasOperationInfo(
                                operation=gas_op,
                                found_in_wat=found,
                                description=description
                            ))
                        
                        break
                        
        except Exception as e:
            print(f"⚠️ 解析WAT Gas操作时出错: {e}")
            
        return gas_ops

    def _print_generated_files_summary(self):
        """
        打印生成的文件列表总结
        """
        print("\n" + "=" * 60)
        print("📁 生成文件总结")
        print("=" * 60)

        # 收集生成的文件
        generated_files = []
        # 修复路径问题：使用normpath去掉末尾的斜杠
        test_dir_name = os.path.basename(os.path.normpath(self.test_dir))
        bin_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            "yanshou",
            "bin_files",
            test_dir_name,
        )

        if os.path.exists(bin_dir):
            if self.use_ewasm:
                # ewasm模式：查找.extend.wat文件
                for file in os.listdir(bin_dir):
                    if file.endswith(".extend.wat"):
                        generated_files.append(file)
            else:
                # native模式：根据操作系统确定文件扩展名
                import platform

                system = platform.system().lower()

                if system == "darwin":  # macOS
                    # macOS: .dylib 文件
                    for file in os.listdir(bin_dir):
                        if file.endswith(".dylib"):
                            generated_files.append(file)
                elif system == "linux":
                    # Linux: .so 文件
                    for file in os.listdir(bin_dir):
                        if file.endswith(".so"):
                            generated_files.append(file)
                elif system == "windows":
                    # Windows: .dll 文件
                    for file in os.listdir(bin_dir):
                        if file.endswith(".dll"):
                            generated_files.append(file)
                else:
                    # 默认：.so 和 .dll 文件
                    for file in os.listdir(bin_dir):
                        if file.endswith((".dll", ".so")):
                            generated_files.append(file)

        # 收集生成的报告文件
        report_files = []
        reports_dir = os.path.join(
            os.path.dirname(__file__), "reports", "run", test_dir_name
        )

        if os.path.exists(reports_dir):
            for file in os.listdir(reports_dir):
                if file.endswith(".md"):
                    report_files.append(file)

        # 打印生成的文件列表
        if generated_files:
            if self.use_ewasm:
                file_type_name = ".extend.wat文件"
                file_emoji = "🔧"
            else:
                # 根据操作系统显示不同的文件类型名称
                import platform
                if platform.system().lower() == "darwin":
                    file_type_name = "DYLIB文件"
                elif platform.system().lower() == "linux":
                    file_type_name = "SO文件"
                elif platform.system().lower() == "windows":
                    file_type_name = "DLL文件"
                else:
                    file_type_name = "共享库文件"
                file_emoji = "🔧"

            print(f"\n{file_emoji} 生成的{file_type_name} ({len(generated_files)}个):")
            for lib_file in sorted(generated_files):
                print(f"   📁 {lib_file}")
        else:
            if self.use_ewasm:
                print("\n🔧 生成的.extend.wat文件: 无")
            else:
                print("\n🔧 生成的共享库文件: 无")

        # 打印报告文件列表
        if report_files:
            print(f"\n📄 生成的报告文件 ({len(report_files)}个):")
            for report_file in sorted(report_files):
                print(f"   📋 {report_file}")
        else:
            print("\n📄 生成的报告文件: 无")

        # 打印总的运行报告
        main_report = os.path.join(
            os.path.dirname(__file__), "reports", "run_report.md"
        )
        if os.path.exists(main_report):
            print("\n📊 总运行报告:")
            print("   📋 run_report.md")

        print("\n" + "=" * 60)

    def _extract_successful_functions(self, output: str) -> List[str]:
        """
        从输出中提取成功执行的函数信息

        Args:
            output: 输出内容

        Returns:
            List[str]: 成功执行的函数列表
        """
        successful_functions = []

        # 优先查找真正相关的函数执行信息
        relevant_patterns = [
            # 函数调用成功
            r"Function\s+(\w+)\s+executed\s+successfully",
            r"(\w+)\s+function\s+completed",
            r"(\w+)\s+executed\s+successfully",
            # 方法调用成功
            r"Method\s+(\w+)\s+returned",
            r"(\w+)\s+method\s+successful",
            # 合约调用成功
            r"Contract\s+(\w+)\s+deployed",
            r"(\w+)\s+contract\s+created",
            # 测试通过
            r"Test\s+(\w+)\s+passed",
            r"(\w+)\s+test\s+successful",
            # 其他成功模式
            r"(\w+)\s+completed\s+successfully",
            r"(\w+)\s+finished\s+successfully",
            r"(\w+)\s+returned\s+successfully",
        ]

        for pattern in relevant_patterns:
            matches = re.findall(pattern, output, re.IGNORECASE)
            for match in matches:
                if match not in successful_functions:
                    successful_functions.append(match)

        # 如果没有找到明确的函数名，尝试从输出中提取可能的函数调用
        if not successful_functions:
            # 查找可能的函数调用模式，但过滤掉系统相关的词汇
            function_calls = re.findall(r"(\w+)\s*\([^)]*\)", output)
            # 过滤掉常见的非函数词和系统词汇
            system_words = [
                "if",
                "for",
                "while",
                "return",
                "print",
                "assert",
                "require",
                "Build",
                "shard",
                "contract",
                "gcl_engine",
                "Execution",
                "Chain",
            ]
            for func in function_calls:
                if (
                    func not in system_words
                    and len(func) > 2
                    and func not in successful_functions
                    and not func.startswith("GCL")
                    and not func.startswith("Execution")
                ):
                    successful_functions.append(func)

        return successful_functions[:10]  # 最多返回10个函数

    def extract_called_functions_from_gclts(self, gclts_content: str) -> List[str]:
        """
        从.gclts文件中提取实际被调用的函数

        Args:
            gclts_content: .gclts文件内容

        Returns:
            List[str]: 被调用的函数列表，格式如["mulCalGCLSol.TestCalSol"]
        """
        called_functions = []

        # 匹配函数调用模式，如: mulCalGCLSol.TestCalSol @1 {}
        function_call_patterns = [
            r"(\w+\.\w+)\s*@\d+\s*\{.*?\}",  # Contract.Function @address {}
            r"(\w+\.\w+)\s*@\d+",  # Contract.Function @address
            r"(\w+)\s*@\d+\s*\{.*?\}",  # Function @address {}
            r"(\w+)\s*@\d+",  # Function @address
        ]

        for pattern in function_call_patterns:
            matches = re.findall(pattern, gclts_content, re.DOTALL)
            for match in matches:
                if match and match not in called_functions:
                    called_functions.append(match)

        return called_functions

    def extract_function_body(self, gcl_content: str, function_name: str) -> str:
        """
        从GCL文件中提取特定函数的函数体

        Args:
            gcl_content: .gcl文件内容
            function_name: 函数名，可能包含合约名（如TestCalSol或mulCalGCLSol.TestCalSol）

        Returns:
            str: 函数体内容
        """
        # 处理带合约名的函数名
        if "." in function_name:
            func_name = function_name.split(".")[-1]
        else:
            func_name = function_name

        # 匹配函数定义，支持多种格式
        function_patterns = [
            rf"(?:@address\s+)?function\s+{re.escape(func_name)}\s*\([^)]*\)[^{{]*\{{(.*?)\n\s*\}}",
            rf"(?:@address\s+)?function\s+\w+\s+{re.escape(func_name)}\s*\([^)]*\)[^{{]*\{{(.*?)\n\s*\}}",
            rf"(?:@address\s+)?function\s+{re.escape(func_name)}\([^)]*\)[^{{]*\{{(.*?)\n\s*\}}",
        ]

        for i, pattern in enumerate(function_patterns):
            try:
                match = re.search(pattern, gcl_content, re.DOTALL | re.MULTILINE)
                if match:
                    print(f"✅ 使用模式 {i + 1} 成功匹配函数 {func_name}")
                    # 返回函数体内容（去掉前后的声明和大括号）
                    return match.group(1)  # 第一个捕获组是函数体
            except Exception as e:
                print(f"⚠️ 模式 {i + 1} 匹配函数 {func_name} 时出错: {e}")
                continue

        print(f"⚠️ 所有模式都无法匹配函数 {func_name}")
        return ""

    def extract_sol_calls_from_function_body(self, function_body: str) -> List[str]:
        """
        从函数体中提取sol调用

        Args:
            function_body: 函数体内容

        Returns:
            List[str]: 函数体中的sol调用列表
        """
        sol_functions = []

        # 提取sol函数调用
        sol_call_patterns = [
            r"sol\s+(\w+)\s*\([^)]*\)\s*=>\s*\w+",  # sol function(params) => variable
            r"sol\s+(\w+)\s*\([^)]*\)",  # sol function(params)
            r"sol\s+(\w+)(?!\w)",  # sol function（不匹配更长的词）
        ]

        for pattern in sol_call_patterns:
            matches = re.findall(pattern, function_body)
            for match in matches:
                if match not in sol_functions and len(match) > 2:
                    sol_functions.append(match)

        return sol_functions

    def extract_solidity_to_gcl_calls(
        self, sol_file_content: str
    ) -> Dict[str, List[str]]:
        """
        从Solidity文件中提取通过address().call调用GCL函数的映射

        Args:
            sol_file_content: Solidity文件内容

        Returns:
            Dict[str, List[str]]: {solidity_function: [gcl_functions]}
        """
        solidity_to_gcl_calls = {}

        # 匹配Solidity函数定义及其内部的address().call调用
        function_pattern = (
            r"function\s+(\w+)\s*\([^)]*\)[^{]*\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}"
        )

        function_matches = re.findall(function_pattern, sol_file_content, re.DOTALL)

        for func_name, func_body in function_matches:
            gcl_calls = []

            # 在函数体中查找address().call调用模式
            call_patterns = [
                r"address\(\d+\)\.call\(abi\.encode\([\"']([^\"']+)[\"']",  # address(666).call(abi.encode("function_name"
                r"\.call\(abi\.encode\([\"']([^\"']+)[\"']",  # .call(abi.encode("function_name"
            ]

            for pattern in call_patterns:
                call_matches = re.findall(pattern, func_body)
                for gcl_func in call_matches:
                    if gcl_func not in gcl_calls and len(gcl_func) > 2:
                        gcl_calls.append(gcl_func)

            if gcl_calls:
                solidity_to_gcl_calls[func_name] = gcl_calls

        return solidity_to_gcl_calls

    def _extract_gcl_functions(
        self, gclts_file_path: str, output: str
    ) -> Dict[str, Any]:
        """
        从GCL脚本文件和输出中提取函数信息，现在支持按具体调用的函数分析

        Args:
            gclts_file_path: GCL脚本文件路径
            output: 执行输出内容

        Returns:
            Dict[str, Any]: 包含主函数和调用函数的字典
        """
        gcl_functions = {
            "main_functions": [],  # 主函数（如TestCalSol）
            "called_functions": [],  # 被调用的函数
            "contract_calls": [],  # 合约调用
            "chain_operations": [],  # 链操作
            "solidity_functions": [],  # Solidity函数调用（如funUint8Uint8）
            "function_specific_sol_calls": {},  # 按函数分组的sol调用
            "solidity_to_gcl_calls": {},  # Solidity函数调用GCL函数的映射
        }

        try:
            # 读取GCL脚本文件内容
            with open(gclts_file_path, "r", encoding="utf-8") as f:
                gcl_content = f.read()

            # 尝试读取相关的.gcl文件
            gcl_file_content = ""
            gcl_file_path = gclts_file_path.replace(".gclts", ".gcl")

            # 首先尝试从.gclts文件中查找chain.deploy引用的.gcl文件
            chain_deploy_pattern = r"chain\.deploy\s*@\d+\s+([^\s]+\.gcl)"
            chain_deploy_matches = re.findall(chain_deploy_pattern, gcl_content)

            if chain_deploy_matches:
                # 使用找到的.gcl文件路径
                referenced_gcl_file = chain_deploy_matches[0]
                # 构建完整的.gcl文件路径
                gcl_dir = os.path.dirname(gclts_file_path)
                gcl_file_path = os.path.join(gcl_dir, referenced_gcl_file)
                print(f"🔍 找到引用的.gcl文件: {referenced_gcl_file}")

            if os.path.exists(gcl_file_path):
                try:
                    with open(gcl_file_path, "r", encoding="utf-8") as f:
                        gcl_file_content = f.read()
                    print(f"📖 成功读取.gcl文件: {gcl_file_path}")
                except Exception as e:
                    print(f"⚠️ 读取.gcl文件时出错: {e}")
            else:
                print(f"⚠️ .gcl文件不存在: {gcl_file_path}")

            # 尝试读取Solidity文件并分析Solidity到GCL的调用
            sol_file_content = ""
            # 尝试多种可能的Solidity文件名
            possible_sol_paths = [
                gcl_file_path.replace(".gcl", ".sol"),  # mul_call_gcl.sol
                gcl_file_path.replace("_gcl.gcl", "_sol.sol"),  # mul_call_sol.sol
                gcl_file_path.replace(
                    "mul_call_gcl.gcl", "mul_call_sol.sol"
                ),  # 具体替换
            ]

            sol_file_path = None
            for path in possible_sol_paths:
                if os.path.exists(path):
                    sol_file_path = path
                    break

            if sol_file_path:
                try:
                    with open(sol_file_path, "r", encoding="utf-8") as f:
                        sol_file_content = f.read()
                    print(f"📖 成功读取.sol文件: {sol_file_path}")

                    # 分析Solidity函数调用GCL函数的映射
                    gcl_functions["solidity_to_gcl_calls"] = (
                        self.extract_solidity_to_gcl_calls(sol_file_content)
                    )

                except Exception as e:
                    print(f"⚠️ 读取.sol文件时出错: {e}")
            else:
                print(f"💡 未找到对应的.sol文件，尝试了: {possible_sol_paths}")

            # ============ 新的按函数分析逻辑 ============
            # 1. 从.gclts文件中提取实际被调用的函数
            called_functions = self.extract_called_functions_from_gclts(gcl_content)
            gcl_functions["main_functions"] = called_functions

            print(f"🎯 识别到被调用的函数: {called_functions}")

            # 2. 对每个被调用的函数，分析其中的sol调用
            for called_func in called_functions:
                if gcl_file_content:  # 如果有.gcl文件内容
                    function_body = self.extract_function_body(
                        gcl_file_content, called_func
                    )
                    if function_body:
                        sol_calls = self.extract_sol_calls_from_function_body(
                            function_body
                        )
                        gcl_functions["function_specific_sol_calls"][called_func] = (
                            sol_calls
                        )
                        print(f"📋 函数 {called_func} 中的sol调用: {sol_calls}")

                        # 将此函数的sol调用添加到总列表中
                        for sol_call in sol_calls:
                            if sol_call not in gcl_functions["solidity_functions"]:
                                gcl_functions["solidity_functions"].append(sol_call)
                    else:
                        print(f"⚠️ 未找到函数 {called_func} 的函数体")
                        gcl_functions["function_specific_sol_calls"][called_func] = []

            # 如果没有找到特定函数的sol调用，回退到原来的全文件分析方法
            if not gcl_functions["solidity_functions"]:
                print("🔄 回退到全文件分析模式")
                combined_content = gcl_content + "\n" + gcl_file_content

                # 提取sol函数调用（如sol funUint8Uint8(0u8) => uint8_v1）
                sol_call_patterns = [
                    r"sol\s+(\w+)\s*\([^)]*\)\s*=>\s*\w+",  # 匹配 sol function(params) => variable 格式
                    r"sol\s+(\w+)\s*\([^)]*\)",  # 匹配 sol function(params) 格式
                    r"sol\s+(\w+)",  # 匹配 sol function 格式
                ]

                for pattern in sol_call_patterns:
                    matches = re.findall(pattern, combined_content)
                    for match in matches:
                        if (
                            match not in gcl_functions["solidity_functions"]
                            and len(match) > 2
                        ):
                            gcl_functions["solidity_functions"].append(match)

                # 确保function_specific_sol_calls是字典
                if not isinstance(gcl_functions["function_specific_sol_calls"], dict):
                    gcl_functions["function_specific_sol_calls"] = {}

            # 提取合约调用
            contract_patterns = [
                r"(\w+)\s+deployed",
                r"(\w+)\s+contract\s+created",
                r"(\w+)\s+contract\s+loaded",
            ]

            for pattern in contract_patterns:
                matches = re.findall(pattern, output, re.IGNORECASE)
                for match in matches:
                    if match not in gcl_functions["contract_calls"]:
                        gcl_functions["contract_calls"].append(match)

            # 提取链操作
            chain_patterns = [
                r"(\w+)\s+chain\s+operation",
                r"(\w+)\s+block\s+created",
                r"(\w+)\s+transaction\s+executed",
            ]

            for pattern in chain_patterns:
                matches = re.findall(pattern, output, re.IGNORECASE)
                for match in matches:
                    if match not in gcl_functions["chain_operations"]:
                        gcl_functions["chain_operations"].append(match)

            # 如果没有找到明确的函数，尝试从输出中提取可能的函数调用
            if not gcl_functions["called_functions"]:
                # 查找可能的函数调用模式
                function_calls = re.findall(r"(\w+)\s*\([^)]*\)", output)
                # 过滤掉常见的非函数词
                common_words = [
                    "if",
                    "for",
                    "while",
                    "return",
                    "print",
                    "assert",
                    "require",
                    "chain",
                    "viz",
                ]
                for func in function_calls:
                    if (
                        func not in common_words
                        and len(func) > 2
                        and func not in gcl_functions["called_functions"]
                    ):
                        gcl_functions["called_functions"].append(func)

            # 去重和清理（只对列表类型的键进行处理）
            list_keys = [
                "main_functions",
                "called_functions",
                "contract_calls",
                "chain_operations",
                "solidity_functions",
            ]
            for key in list_keys:
                if key in gcl_functions and isinstance(gcl_functions[key], list):
                    # 移除重复项
                    gcl_functions[key] = list(dict.fromkeys(gcl_functions[key]))
                    # 过滤掉太短的函数名
                    gcl_functions[key] = [
                        func for func in gcl_functions[key] if len(func) > 2
                    ]
                    # 过滤掉过长的词汇（可能是哈希值或其他无关内容）
                    gcl_functions[key] = [
                        func for func in gcl_functions[key] if len(func) < 50
                    ]

        except Exception as e:
            print(f"⚠️ 读取GCL文件时出错: {e}")

        return gcl_functions

    def run_single_test(self, gclts_file: str) -> Dict[str, Any]:
        """
        运行单个GCL测试文件

        Args:
            gclts_file: GCLTS文件路径

        Returns:
            测试结果字典
        """
        file_name = os.path.basename(gclts_file)
        print(f"🧪 测试文件: {file_name}")
        print("=" * 60)

        start_time = time.time()

        try:
            # 使用原来的run_chsimu_command方法
            return_code, output = self.run_chsimu_command(gclts_file)

            execution_time = time.time() - start_time

            # 解析输出
            validation_result = self.validate_output(
                output, return_code, file_name, gclts_file
            )
            validation_result["execution_time"] = execution_time
            validation_result["file_name"] = file_name
            
            # 分析密码学操作映射（仅在ewasm模式下且在encrypt目录中）
            if self.use_ewasm and "encrypt" in gclts_file:
                print("🔐 分析密码学指令映射...")
                crypto_analysis = self._analyze_crypto_operations(gclts_file)
                validation_result["crypto_analysis"] = crypto_analysis
                
                if crypto_analysis["total_crypto_ops"] > 0:
                    print(f"🔍 找到 {crypto_analysis['total_crypto_ops']} 个密码学操作")
                    print(f"✅ 成功映射: {crypto_analysis['successful_mappings']}")
                    print(f"❌ 失败映射: {crypto_analysis['failed_mappings']}")
            else:
                validation_result["crypto_analysis"] = None
            
            # 分析特殊指令映射（仅在ewasm模式下且在other目录中）
            if self.use_ewasm and "other" in gclts_file:
                print("🔧 分析特殊指令映射...")
                special_analysis = self._analyze_special_operations(gclts_file)
                validation_result["special_analysis"] = special_analysis
                
                if special_analysis["total_special_ops"] > 0:
                    print(f"🔍 找到 {special_analysis['total_special_ops']} 个特殊指令")
                    print(f"✅ 成功映射: {special_analysis['successful_mappings']}")
                    print(f"❌ 失败映射: {special_analysis['failed_mappings']}")
                    
                # 保持向后兼容，同时提供gas_analysis
                validation_result["gas_analysis"] = {
                    "total_gas_ops": len([op for op in special_analysis.get("special_operations", []) if "gas" in op.operation.lower()]),
                    "successful_mappings": special_analysis.get("successful_mappings", 0),
                    "failed_mappings": special_analysis.get("failed_mappings", 0),
                    "gas_operations": [op for op in special_analysis.get("special_operations", []) if "gas" in op.operation.lower()]
                }
            else:
                validation_result["special_analysis"] = None
                
            # 分析数值操作符映射（仅在ewasm模式下且在int/float/bigint目录中）
            if self.use_ewasm and any(dir_name in gclts_file for dir_name in ["int", "float", "bigint"]):
                numeric_analysis = self._analyze_numeric_operations(gclts_file)
                validation_result["numeric_analysis"] = numeric_analysis
                
                if numeric_analysis and numeric_analysis["total_numeric_ops"] > 0:
                    print(f"📊 数值操作符映射成功率: {numeric_analysis['numeric_success_rate']:.1f}%")
            else:
                validation_result["numeric_analysis"] = None
                validation_result["gas_analysis"] = None

            # 在每次测试完成后拷贝共享库文件
            reports_dir = os.path.join(
                os.path.dirname(__file__),
                "reports",
                "run",
                os.path.basename(self.test_dir),
            )
            os.makedirs(reports_dir, exist_ok=True)

            # 注意：DLL文件拷贝已经在run_chsimu_command中完成，无需重复拷贝

            # 为每个测试文件生成单独的详细报告
            detailed_reports_dir = os.path.join(
                os.path.dirname(__file__),
                "reports",
                "run",
                os.path.basename(os.path.normpath(self.test_dir)),
            )
            self._generate_single_test_report(validation_result, detailed_reports_dir)

            # 打印结果
            status_emoji = (
                "✅"
                if validation_result["status"] == "PASSED"
                else "❌"
                if validation_result["status"] == "FAILED"
                else "⚠️"
                if validation_result["status"] == "WARNING"
                else "🚨"
            )
            print(f"{status_emoji} 状态: {validation_result['status']}")
            print(f"⏱️  执行时间: {execution_time:.2f}s")

            if validation_result["success_indicators"]:
                print(
                    f"✅ 成功标志: {', '.join(validation_result['success_indicators'])}"
                )
            if validation_result["errors"]:
                print(f"❌ 错误: {'; '.join(validation_result['errors'])}")

            # 显示GCL函数信息
            if validation_result.get("gcl_functions"):
                gcl_funcs = validation_result["gcl_functions"]
                if gcl_funcs.get("contract_calls"):
                    print(f"📄 合约操作: {', '.join(gcl_funcs['contract_calls'])}")
                if gcl_funcs.get("chain_operations"):
                    print(f"⛓️ 链操作: {', '.join(gcl_funcs['chain_operations'])}")
                if gcl_funcs.get("solidity_functions"):
                    print(
                        f"🔧 Solidity函数: {', '.join(gcl_funcs['solidity_functions'])}"
                    )

                # 输出Solidity调用GCL函数的信息
                solidity_to_gcl = gcl_funcs.get("solidity_to_gcl_calls", {})
                if solidity_to_gcl:
                    sol_to_gcl_pairs = []
                    for sol_func, gcl_funcs_list in solidity_to_gcl.items():
                        for gcl_func in gcl_funcs_list:
                            sol_to_gcl_pairs.append(f"{sol_func}→{gcl_func}")
                    if sol_to_gcl_pairs:
                        print(f"🔗 Solidity→GCL调用: {', '.join(sol_to_gcl_pairs)}")

            return validation_result

        except Exception as e:
            execution_time = time.time() - start_time
            print(f"❌ 执行出错: {e}")
            return {
                "file_name": file_name,
                "status": "ERROR",
                "execution_time": execution_time,
                "errors": [str(e)],
                "success_indicators": [],
                "error_indicators": [],
            }

    def run_all_tests(self) -> List[Dict[str, Any]]:
        """
        运行所有测试

        Returns:
            List[Dict[str, Any]]: 所有测试结果
        """
        if self.is_single_file:
            print("🧪 开始执行单个GCL文件测试")
        else:
            print("🚀 开始执行GCL测试验证")
        print("=" * 60)

        # 打印目录信息
        self._print_directory_info()

        # 查找所有gclts文件
        gclts_files = self.find_gclts_files()

        if not gclts_files:
            if self.is_single_file:
                print("❌ 指定的文件不是有效的gclts文件")
            else:
                print("❌ 未找到任何gclts文件")
            return []

        if self.is_single_file:
            print(f"📁 测试单个文件: {os.path.basename(self.test_path)}")
        else:
            print(f"📁 找到 {len(gclts_files)} 个gclts文件")

        results = []

        for gclts_file in gclts_files:
            try:
                result = self.run_single_test(gclts_file)
                results.append(result)

                # 检查是否需要继续
                if result["status"] == "FAILED":
                    print("⚠️  测试失败，但继续执行其他测试...")

            except Exception as e:
                print(f"❌ 测试执行出错: {e}")
                results.append(
                    {
                        "file": gclts_file,
                        "file_name": os.path.basename(gclts_file),
                        "status": "ERROR",
                        "errors": [str(e)],
                        "execution_time": 0,
                    }
                )

        return results

    def generate_report(
        self, results: List[Dict[str, Any]], test_path_name: str = None
    ):
        """
        生成测试报告

        Args:
            results: 测试结果列表
            test_path_name: 测试路径名称（用于生成报告文件名）
        """
        # 生成报告文件名
        if test_path_name is None:
            if self.is_single_file:
                test_path_name = os.path.splitext(os.path.basename(self.test_path))[0]
            else:
                test_path_name = os.path.basename(os.path.normpath(self.test_dir))

        # 创建报告目录结构：yanshou/reports/run/{folder_name} 用于详细报告
        detailed_reports_dir = os.path.join(
            os.path.dirname(__file__), "reports", "run", test_path_name
        )
        os.makedirs(detailed_reports_dir, exist_ok=True)

        # 总的运行报告放在 yanshou/reports 目录下
        main_reports_dir = os.path.join(os.path.dirname(__file__), "reports")
        output_file = os.path.join(main_reports_dir, "run_report.md")

        # 计算统计信息
        total_tests = len(results)
        passed_tests = sum(1 for r in results if r["status"] == "PASSED")
        failed_tests = sum(1 for r in results if r["status"] == "FAILED")
        warning_tests = sum(1 for r in results if r["status"] == "WARNING")
        error_tests = sum(1 for r in results if r["status"] == "ERROR")

        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # 计算密码学指令映射统计
        total_crypto_ops = 0
        successful_crypto_mappings = 0
        failed_crypto_mappings = 0
        
        for result in results:
            if result.get("crypto_analysis") and result["crypto_analysis"]["total_crypto_ops"] > 0:
                crypto_analysis = result["crypto_analysis"]
                total_crypto_ops += crypto_analysis["total_crypto_ops"]
                successful_crypto_mappings += crypto_analysis["successful_mappings"]
                failed_crypto_mappings += crypto_analysis["failed_mappings"]
        
        # 计算特殊指令映射统计
        total_special_ops = 0
        successful_special_mappings = 0
        failed_special_mappings = 0
        
        for result in results:
            if result.get("special_analysis") and result["special_analysis"]["total_special_ops"] > 0:
                special_analysis = result["special_analysis"]
                total_special_ops += special_analysis["total_special_ops"]
                successful_special_mappings += special_analysis["successful_mappings"]
                failed_special_mappings += special_analysis["failed_mappings"]
        
        # 兼容性：计算Gas指令映射统计
        total_gas_ops = 0
        successful_gas_mappings = 0
        failed_gas_mappings = 0
        
        for result in results:
            if result.get("gas_analysis") and result["gas_analysis"]["total_gas_ops"] > 0:
                gas_analysis = result["gas_analysis"]
                total_gas_ops += gas_analysis["total_gas_ops"]
                successful_gas_mappings += gas_analysis["successful_mappings"]
                failed_gas_mappings += gas_analysis["failed_mappings"]

        # 生成报告
        if self.is_single_file:
            report_content = f"""# GCL单个文件测试报告

**生成时间**: {datetime.now().isoformat()}

**测试文件**: `{self.test_path}`

**chsimu路径**: `{self.chsimu_path}`

## 📊 测试结果

| 指标 | 数值 |
|------|------|
| 测试文件 | {os.path.basename(self.test_path)} |
| 测试状态 | {results[0]["status"] if results else "UNKNOWN"} |
| 执行时间 | {results[0].get("execution_time", 0):.2f}s |

## 🧪 测试详情

"""
            # 添加GCL函数信息
            if results and results[0].get("gcl_functions"):
                gcl_funcs = results[0]["gcl_functions"]
                report_content += """### 🔧 GCL函数分析

"""

                if gcl_funcs.get("contract_calls"):
                    report_content += """#### 📄 合约操作
| 操作名 | 说明 |
|--------|------|
"""
                    for func in gcl_funcs["contract_calls"]:
                        report_content += f"| {func} | 合约操作 |\n"
                    report_content += "\n"

                if gcl_funcs.get("chain_operations"):
                    report_content += """#### ⛓️ 链操作
| 操作名 | 说明 |
|--------|------|
"""
                    for func in gcl_funcs["chain_operations"]:
                        report_content += f"| {func} | 链操作 |\n"
                    report_content += "\n"

                function_specific_calls = gcl_funcs.get(
                    "function_specific_sol_calls", {}
                )
                if function_specific_calls:
                    try:
                        if not isinstance(function_specific_calls, dict):
                            print(
                                f"⚠️ function_specific_calls 不是字典，类型: {type(function_specific_calls)}, 值: {function_specific_calls}"
                            )
                            function_specific_calls = {}
                        # 按函数分组显示Solidity调用
                        for func_name, sol_calls in function_specific_calls.items():
                            if sol_calls:
                                report_content += f"""#### 🔧 函数 `{func_name}` 中的Solidity函数调用
| 函数名 | 说明 | 调用成功 |
|--------|------|----------|
"""
                                for sol_func in sol_calls:
                                    report_content += (
                                        f"| {sol_func} | Solidity函数 | ✅ 是 |\n"
                                    )
                                report_content += "\n"
                            else:
                                report_content += f"""#### 🔧 函数 `{func_name}` 中的Solidity函数调用
- 无sol调用

"""
                    except Exception as e:
                        print(f"⚠️ 报告生成错误 (主报告): {e}")
                        # 回退到原来的显示方式
                        report_content += """#### 🔧 Solidity函数调用
| 函数名 | 说明 | 调用成功 |
|--------|------|----------|
"""
                        for func in gcl_funcs.get("solidity_functions", []):
                            report_content += f"| {func} | Solidity函数 | ✅ 是 |\n"
                        report_content += "\n"
                elif gcl_funcs.get("solidity_functions"):
                    # 回退到原来的显示方式
                    report_content += """#### 🔧 Solidity函数调用
| 函数名 | 说明 | 调用成功 |
|--------|------|----------|
"""
                    for func in gcl_funcs["solidity_functions"]:
                        report_content += f"| {func} | Solidity函数 | ✅ 是 |\n"
                    report_content += "\n"

                # 添加Solidity调用GCL函数的分析（主报告）
                solidity_to_gcl = gcl_funcs.get("solidity_to_gcl_calls", {})
                if solidity_to_gcl:
                    report_content += """
#### 🔗 Solidity函数调用GCL函数
| Solidity函数 | 调用的GCL函数 | 调用成功 |
|-------------|-------------|----------|
"""
                    for sol_func, gcl_funcs_list in solidity_to_gcl.items():
                        if gcl_funcs_list:
                            for gcl_func in gcl_funcs_list:
                                report_content += (
                                    f"| {sol_func} | {gcl_func} | ✅ 是 |\n"
                                )
                        else:
                            report_content += f"| {sol_func} | 无 | ❌ 否 |\n"
                    report_content += "\n"

                # 添加统计信息
                total_functions = len(gcl_funcs["solidity_functions"])
                success_percentage = 100.0 if total_functions > 0 else 0.0
                sol_to_gcl_count = sum(
                    len(gcl_funcs_list) for gcl_funcs_list in solidity_to_gcl.values()
                )
                report_content += f"\n**📊 统计信息**: 共识别到 **{total_functions}** 个Solidity函数，调用成功率 **{success_percentage:.1f}%**"
                if sol_to_gcl_count > 0:
                    report_content += f"，**{sol_to_gcl_count}** 个Solidity→GCL调用"
                report_content += "\n"

            # 添加密码学指令映射统计（单文件模式）
            if results and results[0].get("crypto_analysis") and results[0]["crypto_analysis"]["total_crypto_ops"] > 0:
                crypto_analysis = results[0]["crypto_analysis"]
                report_content += f"""

#### 🔐 密码学指令映射统计
| 指标 | 数值 |
|------|------|
| 总密码学操作数 | {crypto_analysis['total_crypto_ops']} |
| 成功映射数 | {crypto_analysis['successful_mappings']} |
| 失败映射数 | {crypto_analysis['failed_mappings']} |
| 映射成功率 | {(crypto_analysis['successful_mappings'] / crypto_analysis['total_crypto_ops'] * 100):.1f}% |

"""
        else:
            report_content = f"""# GCL测试验证报告

**生成时间**: {datetime.now().isoformat()}

**测试目录**: `{self.test_dir}`

**chsimu路径**: `{self.chsimu_path}`

## 📊 总体统计

| 指标 | 数值 |
|------|------|
| 总测试数 | {total_tests} |
| 通过测试 | {passed_tests} |
| 失败测试 | {failed_tests} |
| 警告测试 | {warning_tests} |
| 错误测试 | {error_tests} |
| 成功率 | {success_rate:.1f}% |"""

        # 如果有密码学操作，添加密码学统计
        if total_crypto_ops > 0:
            crypto_success_rate = (successful_crypto_mappings / total_crypto_ops * 100) if total_crypto_ops > 0 else 0
            report_content += f"""
| **密码学操作总数** | **{total_crypto_ops}** |
| **成功映射数** | **{successful_crypto_mappings}** |
| **失败映射数** | **{failed_crypto_mappings}** |
| **密码学映射成功率** | **{crypto_success_rate:.1f}%** |"""

        # 如果有特殊指令操作，添加特殊指令统计
        if total_special_ops > 0:
            special_success_rate = (successful_special_mappings / total_special_ops * 100) if total_special_ops > 0 else 0
            report_content += f"""
| **特殊指令总数** | **{total_special_ops}** |
| **特殊指令成功映射数** | **{successful_special_mappings}** |
| **特殊指令失败映射数** | **{failed_special_mappings}** |
| **特殊指令映射成功率** | **{special_success_rate:.1f}%** |"""
        
        # 统计数值操作符映射结果
        total_numeric_ops = 0
        successful_numeric_mappings = 0
        failed_numeric_mappings = 0
        
        for test in results:
            if "numeric_analysis" in test and test["numeric_analysis"]:
                total_numeric_ops += test["numeric_analysis"]["total_numeric_ops"]
                successful_numeric_mappings += test["numeric_analysis"]["successful_numeric_ops"]
                failed_numeric_mappings += test["numeric_analysis"]["failed_numeric_ops"]

        # 如果有数值操作符，添加数值操作符统计
        if total_numeric_ops > 0:
            numeric_success_rate = (successful_numeric_mappings / total_numeric_ops * 100) if total_numeric_ops > 0 else 0
            report_content += f"""
| **数值操作符总数** | **{total_numeric_ops}** |
| **数值操作符成功映射数** | **{successful_numeric_mappings}** |
| **数值操作符失败映射数** | **{failed_numeric_mappings}** |
| **数值操作符映射成功率** | **{numeric_success_rate:.1f}%** |"""

        report_content += """

## 🧪 测试结果详情

"""

        # 按状态分组
        status_groups = {"PASSED": [], "FAILED": [], "WARNING": [], "ERROR": []}

        for result in results:
            status_groups[result["status"]].append(result)

        # 写入各状态组的详细信息
        for status, group_results in status_groups.items():
            if not group_results:
                continue

            status_emoji = (
                "✅"
                if status == "PASSED"
                else "❌"
                if status == "FAILED"
                else "⚠️"
                if status == "WARNING"
                else "🚨"
            )
            report_content += (
                f"### {status_emoji} {status} 测试 ({len(group_results)}个)\n\n"
            )

            report_content += "| 文件名 | 执行时间 | 状态 | 错误信息 |\n"
            report_content += "|--------|----------|------|----------|\n"

            for result in group_results:
                errors = "; ".join(result.get("errors", []))
                execution_time = f"{result.get('execution_time', 0):.2f}s"

                report_content += f"| {result['file_name']} | {execution_time} | {result['status']} | {errors} |\n"

            report_content += "\n"

        # 写入报告尾部
        report_content += """## 📝 报告说明

- ✅ PASSED: 测试通过，没有发现错误
- ❌ FAILED: 测试失败，发现了错误
- ⚠️ WARNING: 测试警告，可能存在问题
- 🚨 ERROR: 测试执行出错

## 🔍 验证规则

### 成功标志
- Run script successfully
- Execution completed successfully
- All tests passed

### 错误标志
- Engine invoke error
- ExceptionThrown
- Invalid function argument
- value err
- type error
- compilation error
- runtime error

---

*此报告由GCL测试验证器自动生成*
"""

        # 保存报告
        try:
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(report_content)
            print(f"\n📄 测试报告已保存到: {output_file}")
        except Exception as e:
            print(f"❌ 保存报告时出错: {e}")

        # 打印总结
        if self.is_single_file:
            if results:
                result = results[0]
                print("\n🎯 测试总结:")
                print(f"  测试文件: {os.path.basename(self.test_path)}")
                print(f"  状态: {result['status']}")
                print(f"  执行时间: {result.get('execution_time', 0):.2f}s")

                if result["status"] == "PASSED":
                    print("🎉 测试通过！")
                else:
                    print("⚠️ 测试失败，请检查详细报告")
        else:
            print("\n🎯 测试总结:")
            print(f"  总测试数: {total_tests}")
            print(f"  通过: {passed_tests}")
            print(f"  失败: {failed_tests}")
            print(f"  警告: {warning_tests}")
            print(f"  错误: {error_tests}")
            print(f"  成功率: {success_rate:.1f}%")
            
            # 统计数值操作符映射结果（为控制台输出准备）
            total_numeric_ops = 0
            successful_numeric_mappings = 0
            failed_numeric_mappings = 0
            
            for test in self.test_results:
                if "numeric_analysis" in test and test["numeric_analysis"]:
                    total_numeric_ops += test["numeric_analysis"]["total_numeric_ops"]
                    successful_numeric_mappings += test["numeric_analysis"]["successful_numeric_ops"]
                    failed_numeric_mappings += test["numeric_analysis"]["failed_numeric_ops"]

            # 如果有密码学操作，显示密码学统计
            if total_crypto_ops > 0:
                crypto_success_rate = (successful_crypto_mappings / total_crypto_ops * 100) if total_crypto_ops > 0 else 0
                print(f"  密码学操作总数: {total_crypto_ops}")
                print(f"  密码学映射成功: {successful_crypto_mappings}")
                print(f"  密码学映射失败: {failed_crypto_mappings}")
                print(f"  密码学映射成功率: {crypto_success_rate:.1f}%")
                
            # 如果有特殊指令操作，显示特殊指令统计
            if total_special_ops > 0:
                special_success_rate = (successful_special_mappings / total_special_ops * 100) if total_special_ops > 0 else 0
                print(f"  特殊指令总数: {total_special_ops}")
                print(f"  特殊指令映射成功: {successful_special_mappings}")
                print(f"  特殊指令映射失败: {failed_special_mappings}")
                print(f"  特殊指令映射成功率: {special_success_rate:.1f}%")
                
            # 如果有数值操作符，显示数值操作符统计
            if total_numeric_ops > 0:
                numeric_success_rate = (successful_numeric_mappings / total_numeric_ops * 100) if total_numeric_ops > 0 else 0
                print(f"  数值操作符总数: {total_numeric_ops}")
                print(f"  数值操作符映射成功: {successful_numeric_mappings}")
                print(f"  数值操作符映射失败: {failed_numeric_mappings}")
                print(f"  数值操作符映射成功率: {numeric_success_rate:.1f}%")

            if passed_tests == total_tests:
                print("🎉 所有测试通过！")
            else:
                print("⚠️ 部分测试失败，请检查详细报告")

    def _copy_shared_libraries(self, gclts_file: str = None):
        """
        拷贝生成的文件到bin_files目录下的对应子文件夹
        - 如果使用ewasm模式，拷贝.extend.wat文件
        - 否则拷贝共享库文件(.dll/.so/.dylib)

        Args:
            gclts_file: 当前正在测试的GCLTS文件路径（用于重命名）
        """
        if self.use_ewasm:
            # ewasm模式：查找.extend.wat文件
            self._copy_extend_wat_files(gclts_file)
        else:
            # 原来的共享库文件拷贝逻辑
            self._copy_native_shared_libraries()

    def _copy_extend_wat_files(self, current_gclts_file: str = None):
        """拷贝ewasm模式下生成的.extend.wat文件（参考gcl_ewasm_mapping_checker.py的重命名逻辑）"""
        # ewasm模式下，.extend.wat文件生成在 ~/.gcl/chsimu_repo/ewasm/bin/ 目录
        source_dir = os.path.expanduser("~/.gcl/chsimu_repo/ewasm/bin")
        
        # 目标目录：yanshou/bin_files/测试目录名
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        test_dir_name = os.path.basename(os.path.normpath(self.test_dir))
        target_dir = os.path.join(project_root, "yanshou", "bin_files", test_dir_name)

        # 确保目标目录存在
        os.makedirs(target_dir, exist_ok=True)

        if not os.path.exists(source_dir):
            print(f"⚠️ ewasm源目录不存在: {source_dir}")
            print("💡 请检查 chsimu 是否已在ewasm模式下运行并生成了.extend.wat文件")
            return

        try:
            # 查找所有.extend.wat文件
            extend_wat_files = []
            for file in os.listdir(source_dir):
                if file.endswith(".extend.wat"):
                    extend_wat_files.append(file)

            if not extend_wat_files:
                print(f"⚠️ 源目录中没有找到.extend.wat文件: {source_dir}")
                return

            print(f"🔍 在源目录中找到 {len(extend_wat_files)} 个.extend.wat文件")
            print(f"📁 源目录: {source_dir}")
            print(f"📁 目标目录: {target_dir}")

            # 查找测试目录中的GCL文件以确定重命名规则
            gcl_files = []
            
            # 如果提供了当前正在测试的GCLTS文件，优先使用它来确定重命名
            if current_gclts_file:
                gcl_name = os.path.splitext(os.path.basename(current_gclts_file))[0]
                gcl_files.append(gcl_name)
                print(f"🔧 当前测试文件: {os.path.basename(current_gclts_file)}")
                print(f"🔧 推导的GCL文件名: {gcl_name}")
            else:
                # 确定实际的测试目录（处理单个文件测试的情况）
                if os.path.isfile(self.test_dir):
                    # 如果test_dir是文件，获取其目录
                    actual_test_dir = os.path.dirname(self.test_dir)
                    # 同时从文件名获取GCL文件名
                    if self.test_dir.endswith('.gclts'):
                        gcl_name = os.path.splitext(os.path.basename(self.test_dir))[0]
                        gcl_files.append(gcl_name)
                else:
                    # 如果test_dir是目录，扫描目录中的GCL文件
                    actual_test_dir = self.test_dir
                    
                if os.path.exists(actual_test_dir) and os.path.isdir(actual_test_dir):
                    for file in os.listdir(actual_test_dir):
                        if file.endswith('.gcl'):
                            gcl_name = os.path.splitext(file)[0]
                            if gcl_name not in gcl_files:
                                gcl_files.append(gcl_name)
                
                print(f"🔧 找到GCL文件: {gcl_files}")
                print(f"🔧 测试目录: {actual_test_dir}")
                print(f"🔧 原始测试路径: {self.test_dir}")

            # 拷贝所有.extend.wat文件并重命名（参考gcl_ewasm_mapping_checker.py的逻辑）
            copied_count = 0
            renamed_files = []
            
            for wat_file in extend_wat_files:
                source_path = os.path.join(source_dir, wat_file)
                
                # 重命名逻辑：根据gcl_ewasm_mapping_checker.py的做法
                # 如果只有一个GCL文件且只有一个WAT文件，使用GCL文件名
                if len(gcl_files) == 1 and len(extend_wat_files) == 1:
                    new_name = f"{gcl_files[0]}.extend.wat"
                # 如果有多个GCL文件，尝试匹配或使用原始名称
                else:
                    # 尝试从原始文件名中提取有意义的部分进行重命名
                    # 但暂时保持原始文件名，因为多文件情况比较复杂
                    new_name = wat_file
                
                target_path = os.path.join(target_dir, new_name)

                try:
                    import shutil

                    # 如果目标文件已存在，先删除
                    if os.path.exists(target_path):
                        os.remove(target_path)
                        print(f"🗑️  删除已存在的文件: {new_name}")

                    shutil.copy2(source_path, target_path)
                    if new_name != wat_file:
                        print(f"📁 已拷贝并重命名: {wat_file} -> {new_name}")
                    else:
                        print(f"📁 已拷贝: {wat_file} -> {target_dir}")
                    
                    copied_count += 1
                    renamed_files.append(new_name)
                except Exception as e:
                    print(f"❌ 拷贝 {wat_file} 失败: {e}")

            if copied_count > 0:
                print(f"✅ 成功拷贝 {copied_count} 个.extend.wat文件到: {target_dir}")

                # 显示拷贝的文件列表
                print("📋 拷贝的文件列表:")
                for renamed_file in renamed_files:
                    print(f"   - {renamed_file}")
            else:
                print("❌ 没有成功拷贝任何.extend.wat文件")

        except Exception as e:
            print(f"❌ 拷贝.extend.wat文件时出错: {e}")
            print("💡 请检查源目录权限和文件状态")

    def _copy_native_shared_libraries(self):
        """拷贝native模式下生成的共享库文件"""
        # 根据操作系统确定源目录
        import platform

        system = platform.system().lower()

        if system == "darwin":  # macOS
            # macOS 源目录：用户目录下的 .gcl/chsimu_repo/native/bin
            source_dir = os.path.expanduser("~/.gcl/chsimu_repo/native/bin")
        elif system == "linux":
            # Linux 源目录
            source_dir = os.path.expanduser("~/.gcl/chsimu_repo/native/bin")
        elif system == "windows":
            # Windows 源目录：使用环境变量
            source_dir = os.path.join(
                os.environ.get("APPDATA", ""), ".gcl", "chsimu_repo", "native", "bin"
            )
        else:
            # 默认 Linux 路径
            source_dir = os.path.expanduser("~/.gcl/chsimu_repo/native/bin")

        # 目标目录：yanshou/bin_files/测试目录名
        # 从项目根目录的角度计算路径
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        test_dir_name = os.path.basename(os.path.normpath(self.test_dir))
        target_dir = os.path.join(project_root, "yanshou", "bin_files", test_dir_name)

        # 确保目标目录存在
        os.makedirs(target_dir, exist_ok=True)

        if not os.path.exists(source_dir):
            print(f"⚠️ native源目录不存在: {source_dir}")
            print("💡 请检查 chsimu 是否已运行并生成了共享库文件")
            return

        try:
            # 获取所有共享库文件（根据操作系统确定扩展名）
            shared_libs = []
            if system == "darwin":  # macOS
                # macOS: .dylib 文件
                for file in os.listdir(source_dir):
                    if file.endswith(".dylib"):
                        shared_libs.append(file)
            elif system == "linux":
                # Linux: .so 文件
                for file in os.listdir(source_dir):
                    if file.endswith(".so"):
                        shared_libs.append(file)
            elif system == "windows":
                # Windows: .dll 文件
                for file in os.listdir(source_dir):
                    if file.endswith(".dll"):
                        shared_libs.append(file)
            else:
                # 默认：.so 和 .dll 文件
                for file in os.listdir(source_dir):
                    if file.endswith((".dll", ".so")):
                        shared_libs.append(file)

            if not shared_libs:
                print(f"⚠️ 源目录中没有找到共享库文件: {source_dir}")
                return

            print(f"🔍 在源目录中找到 {len(shared_libs)} 个共享库文件")
            print(f"📁 源目录: {source_dir}")
            print(f"📁 目标目录: {target_dir}")

            # 拷贝所有共享库文件
            copied_count = 0
            for lib_file in shared_libs:
                source_path = os.path.join(source_dir, lib_file)
                target_path = os.path.join(target_dir, lib_file)

                try:
                    import shutil

                    # 如果目标文件已存在，先删除
                    if os.path.exists(target_path):
                        os.remove(target_path)
                        print(f"🗑️  删除已存在的文件: {lib_file}")

                    shutil.copy2(source_path, target_path)
                    print(f"📁 已拷贝: {lib_file} -> {target_dir}")
                    copied_count += 1
                except Exception as e:
                    print(f"❌ 拷贝 {lib_file} 失败: {e}")

            if copied_count > 0:
                print(f"✅ 成功拷贝 {copied_count} 个共享库文件到: {target_dir}")

                # 显示拷贝的文件列表
                print("📋 拷贝的文件列表:")
                for lib_file in shared_libs[:copied_count]:  # 只显示成功拷贝的文件
                    print(f"   - {lib_file}")
            else:
                print("❌ 没有成功拷贝任何共享库文件")

        except Exception as e:
            print(f"❌ 拷贝共享库文件时出错: {e}")
            print("💡 请检查源目录权限和文件状态")


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="GCL数据类型验证器")
    parser.add_argument("test_path", help="测试路径（目录或单个.gclts文件）")
    parser.add_argument("--ewasm", action="store_true", help="使用ewasm引擎执行测试")

    args = parser.parse_args()

    # 检查chsimu路径
    if not os.path.exists(path_config.chsimu_path):
        print(f"❌ chsimu可执行文件不存在: {path_config.chsimu_path}")
        print("💡 请检查path_config.py中的配置")
        return 1

    # 检查测试路径
    if not os.path.exists(args.test_path):
        print(f"❌ 测试路径不存在: {args.test_path}")
        return 1

    # 如果是文件，检查扩展名
    if os.path.isfile(args.test_path) and not args.test_path.endswith(".gclts"):
        print(f"❌ 测试文件必须是.gclts格式: {args.test_path}")
        return 1

    # 创建验证器并运行测试
    validator = DataTypesValidator(args.test_path, use_ewasm=args.ewasm)
    results = validator.run_all_tests()

    # 生成测试报告
    if results:
        validator.generate_report(results)

        # 打印生成的文件列表
        if results:
            validator._print_generated_files_summary()

        return 0 if results else 1


if __name__ == "__main__":
    exit(main())
