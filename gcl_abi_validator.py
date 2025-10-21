#!/usr/bin/env python3
"""
GCL ABI 验证脚本
验证 GCL 文件中的变量和函数定义与生成的 ABI JSON 文件中的信息是否一致
"""

import os
import json
import re
import sys
import argparse
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Set, Tuple, Optional

# 添加yanshou目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from path_config import path_config


class GCLABIValidator:
    def __init__(self, gcl_file: str):
        # 获取脚本文件所在的目录
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        # 项目根目录是脚本目录的父目录
        self.project_root = os.path.dirname(self.script_dir)

        self.gcl_file = gcl_file
        self.abi_file = self._generate_abi_path(gcl_file)
        self.report_dir = "yanshou/reports"

        # 确保报告目录存在
        os.makedirs(os.path.join(self.project_root, self.report_dir), exist_ok=True)

        # 解析结果
        self.gcl_variables = {}  # scope -> {name: type}
        self.gcl_functions = {}  # scope -> {name: signature}
        self.abi_variables = {}  # scope -> {name: type}
        self.abi_functions = {}  # scope -> {name: signature}

        # 验证结果
        self.validation_results = {
            "variables": {"matched": [], "missing_in_abi": [], "missing_in_gcl": [], "type_mismatch": []},
            "functions": {"matched": [], "missing_in_abi": [], "missing_in_gcl": [], "signature_mismatch": []}
        }

    def _generate_abi_path(self, gcl_file: str) -> str:
        """根据 GCL 文件路径生成对应的 ABI 文件路径"""
        # 获取 GCL 文件的相对路径
        gcl_path = Path(gcl_file)

        # 获取文件名（不含扩展名）
        gcl_name = gcl_path.stem

        # 生成 ABI 文件路径
        abi_path = f"yanshou/abi_validate/{gcl_name}.abi.json"

        return abi_path

    def generate_abi_file(self) -> None:
        """使用 transpiler_cmd 生成 ABI 文件"""
        print("🔧 生成 ABI 文件...")

        # 确保输出目录存在
        abi_dir = os.path.dirname(os.path.join(self.project_root, self.abi_file))
        os.makedirs(abi_dir, exist_ok=True)

        # 获取 GCL 文件的绝对路径
        gcl_abs_path = os.path.abspath(os.path.join(self.project_root, self.gcl_file))

        # 构建 transpiler_cmd 命令
        transpiler_cmd = path_config.transpiler_path
        cmd = [
            transpiler_cmd,
            "--contract", gcl_abs_path,
            "--abi"
        ]

        print(f"执行命令: {' '.join(cmd)}")

        # 切换到 transpiler 目录
        transpiler_dir = os.path.dirname(path_config.transpiler_path)
        original_dir = os.getcwd()

        try:
            os.chdir(transpiler_dir)

            # 执行编译
            start_time = time.time()
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
            compile_time = time.time() - start_time

            print(f"编译耗时: {compile_time:.2f}秒")
            print(f"返回码: {result.returncode}")

            if result.stdout:
                print("标准输出:")
                print(result.stdout)

            if result.stderr:
                print("错误输出:")
                print(result.stderr)

            if result.returncode == 0:
                print("✅ ABI 文件生成成功")

                # 复制生成的 ABI 文件到目标位置
                self._copy_abi_file()
            else:
                print("❌ ABI 文件生成失败")
                raise RuntimeError(f"transpiler_cmd 返回错误码: {result.returncode}")

        except subprocess.TimeoutExpired:
            print("❌ 编译超时")
            raise RuntimeError("transpiler_cmd 执行超时")
        except Exception as e:
            print(f"❌ 编译异常: {e}")
            raise
        finally:
            os.chdir(original_dir)

    def _copy_abi_file(self) -> None:
        """复制生成的 ABI 文件到目标位置"""
        # 获取 GCL 文件名（不含扩展名）
        gcl_name = Path(self.gcl_file).stem

        # 源文件路径（transpiler 生成的位置）
        source_abi = os.path.join(self.project_root, self.gcl_file.replace('.gcl', '.abi.json'))

        # 目标文件路径
        target_abi = os.path.join(self.project_root, self.abi_file)

        print(f"复制 ABI 文件: {source_abi} -> {target_abi}")

        if os.path.exists(source_abi):
            import shutil
            shutil.copy2(source_abi, target_abi)
            print("✅ ABI 文件复制成功")
        else:
            print(f"❌ 源 ABI 文件不存在: {source_abi}")
            raise FileNotFoundError(f"源 ABI 文件不存在: {source_abi}")

    def parse_gcl_file(self) -> None:
        """解析 GCL 文件，提取变量和函数定义"""
        print("🔍 解析 GCL 文件...")

        gcl_path = os.path.join(self.project_root, self.gcl_file)
        if not os.path.exists(gcl_path):
            raise FileNotFoundError(f"GCL 文件不存在: {gcl_path}")

        with open(gcl_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # 解析变量定义
        self._parse_gcl_variables(content)

        # 解析函数定义
        self._parse_gcl_functions(content)

        print(f"✅ GCL 解析完成")
        print(f"   变量: {sum(len(vars) for vars in self.gcl_variables.values())} 个")
        print(f"   export 函数: {sum(len(funcs) for funcs in self.gcl_functions.values())} 个")

    def _parse_gcl_variables(self, content: str) -> None:
        """解析 GCL 文件中的变量定义"""
        # 匹配 @scope type name; 或 @scope type name = value;
        # 支持 @global, @shard, @address 作用域
        # 处理数组类型: array<type> name
        variable_pattern = r'@(global|shard|address)\s+([a-zA-Z_][a-zA-Z0-9_<>]*)\s+([a-zA-Z_][a-zA-Z0-9_]*)\s*[;=]'

        matches = re.finditer(variable_pattern, content)
        for match in matches:
            scope = match.group(1)
            var_type = match.group(2)
            var_name = match.group(3)

            if scope not in self.gcl_variables:
                self.gcl_variables[scope] = {}

            self.gcl_variables[scope][var_name] = var_type
            print(f"   发现变量: {scope}.{var_name}: {var_type}")

    def _parse_gcl_functions(self, content: str) -> None:
        """解析 GCL 文件中的函数定义"""
        # 匹配 @scope function return_type name(params) 或 @scope function name(params)
        # 支持 export 关键字和修饰符（如 public export）
        function_pattern = r'@(global|shard|address)\s+function\s+(?:([a-zA-Z_][a-zA-Z0-9_]*)\s+)?([a-zA-Z_][a-zA-Z0-9_]*)\s*\(([^)]*)\)\s*(?:[^{]*export[^{]*)?\s*{'

        matches = re.finditer(function_pattern, content)
        for match in matches:
            scope = match.group(1)
            return_type = match.group(2) or "void"  # 如果没有返回类型，默认为 void
            func_name = match.group(3)
            params_str = match.group(4).strip()

            # 检查是否是 export 函数
            # 获取函数定义前的文本，检查是否有 export 关键字
            start_pos = match.start()
            line_start = content.rfind('\n', 0, start_pos) + 1
            end_pos = content.find('\n', start_pos)
            if end_pos == -1:
                end_pos = len(content)
            function_line = content[line_start:end_pos]

            # 更精确的 export 检测：export 必须在函数名和 { 之间
            is_export = False
            # 检查 export 是否在正确的位置（函数名和 { 之间）
            # 支持 public export 等修饰符
            export_match = re.search(r'\)\s+(?:public\s+)?export\s*{', function_line)
            is_export = export_match is not None

            # 调试信息
            print(f"      调试: {func_name} - 函数行: {function_line.strip()}")
            print(f"      调试: {func_name} - export 匹配: {export_match}")
            print(f"      调试: {func_name} - is_export: {is_export}")

            # 解析参数
            params = []
            if params_str:
                param_parts = params_str.split(',')
                for param in param_parts:
                    param = param.strip()
                    if param:
                        # 简单的参数解析，格式: type name
                        param_match = re.match(r'([a-zA-Z_][a-zA-Z0-9_<>]*)\s+([a-zA-Z_][a-zA-Z0-9_]*)', param)
                        if param_match:
                            param_type = param_match.group(1)
                            param_name = param_match.group(2)
                            params.append(f"{param_type} {param_name}")
                        else:
                            # 处理数组类型参数
                            array_match = re.match(r'array<([^>]+)>', param)
                            if array_match:
                                params.append(f"array<{array_match.group(1)}>")
                            else:
                                params.append(param)

            if scope not in self.gcl_functions:
                self.gcl_functions[scope] = {}

            signature = f"{return_type}({', '.join(params)})"
            # 只保存 export 函数
            if is_export:
                self.gcl_functions[scope][func_name] = signature
                print(f"   发现 export 函数: {scope}.{func_name}: {signature}")
            else:
                print(f"   发现内部函数: {scope}.{func_name}: {signature} (跳过)")

    def parse_abi_file(self) -> None:
        """解析 ABI JSON 文件，提取变量和函数信息"""
        print("🔍 解析 ABI JSON 文件...")

        abi_path = os.path.join(self.project_root, self.abi_file)
        if not os.path.exists(abi_path):
            raise FileNotFoundError(f"ABI 文件不存在: {abi_path}")

        with open(abi_path, 'r', encoding='utf-8') as f:
            abi_data = json.load(f)

        if not abi_data or not isinstance(abi_data, list):
            raise ValueError("ABI 文件格式错误")

        contract_data = abi_data[0]  # 取第一个合约

        # 解析状态变量
        self._parse_abi_variables(contract_data)

        # 解析函数
        self._parse_abi_functions(contract_data)

        print(f"✅ ABI 解析完成")
        print(f"   变量: {sum(len(vars) for vars in self.abi_variables.values())} 个")
        print(f"   函数: {sum(len(funcs) for funcs in self.abi_functions.values())} 个")

    def _parse_abi_variables(self, contract_data: Dict) -> None:
        """解析 ABI 中的状态变量"""
        state_variables = contract_data.get("StateVariables", [])

        for var in state_variables:
            scope = var.get("scope", "unknown")
            name = var.get("name", "")
            data_type = var.get("dataType", "")

            if scope not in self.abi_variables:
                self.abi_variables[scope] = {}

            self.abi_variables[scope][name] = data_type
            print(f"   发现变量: {scope}.{name}: {data_type}")

    def _parse_abi_functions(self, contract_data: Dict) -> None:
        """解析 ABI 中的函数"""
        functions = contract_data.get("Functions", [])

        for func in functions:
            scope = func.get("scope", "unknown")
            name = func.get("name", "")
            params = func.get("params", [])

            # 构建函数签名
            param_signatures = []
            for param in params:
                param_type = param.get("type", "")
                param_name = param.get("name", "")
                if param_name:
                    param_signatures.append(f"{param_type} {param_name}")
                else:
                    param_signatures.append(param_type)

            signature = f"void({', '.join(param_signatures)})"  # ABI 中通常不包含返回类型

            if scope not in self.abi_functions:
                self.abi_functions[scope] = {}

            self.abi_functions[scope][name] = signature
            print(f"   发现函数: {scope}.{name}: {signature}")

    def validate_variables(self) -> None:
        """验证变量定义的一致性"""
        print("\n🔍 验证变量定义...")

        all_scopes = set(self.gcl_variables.keys()) | set(self.abi_variables.keys())

        for scope in all_scopes:
            gcl_vars = self.gcl_variables.get(scope, {})
            abi_vars = self.abi_variables.get(scope, {})

            # 检查 GCL 中有但 ABI 中没有的变量
            for var_name in gcl_vars:
                if var_name not in abi_vars:
                    self.validation_results["variables"]["missing_in_abi"].append(f"{scope}.{var_name}")
                    print(f"   ❌ 变量缺失于 ABI: {scope}.{var_name}")
                else:
                    gcl_type = gcl_vars[var_name]
                    abi_type = abi_vars[var_name]

                    if self._types_match(gcl_type, abi_type):
                        self.validation_results["variables"]["matched"].append(f"{scope}.{var_name}")
                        print(f"   ✅ 变量匹配: {scope}.{var_name} ({gcl_type} -> {abi_type})")
                    else:
                        self.validation_results["variables"]["type_mismatch"].append(f"{scope}.{var_name} (GCL: {gcl_type}, ABI: {abi_type})")
                        print(f"   ⚠️  类型不匹配: {scope}.{var_name} (GCL: {gcl_type}, ABI: {abi_type})")

            # 检查 ABI 中有但 GCL 中没有的变量
            for var_name in abi_vars:
                if var_name not in gcl_vars:
                    self.validation_results["variables"]["missing_in_gcl"].append(f"{scope}.{var_name}")
                    print(f"   ❌ 变量缺失于 GCL: {scope}.{var_name}")

    def _types_match(self, gcl_type: str, abi_type: str) -> bool:
        """检查类型是否匹配"""
        # 处理数组类型
        if "array<" in gcl_type and "array(" in abi_type:
            return True

        # 处理结构体类型 (BallotResult -> chsimu.Ballot.BallotResult)
        if gcl_type == "BallotResult" and "BallotResult" in abi_type:
            return True

        # 处理基本类型
        type_mapping = {
            "uint32": "uint32",
            "uint64": "uint64",
            "address": "address",
            "string": "string",
            "array": "array"
        }

        mapped_gcl_type = type_mapping.get(gcl_type, gcl_type)
        return mapped_gcl_type == abi_type

    def validate_functions(self) -> None:
        """验证函数定义的一致性"""
        print("\n🔍 验证函数定义...")

        all_scopes = set(self.gcl_functions.keys()) | set(self.abi_functions.keys())

        for scope in all_scopes:
            gcl_funcs = self.gcl_functions.get(scope, {})
            abi_funcs = self.abi_functions.get(scope, {})

            # 检查 GCL 中的 export 函数
            for func_name in gcl_funcs:
                if func_name not in abi_funcs:
                    self.validation_results["functions"]["missing_in_abi"].append(f"{scope}.{func_name}")
                    print(f"   ❌ 函数缺失于 ABI: {scope}.{func_name}")
                else:
                    gcl_sig = gcl_funcs[func_name]
                    abi_sig = abi_funcs[func_name]

                    if self._signatures_match(gcl_sig, abi_sig):
                        self.validation_results["functions"]["matched"].append(f"{scope}.{func_name}")
                        print(f"   ✅ 函数匹配: {scope}.{func_name}")
                    else:
                        self.validation_results["functions"]["signature_mismatch"].append(f"{scope}.{func_name} (GCL: {gcl_sig}, ABI: {abi_sig})")
                        print(f"   ⚠️  签名不匹配: {scope}.{func_name}")
                        print(f"      GCL: {gcl_sig}")
                        print(f"      ABI: {abi_sig}")

            # 检查 ABI 中有但 GCL 中没有的函数（只报告非内部函数）
            for func_name in abi_funcs:
                if not func_name.startswith("__") and func_name not in gcl_funcs:
                    self.validation_results["functions"]["missing_in_gcl"].append(f"{scope}.{func_name}")
                    print(f"   ❌ 函数缺失于 GCL: {scope}.{func_name}")

    def _signatures_match(self, gcl_sig: str, abi_sig: str) -> bool:
        """检查函数签名是否匹配"""
        # 简单的签名匹配，主要检查参数类型
        gcl_params = self._extract_params(gcl_sig)
        abi_params = self._extract_params(abi_sig)

        if len(gcl_params) != len(abi_params):
            return False

        for gcl_param, abi_param in zip(gcl_params, abi_params):
            if not self._param_types_match(gcl_param, abi_param):
                return False

        return True

    def _extract_params(self, signature: str) -> List[str]:
        """从函数签名中提取参数列表"""
        # 提取括号内的参数部分
        match = re.search(r'\((.*)\)', signature)
        if not match:
            return []

        params_str = match.group(1)
        if not params_str.strip():
            return []

        # 分割参数
        params = []
        current_param = ""
        paren_count = 0

        for char in params_str:
            if char == '<':
                paren_count += 1
            elif char == '>':
                paren_count -= 1
            elif char == ',' and paren_count == 0:
                params.append(current_param.strip())
                current_param = ""
                continue

            current_param += char

        if current_param.strip():
            params.append(current_param.strip())

        return params

    def _param_types_match(self, gcl_param: str, abi_param: str) -> bool:
        """检查参数类型是否匹配"""
        # 提取类型部分
        gcl_type = gcl_param.split()[0] if ' ' in gcl_param else gcl_param
        abi_type = abi_param.split()[0] if ' ' in abi_param else abi_param

        # 处理数组类型 (array<string> -> array string)
        if gcl_type.startswith("array<") and abi_type == "array":
            return True

        return self._types_match(gcl_type, abi_type)

    def generate_detailed_comparison(self) -> None:
        """生成详细的对比说明"""
        print("\n📋 生成详细对比说明...")

        comparison_file = os.path.join(self.project_root, self.report_dir, "detailed_comparison.md")

        with open(comparison_file, 'w', encoding='utf-8') as f:
            f.write("# GCL ABI 详细对比说明\n\n")

            f.write("## 概述\n\n")
            f.write(f"- **GCL 文件**: `{self.gcl_file}`\n")
            f.write(f"- **ABI 文件**: `{self.abi_file}`\n")
            f.write(f"- **生成时间**: {self._get_current_time()}\n\n")

            # 变量对比
            f.write("## 变量对比\n\n")
            f.write("| 作用域 | 变量名 | GCL 类型 | ABI 类型 | 状态 |\n")
            f.write("|--------|--------|----------|----------|------|\n")

            all_scopes = set(self.gcl_variables.keys()) | set(self.abi_variables.keys())
            for scope in sorted(all_scopes):
                gcl_vars = self.gcl_variables.get(scope, {})
                abi_vars = self.abi_variables.get(scope, {})

                all_vars = set(gcl_vars.keys()) | set(abi_vars.keys())
                for var_name in sorted(all_vars):
                    gcl_type = gcl_vars.get(var_name, "❌ 缺失")
                    abi_type = abi_vars.get(var_name, "❌ 缺失")

                    if var_name in gcl_vars and var_name in abi_vars:
                        if self._types_match(gcl_type, abi_type):
                            status = "✅ 匹配"
                        else:
                            status = "⚠️ 类型不匹配"
                    elif var_name in gcl_vars:
                        status = "❌ ABI 中缺失"
                    else:
                        status = "❌ GCL 中缺失"

                    f.write(f"| {scope} | {var_name} | {gcl_type} | {abi_type} | {status} |\n")

            # 函数对比
            f.write("\n## 函数对比\n\n")
            f.write("| 作用域 | 函数名 | GCL 签名 | ABI 签名 | 状态 |\n")
            f.write("|--------|--------|----------|----------|------|\n")

            for scope in sorted(all_scopes):
                gcl_funcs = self.gcl_functions.get(scope, {})
                abi_funcs = self.abi_functions.get(scope, {})

                all_funcs = set(gcl_funcs.keys()) | set(abi_funcs.keys())
                for func_name in sorted(all_funcs):
                    gcl_sig = gcl_funcs.get(func_name, "❌ 缺失")
                    abi_sig = abi_funcs.get(func_name, "❌ 缺失")

                    if func_name in gcl_funcs and func_name in abi_funcs:
                        if self._signatures_match(gcl_sig, abi_sig):
                            status = "✅ 匹配"
                        else:
                            status = "⚠️ 签名不匹配"
                    elif func_name in gcl_funcs:
                        status = "❌ ABI 中缺失"
                    else:
                        status = "❌ GCL 中缺失"

                    f.write(f"| {scope} | {func_name} | {gcl_sig} | {abi_sig} | {status} |\n")

            # 类型映射说明
            f.write("\n## 类型映射说明\n\n")
            f.write("### 基本类型映射\n")
            f.write("- `uint32` ↔ `uint32`\n")
            f.write("- `uint64` ↔ `uint64`\n")
            f.write("- `address` ↔ `address`\n")
            f.write("- `string` ↔ `string`\n")
            f.write("- `array` ↔ `array`\n\n")

            f.write("### 复杂类型映射\n")
            f.write("- `array<Proposal>` ↔ `array(chsimu.Ballot.Proposal)`\n")
            f.write("- `array<uint64>` ↔ `array(uint64)`\n")
            f.write("- `BallotResult` ↔ `chsimu.Ballot.BallotResult`\n\n")

            f.write("### 函数签名映射\n")
            f.write("- `array<string> names` ↔ `array string`\n")
            f.write("- `uint32 proposal_index` ↔ `uint32 proposal_index`\n")
            f.write("- `uint32 case_num` ↔ `uint32 case_num`\n\n")

            f.write(f"详细对比说明已保存到: `{comparison_file}`\n")

        print(f"✅ 详细对比说明已生成: {comparison_file}")

    def generate_report(self) -> None:
        """生成验证报告"""
        print("\n📊 生成验证报告...")

        # 生成文件名（基于GCL文件名）
        gcl_basename = os.path.splitext(os.path.basename(self.gcl_file))[0]
        report_filename = f"{gcl_basename}_abi_validation_report.md"
        
        # 确保 abi_validate 目录存在
        abi_validate_dir = os.path.join(self.project_root, "yanshou/reports/abi_validate")
        os.makedirs(abi_validate_dir, exist_ok=True)
        
        # 生成单独的报告文件
        individual_report_file = os.path.join(abi_validate_dir, report_filename)
        
        # 同时生成汇总报告（保持向后兼容）
        summary_report_file = os.path.join(self.project_root, self.report_dir, "gcl_abi_validation_report.md")

        # 写入单独的报告文件
        with open(individual_report_file, 'w', encoding='utf-8') as f:
            f.write(f"# {gcl_basename} ABI 验证报告\n\n")

            f.write("## 验证概述\n\n")
            f.write(f"- **GCL 文件**: `{self.gcl_file}`\n")
            f.write(f"- **ABI 文件**: `{self.abi_file}`\n")
            f.write(f"- **验证时间**: {self._get_current_time()}\n\n")

            # 添加详细的 GCL 和 ABI 对比
            f.write("## GCL 和 ABI 文件详细对比\n\n")

            # 变量对比表格
            f.write("### 变量对比\n\n")
            f.write("| 作用域 | 变量名 | GCL 类型 | ABI 类型 | 状态 |\n")
            f.write("|--------|--------|----------|----------|------|\n")

            all_scopes = set(self.gcl_variables.keys()) | set(self.abi_variables.keys())
            for scope in sorted(all_scopes):
                gcl_vars = self.gcl_variables.get(scope, {})
                abi_vars = self.abi_variables.get(scope, {})

                all_vars = set(gcl_vars.keys()) | set(abi_vars.keys())
                for var_name in sorted(all_vars):
                    gcl_type = gcl_vars.get(var_name, "❌ 缺失")
                    abi_type = abi_vars.get(var_name, "❌ 缺失")

                    if var_name in gcl_vars and var_name in abi_vars:
                        if self._types_match(gcl_type, abi_type):
                            status = "✅ 匹配"
                        else:
                            status = "⚠️ 类型不匹配"
                    elif var_name in gcl_vars:
                        status = "❌ ABI 中缺失"
                    else:
                        status = "❌ GCL 中缺失"

                    f.write(
                        f"| {scope} | {var_name} | {gcl_type} | {abi_type} | {status} |\n"
                    )

            f.write("\n")

            # 函数对比表格
            f.write("### 函数对比\n\n")
            f.write("| 作用域 | 函数名 | GCL 签名 | ABI 签名 | 状态 |\n")
            f.write("|--------|--------|----------|----------|------|\n")

            for scope in sorted(all_scopes):
                gcl_funcs = self.gcl_functions.get(scope, {})
                abi_funcs = self.abi_functions.get(scope, {})

                all_funcs = set(gcl_funcs.keys()) | set(abi_funcs.keys())
                for func_name in sorted(all_funcs):
                    # 跳过 relay 函数
                    if func_name.startswith("__relaylambda_"):
                        continue
                        
                    gcl_sig = gcl_funcs.get(func_name, "❌ 缺失")
                    abi_sig = abi_funcs.get(func_name, "❌ 缺失")
                    
                    if func_name in gcl_funcs and func_name in abi_funcs:
                        if self._signatures_match(gcl_sig, abi_sig):
                            status = "✅ 匹配"
                        else:
                            status = "⚠️ 签名不匹配"
                    elif func_name in gcl_funcs:
                        status = "❌ ABI 中缺失"
                    else:
                        status = "❌ GCL 中缺失"
                    
                    f.write(
                        f"| {scope} | {func_name} | {gcl_sig} | {abi_sig} | {status} |\n"
                    )

            f.write("\n")

            # 类型映射说明
            f.write("### 类型映射说明\n\n")
            f.write("#### 基本类型映射\n")
            f.write("- `uint32` ↔ `uint32`\n")
            f.write("- `uint64` ↔ `uint64`\n")
            f.write("- `address` ↔ `address`\n")
            f.write("- `string` ↔ `string`\n")
            f.write("- `array` ↔ `array`\n\n")

            f.write("#### 复杂类型映射\n")
            f.write("- `array<Proposal>` ↔ `array(chsimu.Ballot.Proposal)`\n")
            f.write("- `array<uint64>` ↔ `array(uint64)`\n")
            f.write("- `BallotResult` ↔ `chsimu.Ballot.BallotResult`\n\n")

            f.write("#### 函数签名映射\n")
            f.write("- `array<string> names` ↔ `array string`\n")
            f.write("- `uint32 proposal_index` ↔ `uint32 proposal_index`\n")
            f.write("- `uint32 case_num` ↔ `uint32 case_num`\n\n")

            # 变量验证结果
            f.write("## 变量验证结果\n\n")
            f.write(f"- **匹配**: {len(self.validation_results['variables']['matched'])} 个\n")
            f.write(f"- **ABI 中缺失**: {len(self.validation_results['variables']['missing_in_abi'])} 个\n")
            f.write(f"- **GCL 中缺失**: {len(self.validation_results['variables']['missing_in_gcl'])} 个\n")
            f.write(f"- **类型不匹配**: {len(self.validation_results['variables']['type_mismatch'])} 个\n\n")

            if self.validation_results['variables']['matched']:
                f.write("### 匹配的变量\n")
                for var in self.validation_results['variables']['matched']:
                    f.write(f"- ✅ {var}\n")
                f.write("\n")

            if self.validation_results['variables']['missing_in_abi']:
                f.write("### ABI 中缺失的变量\n")
                for var in self.validation_results['variables']['missing_in_abi']:
                    f.write(f"- ❌ {var}\n")
                f.write("\n")

            if self.validation_results['variables']['missing_in_gcl']:
                f.write("### GCL 中缺失的变量\n")
                for var in self.validation_results['variables']['missing_in_gcl']:
                    f.write(f"- ❌ {var}\n")
                f.write("\n")

            if self.validation_results['variables']['type_mismatch']:
                f.write("### 类型不匹配的变量\n")
                for var in self.validation_results['variables']['type_mismatch']:
                    f.write(f"- ⚠️  {var}\n")
                f.write("\n")

            # 函数验证结果
            f.write("## 函数验证结果\n\n")
            f.write(f"- **匹配**: {len(self.validation_results['functions']['matched'])} 个\n")
            f.write(f"- **ABI 中缺失**: {len(self.validation_results['functions']['missing_in_abi'])} 个\n")
            f.write(f"- **GCL 中缺失**: {len(self.validation_results['functions']['missing_in_gcl'])} 个\n")
            f.write(f"- **签名不匹配**: {len(self.validation_results['functions']['signature_mismatch'])} 个\n\n")

            if self.validation_results['functions']['matched']:
                f.write("### 匹配的函数\n")
                for func in self.validation_results['functions']['matched']:
                    f.write(f"- ✅ {func}\n")
                f.write("\n")

            if self.validation_results['functions']['missing_in_abi']:
                f.write("### ABI 中缺失的函数\n")
                for func in self.validation_results['functions']['missing_in_abi']:
                    f.write(f"- ❌ {func}\n")
                f.write("\n")

            if self.validation_results['functions']['missing_in_gcl']:
                f.write("### GCL 中缺失的函数\n")
                for func in self.validation_results['functions']['missing_in_gcl']:
                    f.write(f"- ❌ {func}\n")
                f.write("\n")

            if self.validation_results['functions']['signature_mismatch']:
                f.write("### 签名不匹配的函数\n")
                for func in self.validation_results['functions']['signature_mismatch']:
                    f.write(f"- ⚠️  {func}\n")
                f.write("\n")

            # 总结
            f.write("## 验证总结\n\n")
            total_vars = len(self.validation_results['variables']['matched']) + len(self.validation_results['variables']['missing_in_abi']) + len(self.validation_results['variables']['missing_in_gcl']) + len(self.validation_results['variables']['type_mismatch'])
            total_funcs = len(self.validation_results['functions']['matched']) + len(self.validation_results['functions']['missing_in_abi']) + len(self.validation_results['functions']['missing_in_gcl']) + len(self.validation_results['functions']['signature_mismatch'])

            if total_vars > 0:
                var_success_rate = len(self.validation_results['variables']['matched']) / total_vars * 100
                f.write(f"- **变量验证成功率**: {var_success_rate:.1f}% ({len(self.validation_results['variables']['matched'])}/{total_vars})\n")

            if total_funcs > 0:
                func_success_rate = len(self.validation_results['functions']['matched']) / total_funcs * 100
                f.write(f"- **函数验证成功率**: {func_success_rate:.1f}% ({len(self.validation_results['functions']['matched'])}/{total_funcs})\n")

            f.write(f"\n详细报告已保存到: `{individual_report_file}`\n")

        print(f"✅ 验证报告已生成: {individual_report_file}")
        
        # 同时生成汇总报告（保持向后兼容）
        with open(summary_report_file, 'w', encoding='utf-8') as f:
            f.write("# GCL ABI 验证汇总报告\n\n")
            f.write(f"## 验证概述\n\n")
            f.write(f"- **GCL 文件**: `{self.gcl_file}`\n")
            f.write(f"- **ABI 文件**: `{self.abi_file}`\n")
            f.write(f"- **验证时间**: {self._get_current_time()}\n\n")
            
            # 添加验证结果摘要
            f.write("## 验证结果摘要\n\n")
            total_vars = len(self.validation_results['variables']['matched']) + len(self.validation_results['variables']['missing_in_abi']) + len(self.validation_results['variables']['missing_in_gcl']) + len(self.validation_results['variables']['type_mismatch'])
            total_funcs = len(self.validation_results['functions']['matched']) + len(self.validation_results['functions']['missing_in_abi']) + len(self.validation_results['functions']['missing_in_gcl']) + len(self.validation_results['functions']['signature_mismatch'])
            
            if total_vars > 0:
                var_success_rate = len(self.validation_results['variables']['matched']) / total_vars * 100
                f.write(f"- **变量验证成功率**: {var_success_rate:.1f}% ({len(self.validation_results['variables']['matched'])}/{total_vars})\n")
            
            if total_funcs > 0:
                func_success_rate = len(self.validation_results['functions']['matched']) / total_funcs * 100
                f.write(f"- **函数验证成功率**: {func_success_rate:.1f}% ({len(self.validation_results['functions']['matched'])}/{total_funcs})\n")
            
            f.write(f"\n详细报告已保存到: `{individual_report_file}`\n")

    def print_generated_files_summary(self):
        """打印生成的文件统计信息（参考 gcl_cpp_mapping_checker.py 的格式）"""
        print("\n" + "="*60)
        print("📁 生成文件统计")
        print("="*60)

        # 统计 yanshou/abi_validate 目录下的所有 ABI 文件
        abi_validate_dir = os.path.join(self.project_root, "yanshou/abi_validate")
        abi_files = []
        if os.path.exists(abi_validate_dir):
            for file in os.listdir(abi_validate_dir):
                if file.endswith('.abi.json'):
                    abi_files.append(file)

        # 统计 yanshou/reports/abi_validate 目录下的所有验证报告文件
        reports_dir = os.path.join(self.project_root, "yanshou/reports/abi_validate")
        report_files = []
        if os.path.exists(reports_dir):
            for file in os.listdir(reports_dir):
                if file.endswith('_abi_validation_report.md'):
                    report_files.append(file)

        # 显示 ABI 文件
        if abi_files:
            print(f"\n🔧 ABI文件 ({len(abi_files)} 个):")
            print(f"  📂 {abi_validate_dir}/")
            for abi_file in sorted(abi_files):
                print(f"    - {abi_file}")
        else:
            print("\n🔧 ABI文件: 未找到")

        # 显示报告文件
        if report_files:
            print(f"\n📊 验证报告文件 ({len(report_files)} 个):")
            print(f"  📂 {reports_dir}/")
            for report_file in sorted(report_files):
                print(f"    - {report_file}")
        else:
            print("\n📊 验证报告文件: 未找到")

        print(f"\n📈 总计: {len(abi_files)} 个ABI文件, {len(report_files)} 个验证报告文件")
        print("="*60)

    def _get_current_time(self) -> str:
        """获取当前时间字符串"""
        import time
        return time.strftime('%Y-%m-%d %H:%M:%S')

    def run_validation(self) -> None:
        """运行完整的验证流程"""
        print("🚀 开始 GCL ABI 验证")
        print(f"GCL 文件: {self.gcl_file}")
        print(f"ABI 文件: {self.abi_file}")
        print("=" * 60)

        try:
            # 解析 GCL 文件
            self.parse_gcl_file()

            # 检查 ABI 文件是否存在，如果不存在则生成
            abi_abs_path = os.path.join(self.project_root, self.abi_file)
            if not os.path.exists(abi_abs_path):
                print(f"ABI 文件不存在，正在生成: {self.abi_file}")
                self.generate_abi_file()
            else:
                print(f"ABI 文件已存在: {self.abi_file}")

            # 解析 ABI 文件
            self.parse_abi_file()

            # 执行验证
            self.validate_variables()
            self.validate_functions()

            # 生成报告
            self.generate_report()

            # 生成详细对比说明
            self.generate_detailed_comparison()

            # 打印生成的文件统计信息
            self.print_generated_files_summary()

            print("\n✅ 验证完成！")

        except Exception as e:
            print(f"\n❌ 验证失败: {e}")
            import traceback
            traceback.print_exc()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='GCL ABI 验证脚本')
    parser.add_argument('input_path', help='GCL 文件路径或包含 GCL 文件的目录路径')
    parser.add_argument('--recursive', '-r', action='store_true', help='递归搜索子目录中的 GCL 文件')

    args = parser.parse_args()

    # 检查输入路径是否存在
    if not os.path.exists(args.input_path):
        print(f"❌ 输入路径不存在: {args.input_path}")
        sys.exit(1)

    # 获取所有需要验证的 GCL 文件
    gcl_files = []
    
    if os.path.isfile(args.input_path):
        # 单个文件
        if args.input_path.endswith('.gcl'):
            gcl_files.append(args.input_path)
        else:
            print(f"❌ 输入文件不是 GCL 文件: {args.input_path}")
            sys.exit(1)
    elif os.path.isdir(args.input_path):
        # 目录
        print(f"📁 扫描目录: {args.input_path}")
        
        if args.recursive:
            # 递归搜索
            for root, dirs, files in os.walk(args.input_path):
                for file in files:
                    if file.endswith('.gcl'):
                        gcl_files.append(os.path.join(root, file))
        else:
            # 只搜索当前目录
            for file in os.listdir(args.input_path):
                if file.endswith('.gcl'):
                    gcl_files.append(os.path.join(args.input_path, file))
        
        print(f"🔍 找到 {len(gcl_files)} 个 GCL 文件")
        
        if not gcl_files:
            print("❌ 在指定目录中未找到 GCL 文件")
            sys.exit(1)
    else:
        print(f"❌ 输入路径既不是文件也不是目录: {args.input_path}")
        sys.exit(1)

    # 显示 GCL 文件信息（参考 gcl_cpp_mapping_checker.py 的格式）
    if len(gcl_files) > 1:
        print(f"\n{os.path.dirname(gcl_files[0])}/目录下有 {len(gcl_files)} 个 GCL合约文件。")
        for gcl_file in gcl_files:
            print(f"  - {os.path.basename(gcl_file)}")
        print()
    elif len(gcl_files) == 1:
        # 单个文件也显示文件信息
        print(f"\n找到 1 个 GCL 文件:")
        print(f"  - {os.path.basename(gcl_files[0])}")
        print()

    # 批量验证
    if len(gcl_files) == 1:
        # 单个文件
        print(f"🧪 验证单个 GCL 文件: {gcl_files[0]}")
        validator = GCLABIValidator(gcl_files[0])
        validator.run_validation()
    else:
        # 多个文件，批量验证
        print(f"🧪 开始批量验证 {len(gcl_files)} 个 GCL 文件")
        print("=" * 60)
        
        # 创建汇总报告
        summary_results = []
        
        for i, gcl_file in enumerate(gcl_files, 1):
            print(f"\n[{i}/{len(gcl_files)}] 验证文件: {gcl_file}")
            print("-" * 50)
            
            try:
                validator = GCLABIValidator(gcl_file)
                validator.run_validation()
                
                # 收集验证结果
                summary_results.append({
                    'file': gcl_file,
                    'status': 'success',
                    'variables_matched': len(validator.validation_results['variables']['matched']),
                    'variables_total': len(validator.validation_results['variables']['matched']) + len(validator.validation_results['variables']['missing_in_abi']) + len(validator.validation_results['variables']['missing_in_gcl']) + len(validator.validation_results['variables']['type_mismatch']),
                    'functions_matched': len(validator.validation_results['functions']['matched']),
                    'functions_total': len(validator.validation_results['functions']['matched']) + len(validator.validation_results['functions']['missing_in_abi']) + len(validator.validation_results['functions']['missing_in_gcl']) + len(validator.validation_results['functions']['signature_mismatch'])
                })
                
            except Exception as e:
                print(f"❌ 验证失败: {e}")
                summary_results.append({
                    'file': gcl_file,
                    'status': 'failed',
                    'error': str(e)
                })
        
        # 生成批量验证汇总报告
        generate_batch_summary_report(summary_results)
        
        print("\n" + "=" * 60)
        print("🎯 批量验证完成！")
        print(f"📊 总文件数: {len(gcl_files)}")
        print(f"✅ 成功: {len([r for r in summary_results if r['status'] == 'success'])}")
        print(f"❌ 失败: {len([r for r in summary_results if r['status'] == 'failed'])}")


def generate_batch_summary_report(summary_results: List[Dict]):
    """生成批量验证汇总报告"""
    # 获取脚本文件所在的目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    # 项目根目录是脚本目录的父目录
    project_root = os.path.dirname(script_dir)
    
    # 创建报告目录（批量验证汇总报告放在 yanshou/reports 目录下）
    report_dir = os.path.join(project_root, "yanshou/reports")
    os.makedirs(report_dir, exist_ok=True)
    
    # 生成报告文件名（固定名称，不按日期）
    report_file = os.path.join(report_dir, "batch_abi_validation_summary.md")
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("# GCL ABI 批量验证汇总报告\n\n")
        f.write(f"**生成时间:** {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**文件总数:** {len(summary_results)}\n\n")
        
        # 验证结果汇总
        f.write("## 验证结果汇总\n\n")
        f.write("| 序号 | 文件路径 | 验证状态 | 变量匹配 | 函数匹配 | 备注 |\n")
        f.write("|------|----------|----------|----------|----------|------|\n")
        
        for i, result in enumerate(summary_results, 1):
            if result['status'] == 'success':
                var_rate = f"{result['variables_matched']}/{result['variables_total']}" if result['variables_total'] > 0 else "0/0"
                func_rate = f"{result['functions_matched']}/{result['functions_total']}" if result['functions_total'] > 0 else "0/0"
                f.write(f"| {i} | `{result['file']}` | ✅ 成功 | {var_rate} | {func_rate} | - |\n")
            else:
                f.write(f"| {i} | `{result['file']}` | ❌ 失败 | - | - | {result['error']} |\n")
        
        # 统计信息
        f.write("\n## 统计信息\n\n")
        successful_results = [r for r in summary_results if r['status'] == 'success']
        failed_results = [r for r in summary_results if r['status'] == 'failed']
        
        f.write("| 项目 | 数量 |\n")
        f.write("|------|------|\n")
        f.write(f"| 成功 | {len(successful_results)} |\n")
        f.write(f"| 失败 | {len(failed_results)} |\n")
        f.write(f"| 总计 | {len(summary_results)} |\n\n")
        
        if successful_results:
            total_vars_matched = sum(r['variables_matched'] for r in successful_results)
            total_vars = sum(r['variables_total'] for r in successful_results)
            total_funcs_matched = sum(r['functions_matched'] for r in successful_results)
            total_funcs = sum(r['functions_total'] for r in successful_results)
            
            if total_vars > 0:
                var_success_rate = total_vars_matched / total_vars * 100
                f.write(f"- **总体变量验证成功率**: {var_success_rate:.1f}% ({total_vars_matched}/{total_vars})\n")
            
            if total_funcs > 0:
                func_success_rate = total_funcs_matched / total_funcs * 100
                f.write(f"- **总体函数验证成功率**: {func_success_rate:.1f}% ({total_funcs_matched}/{total_funcs})\n")
        
        f.write(f"\n详细报告已保存到: `{report_file}`\n")
    
    print(f"📄 批量验证汇总报告已保存到: {report_file}")


if __name__ == "__main__":
    main()
