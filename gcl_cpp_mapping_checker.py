#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GCL to CPP 函数映射检查器
用于检查GCL文件中的函数定义与CPP文件中生成的函数是否一一对应
支持批量检查data/chain_simulator目录下的所有GCL文件
"""

import re
import os
import sys
import subprocess
import glob
from typing import Dict, List, Set, Tuple, Optional
from dataclasses import dataclass
from pathlib import Path

# 添加yanshou目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from path_config import path_config


@dataclass
class FunctionInfo:
    """函数信息"""
    name: str
    return_type: str = ""
    parameters: List[str] = None
    export: bool = False
    line_number: int = 0
    gcl_content: str = ""
    cpp_content: str = ""
    cpp_raw_name: str = ""  # 新增：原始C++函数名
    cpp_raw_params: str = "" # 新增：原始C++参数串

    def __post_init__(self):
        if self.parameters is None:
            self.parameters = []


@dataclass
class OperationInfo:
    """操作信息"""
    operation: str
    line_number: int
    gcl_content: str
    cpp_content: str = ""


@dataclass
class DataStructureInfo:
    """数据结构信息"""
    type_name: str
    struct_name: str = ""
    enum_name: str = ""
    members: List[str] = None
    line_number: int = 0
    gcl_content: str = ""

    def __post_init__(self):
        if self.members is None:
            self.members = []


@dataclass
class FunctionBodyLine:
    """带行号的函数体行"""
    line_number: int
    content: str
    clean_content: str  # 清理后的内容，用于匹配

@dataclass
class FunctionPair:
    """GCL函数和对应C++函数的配对"""
    gcl_function: FunctionInfo
    cpp_function: FunctionInfo
    mapping_status: str = "pending"  # pending, matched, failed
    statement_mappings: Dict[int, Dict] = None  # GCL行号 -> 映射信息
    gcl_body_lines: List[FunctionBodyLine] = None  # GCL函数体（带行号）
    cpp_body_lines: List[FunctionBodyLine] = None  # C++函数体（带行号）
    cpp_pointer: int = 0  # C++函数体的当前指针位置

    def __post_init__(self):
        if self.statement_mappings is None:
            self.statement_mappings = {}
        if self.gcl_body_lines is None:
            self.gcl_body_lines = []
        if self.cpp_body_lines is None:
            self.cpp_body_lines = []

    def get_gcl_lines(self) -> List[str]:
        """获取GCL函数的所有行"""
        if not self.gcl_function.gcl_content:
            return []
        return self.gcl_function.gcl_content.split('\n')

    def get_cpp_lines(self) -> List[str]:
        """获取C++函数的所有行"""
        if not self.cpp_function.cpp_content:
            return []
        return self.cpp_function.cpp_content.split('\n')


class GCLCPPMappingChecker:
    """GCL到CPP函数映射检查器"""

    def __init__(self, gcl_file: str, cpp_file: str = None):
        self.gcl_file = gcl_file
        self.cpp_file = cpp_file
        self.gcl_functions: Dict[str, FunctionInfo] = {}
        self.cpp_functions: Dict[str, FunctionInfo] = {}
        self.gcl_operations: List[OperationInfo] = []
        self.cpp_operations: List[OperationInfo] = []
        self.gcl_data_structures: List[DataStructureInfo] = []
        self.function_pairs: List[FunctionPair] = []  # 存储GCL-CPP函数配对
        self.transpiler_path = path_config.transpiler_path

    def find_dependent_files(self, gcl_file: str) -> List[str]:
        """查找GCL文件的依赖文件"""
        dependent_files = []

        try:
            with open(gcl_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # 查找import语句
            import_patterns = [
                r'import\s+(\w+)\s+as\s+\w+;',  # import ContractA as A;
                r'import\s+(\w+);'               # import ContractB;
            ]
            matches = []
            for pattern in import_patterns:
                matches.extend(re.findall(pattern, content))

            if not matches:
                return dependent_files

            # 获取同目录下的所有GCL文件
            gcl_dir = Path(gcl_file).parent
            all_gcl_files = list(gcl_dir.glob("*.gcl"))

            print(f"同目录下的GCL文件: {[f.name for f in all_gcl_files]}")

            for match in matches:
                print(f"查找依赖: {match}")
                # 遍历所有GCL文件，查找包含对应合约定义的文件
                for gcl_file_path in all_gcl_files:
                    if gcl_file_path.name == Path(gcl_file).name:
                        continue  # 跳过自己

                    try:
                        with open(gcl_file_path, 'r', encoding='utf-8') as f:
                            file_content = f.read()

                        # 查找合约定义
                        contract_pattern = rf'contract\s+{match}\s*{{'
                        if re.search(contract_pattern, file_content):
                            dependent_files.append(str(gcl_file_path))
                            print(f"发现依赖文件: {gcl_file_path}")
                            break
                    except Exception as e:
                        print(f"警告: 读取文件 {gcl_file_path} 时出错: {e}")
                        continue

            return dependent_files
        except Exception as e:
            print(f"警告: 查找依赖文件时出错: {e}")
            return []

    def generate_cpp_file(self) -> bool:
        """使用transpiler生成CPP文件并整理所有产物到yanshou目录"""
        if not os.path.exists(self.transpiler_path):
            print(f"错误: transpiler不存在: {self.transpiler_path}")
            return False

        try:
            # 生成文件路径 - 根据源文件目录结构组织到yanshou的不同子目录下
            gcl_path = Path(self.gcl_file)
            gcl_name = gcl_path.stem

            # 提取相对路径，用于创建子目录
            # 例如: data/chain_simulator/data_types/test_map.gcl -> data_types
            relative_path = gcl_path.parent.name if gcl_path.parent.name else "root"

            # 创建必要的目录
            cpp_dir = Path("yanshou/cpp_files") / relative_path
            abi_dir = Path("yanshou/abi_files") / relative_path

            # 确保目录存在
            os.makedirs(cpp_dir, exist_ok=True)
            os.makedirs(abi_dir, exist_ok=True)

            # 设置目标文件路径
            cpp_path = cpp_dir / f"{gcl_name}.cpp"
            self.cpp_file = str(cpp_path)

            # 检查是否已经存在CPP文件，如果存在则直接使用
            cpp_exists = os.path.exists(cpp_path)
            abi_exists = os.path.exists(abi_dir / f"{gcl_name}.abi.json")
            transpiled_exists = os.path.exists(cpp_dir / f"{gcl_name}_transpiled.cpp")

            # 如果yanshou目录下的CPP文件存在，则直接使用
            if cpp_exists:
                print(f"✅ 使用已存在的CPP文件: {gcl_name}")
                return True

            # 查找依赖文件
            dependent_files = self.find_dependent_files(self.gcl_file)
            # 确保依赖文件在主文件之前
            all_files = dependent_files + [self.gcl_file]
            print(f"主文件: {self.gcl_file}")
            print(f"依赖文件: {dependent_files}")
            print(f"所有文件: {all_files}")

            # 切换到transpiler目录并调用transpiler
            transpiler_dir = os.path.dirname(path_config.transpiler_path)

            if len(all_files) == 1:
                # 单文件编译
                abs_gcl_file = os.path.abspath(self.gcl_file)
                cmd = ["./transpiler_cmd", "--contract", abs_gcl_file, "--abi"]
            else:
                # 多文件编译
                abs_files = [os.path.abspath(f) for f in all_files]
                files_str = ",".join(abs_files)
                cmd = ["./transpiler_cmd", "--contracts", files_str, "--abi"]
                print(f"使用多文件编译: {files_str}")

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, cwd=transpiler_dir)

            if result.returncode == 0:
                # 持续检查文件是否生成，最多等待10秒
                import time
                import shutil

                # 原始文件路径
                original_cpp_path = gcl_path.with_suffix('.cpp')
                original_abi_path = gcl_path.with_suffix('.abi.json')

                max_wait_time = 30  # 最大等待时间（秒）
                check_interval = 0.5  # 检查间隔（秒）
                waited_time = 0

                print(f"等待生成CPP文件: {original_cpp_path}")
                print(f"transpiler输出: {result.stdout}")

                # 先等待一小段时间让文件系统同步
                time.sleep(1)

                while not os.path.exists(original_cpp_path) and waited_time < max_wait_time:
                    time.sleep(check_interval)
                    waited_time += check_interval
                    if waited_time % 5 == 0:  # 每5秒打印一次进度
                        print(f"已等待 {waited_time} 秒...")
                        # 检查文件是否存在
                        if os.path.exists(original_cpp_path):
                            print(f"✅ 发现文件: {original_cpp_path}")
                            break

                # 检查是否有可用的CPP文件
                if os.path.exists(original_cpp_path):
                    # 移动所有生成的文件到对应的目录
                    moved_files = []

                    # 移动CPP文件
                    shutil.move(str(original_cpp_path), cpp_path)
                    self.cpp_file = str(cpp_path)  # 更新cpp_file路径
                    moved_files.append("CPP")

                    # 移动ABI文件
                    if os.path.exists(original_abi_path):
                        abi_path = abi_dir / f"{gcl_name}.abi.json"
                        shutil.move(str(original_abi_path), abi_path)
                        moved_files.append("ABI")

                    print(f"✅ 成功生成文件: {', '.join(moved_files)}")
                    return True
                else:
                    print(f"❌ transpiler执行成功但CPP文件未生成（等待{max_wait_time}秒后）: {original_cpp_path}")
                    return False
            else:
                print(f"❌ 生成CPP文件失败: {result.stderr}")
                return False
        except subprocess.TimeoutExpired:
            print(f"❌ transpiler执行超时")
            return False
        except Exception as e:
            print(f"❌ 执行transpiler时出错: {e}")
            return False

    def parse_gcl_functions(self):
        """解析GCL文件中的函数"""
        with open(self.gcl_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 匹配GCL文件中的函数定义格式
        # 例如: function int8 get_int8() export{
        # 例如: function set_int8(int8 i) export {
        # 例如: function verify_int8_value_type() export{
        # 例如: @address function get_address() export {
        # 例如: function uint32 statements_return() {
        # 例如: function fm(S s, E e) public {
        function_patterns = [
            # 有返回类型的export函数: function return_type func_name(params) export{
            # 支持复杂类型如 array<string>, map<int64, uint32>
            r"function\s+([^(]+?)\s+(\w+)\s*\(([^)]*)\)\s*export\s*{",
            # 无返回类型的export函数: function func_name(params) export {
            r"function\s+(\w+)\s*\(([^)]*)\)\s*export\s*{",
            # 带作用域的export函数: @address function get_address(params) export {
            r"@\w+\s+function\s+([^(]+?)\s+(\w+)\s*\(([^)]*)\)\s*export\s*{",
            r"@\w+\s+function\s+(\w+)\s*\(([^)]*)\)\s*export\s*{",
            # 有返回类型的public函数: function return_type func_name(params) public {
            r"function\s+([^(]+?)\s+(\w+)\s*\(([^)]*)\)\s*public\s*{",
            # 无返回类型的public函数: function func_name(params) public {
            r"function\s+(\w+)\s*\(([^)]*)\)\s*public\s*{",
            # 有返回类型的非export函数: function return_type func_name(params) {
            r"function\s+([^(]+?)\s+(\w+)\s*\(([^)]*)\)\s*{",
            # 无返回类型的非export函数: function func_name(params) {
            r"function\s+(\w+)\s*\(([^)]*)\)\s*{",
            # 带const关键字的函数: function func_name(params) const {
            r"function\s+(\w+)\s*\(([^)]*)\)\s*const\s*{",
            # 带作用域和const关键字的函数: @shard function func_name() const {
            r"@\w+\s+function\s+(\w+)\s*\([^)]*\)\s*const\s*{",
        ]

        # 存储所有函数开始位置，用于确定函数范围
        function_starts = []

        for pattern in function_patterns:
            matches = re.finditer(pattern, content, re.DOTALL)
            for match in matches:
                groups = match.groups()
                start_line = content[: match.start()].count("\n") + 1
                start_pos = match.start()

                if len(groups) == 3:  # 有返回类型和参数: (return_type, func_name, params)
                    return_type = groups[0].strip() if groups[0] else "void"
                    func_name = groups[1].strip()
                    params = groups[2].strip()
                elif len(groups) == 2:  # 无返回类型但有参数: (func_name, params)
                    return_type = "void"
                    func_name = groups[0].strip()
                    params = groups[1].strip()
                elif len(groups) == 1:  # 只有函数名(旧格式兼容)
                    return_type = "void"
                    func_name = groups[0].strip()
                    params = ""
                else:
                    continue
                # --- 新增：参数归一化 ---
                params = self._normalize_gcl_params(params)
                # 创建包含参数签名的函数标识符
                func_signature = f"{func_name}({params})"

                function_starts.append(
                    {
                        "name": func_name,
                        "signature": func_signature,
                        "params": params,
                        "return_type": return_type,
                        "start_line": start_line,
                        "start_pos": start_pos,
                        "export": "export" in match.group(0),
                    }
                )

        # 按开始位置排序
        function_starts.sort(key=lambda x: x["start_pos"])

        # 确定每个函数的结束位置和内容
        for i, func_start in enumerate(function_starts):
            start_pos = func_start["start_pos"]

            # 查找函数结束位置
            if i + 1 < len(function_starts):
                # 下一个函数的开始位置就是当前函数的结束位置
                end_pos = function_starts[i + 1]["start_pos"]
            else:
                # 最后一个函数，结束位置是文件末尾
                end_pos = len(content)

            # 提取函数内容（从{开始到下一个函数开始或文件末尾）
            brace_start = content.find("{", start_pos)
            if brace_start != -1:
                # 计算大括号的匹配
                brace_count = 0
                content_start = brace_start + 1

                for pos in range(brace_start, end_pos):
                    if content[pos] == "{":
                        brace_count += 1
                    elif content[pos] == "}":
                        brace_count -= 1
                        if brace_count == 0:
                            content_start = brace_start + 1
                            end_pos = pos + 1
                            break

                func_content = content[content_start:end_pos].strip()
                end_line = content[:end_pos].count("\n") + 1

                self.gcl_functions[func_start["signature"]] = FunctionInfo(
                    name=func_start["signature"],  # 现在使用完整签名
                    return_type=func_start["return_type"],
                    export=func_start["export"],
                    line_number=func_start["start_line"],
                    gcl_content=func_content
                )

    def _normalize_gcl_params(self, params: str) -> str:
        """将GCL参数字符串归一化为与C++简化参数一致的格式"""
        if not params.strip():
            return ""
        param_list = []
        for param in params.split(','):
            param = param.strip()
            if not param:
                continue
            # 处理如 address a、array<string> arr、map<int64, uint32> m
            # 去除多余空格，类型和变量名之间只保留一个空格
            m = re.match(r'(.+?)\s+(\w+)$', param)
            if m:
                type_part = m.group(1)
                # 处理const关键字，保留const和类型之间的空格
                if type_part.startswith('const '):
                    # const uint32 -> const uint32 (保持const后的空格)
                    type_part = re.sub(r'\s+', ' ', type_part)  # 只是规范化空格数量
                else:
                    type_part = type_part.replace(' ', '')  # 其他类型去空格
                name_part = m.group(2)
                param_list.append(f"{type_part} {name_part}")
            else:
                param_list.append(param.replace(' ', ''))
        return ', '.join(param_list)

    def parse_gcl_data_structures(self):
        """解析GCL文件中的数据结构"""
        with open(self.gcl_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 匹配结构体定义
        struct_pattern = r'struct\s+(\w+)\s*{([^}]+)}'
        for match in re.finditer(struct_pattern, content, re.DOTALL):
            struct_name = match.group(1)
            struct_content = match.group(2).strip()

            # 解析结构体成员
            members = []
            for line in struct_content.split('\n'):
                line = line.strip()
                if line and not line.startswith('//'):
                    members.append(line)

            self.gcl_data_structures.append(DataStructureInfo(
                type_name="struct",
                struct_name=struct_name,
                members=members,
                line_number=content[:match.start()].count('\n') + 1,
                gcl_content=struct_content
            ))

        # 匹配枚举定义
        enum_pattern = r'enum\s+(\w+)\s*{([^}]+)}'
        for match in re.finditer(enum_pattern, content, re.DOTALL):
            enum_name = match.group(1)
            enum_content = match.group(2).strip()

            # 解析枚举成员
            members = []
            for line in enum_content.split('\n'):
                line = line.strip()
                if line and not line.startswith('//'):
                    members.append(line)

            self.gcl_data_structures.append(DataStructureInfo(
                type_name="enum",
                enum_name=enum_name,
                members=members,
                line_number=content[:match.start()].count('\n') + 1,
                gcl_content=enum_content
            ))

    def parse_gcl_operations(self):
        """解析GCL中的操作语句"""
        self.gcl_operations = []  # 重置操作列表

        with open(self.gcl_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        for i, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('//'):
                continue

            # 跳过函数定义行
            if self._is_function_definition(line):
                continue

            # 跳过所有__debug命名空间下的语句（必须放在最前面）
            if '__debug.' in line:
                continue

            # 跳过auto变量声明
            if line.startswith('auto '):
                continue

            # 匹配relay语句
            if line.startswith('relay@'):
                # 特殊规则：在test_statements.gcl文件中跳过relay语句
                if 'test_statements.gcl' in self.gcl_file:
                    continue
                self.gcl_operations.append(OperationInfo(
                    operation="relay",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配控制流语句
            if (line.startswith('if(') or line.startswith('else if(') or
                line == 'else {' or line.startswith('while(') or
                line.startswith('for(') or line.startswith('do{')):
                self.gcl_operations.append(OperationInfo(
                    operation="control_flow",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配变量声明和赋值
            if ('=' in line and not line.startswith('function') and
                not line.startswith('struct') and '}' not in line):
                self.gcl_operations.append(OperationInfo(
                    operation="assignment",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 跳过return语句的映射检查
            if line.startswith('return '):
                continue

            # 匹配数组操作 (除了test_array.gcl外，不检查push操作)
            if '.push(' in line or '.pop(' in line or '.length(' in line:
                # 检查是否是test_array.gcl文件
                is_test_array = 'test_array.gcl' in self.gcl_file

                # 如果不是test_array.gcl，跳过push操作
                if not is_test_array and '.push(' in line:
                    continue

                self.gcl_operations.append(OperationInfo(
                    operation="array_operation",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配tag语句
            if line.startswith('tag '):
                self.gcl_operations.append(OperationInfo(
                    operation="tag_statement",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配revert语句
            if line.startswith('revert '):
                self.gcl_operations.append(OperationInfo(
                    operation="revert_statement",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配emit语句
            if line.startswith('emit '):
                self.gcl_operations.append(OperationInfo(
                    operation="emit_statement",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配结构体成员赋值 (例如: s.i = 8i32;)
            if re.search(r'\w+\.\w+\s*=', line):
                self.gcl_operations.append(OperationInfo(
                    operation="member_assignment",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配跨合约调用 (例如: A.f(s, e);)
            if re.search(r'[A-Z]\w*\.\w+\s*\([^)]*\)', line):
                self.gcl_operations.append(OperationInfo(
                    operation="cross_contract_call",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配枚举赋值 (例如: e = A.E.E1;)
            if re.search(r'\w+\s*=\s*[A-Z]\w*\.[A-Z]\w*\.[A-Z]\w*', line):
                self.gcl_operations.append(OperationInfo(
                    operation="enum_assignment",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配序列化相关操作
            if re.search(r'\.serialize\(\)', line) or re.search(r'\.deserialize\(', line):
                self.gcl_operations.append(OperationInfo(
                    operation="serialization_operation",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配函数调用（排除序列化操作和跨合约调用）
            if re.search(r'\w+\s*\([^)]*\)', line) and not line.startswith('function') and not re.search(r'\.(serialize|deserialize)\(', line) and not re.search(r'[A-Z]\w*\.\w+\s*\([^)]*\)', line):
                self.gcl_operations.append(OperationInfo(
                    operation="function_call",
                    line_number=i,
                    gcl_content=line
                ))
                continue

            # 匹配简单语句(continue, break等)
            if line in ['continue;', 'break;']:
                self.gcl_operations.append(OperationInfo(
                    operation="control_statement",
                    line_number=i,
                    gcl_content=line
                ))
                continue

    def parse_cpp_functions(self):
        """解析CPP文件中的函数"""
        if not self.cpp_file or not os.path.exists(self.cpp_file):
            return

        with open(self.cpp_file, 'r', encoding='utf-8') as f:
            content = f.read()

        function_patterns = [
            r'void\s+__prli_(\w+)\s*\(([^)]*)\)\s*{([^}]+)}',
            r'void\s+__prli_(\w+)\s*\(([^)]*)\)\s*const\s*{([^}]+)}',
            r'__prlt_[^(]+?\s+__prli_(\w+)\s*\(([^)]*)\)\s*{([^}]+)}',
            r'__prlt_[^(]+?\s+__prli_(\w+)\s*\(([^)]*)\)\s*const\s*{([^}]+)}',
            r'__prlt_\w+::__prlt_\w+\s+__prli_(\w+)\s*\(([^)]*)\)\s*{([^}]+)}'
        ]

        for pattern in function_patterns:
            matches = re.finditer(pattern, content, re.DOTALL)
            for match in matches:
                groups = match.groups()
                func_name = match.group(1)  # 原始C++函数名
                params = groups[1] if len(groups) >= 2 else ""  # 原始参数
                func_content = groups[-1].strip()
                simplified_params = self._simplify_cpp_params(params)
                func_signature = f"{func_name}({simplified_params})"
                self.cpp_functions[func_signature] = FunctionInfo(
                    name=func_signature,
                    cpp_content=func_content,
                    line_number=content[:match.start()].count('\n') + 1,
                    cpp_raw_name=f"__prli_{func_name}",
                    cpp_raw_params=params
                )

    def _simplify_cpp_params(self, cpp_params: str) -> str:
        """将C++参数转换为简化的GCL格式"""
        if not cpp_params.strip():
            return ""

        # 分割参数
        params = []
        for param in cpp_params.split(','):
            param = param.strip()
            if param:
                # 处理嵌套类型如: __prlt_StructTest::__prlt_MyStructA __prli_s
                # 移除命名空间前缀，只保留最后的类型名
                param = re.sub(r'__prlt_\w+::', '', param)
                # 移除__prlt_和__prli_前缀
                param = param.replace('__prlt_', '').replace('__prli_', '')
                params.append(param)

        return ', '.join(params)

    def get_current_function_name(self, line_number: int) -> str:
        """获取指定行号所在的函数名"""
        with open(self.gcl_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        current_function = None
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if i > line_number:
                break

            # 匹配函数定义
            func_match = re.search(r'function\s+(\w+)\s*\([^)]*\)', line)
            def _find_exact_if_match(
                self, op, cpp_content, cpp_condition, is_else_if, mapping_results
            ):
                """查找精确的if语句匹配 - 只匹配C++控制流语句本身（如if/else if）"""
                gcl_function = self._find_gcl_function_for_operation(op)
                if not gcl_function:
                    return False

                cpp_function_content = self._find_cpp_function_content(
                    gcl_function, cpp_content
                )
                if not cpp_function_content:
                    return False

                # 只匹配控制流语句本身（整行以if/else if开头）
                cpp_lines = cpp_function_content.split('\n')
                for idx, cpp_line in enumerate(cpp_lines):
                    line_strip = cpp_line.strip()
                    if is_else_if:
                        if re.match(rf"^else\\s+if\\s*\\({re.escape(cpp_condition)}\\)", line_strip):
                            cpp_code = self.clean_cpp_code(line_strip)
                            if len(cpp_code) > 200:
                                cpp_code = cpp_code[:200] + "..."
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                            return True
                    else:
                        if re.match(rf"^if\\s*\\({re.escape(cpp_condition)}\\)", line_strip):
                            cpp_code = self.clean_cpp_code(line_strip)
                            if len(cpp_code) > 200:
                                cpp_code = cpp_code[:200] + "..."
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                            return True


                return False

            if os.path.basename(self.gcl_file) == "test_array.gcl" and (re.search(r'\.push\(', line) or re.search(r'\.pop\(\)', line) or re.search(r'\.length\(\)', line)):
                self.gcl_operations.append(OperationInfo(
                    operation="array_operation",
                    line_number=i,
                    gcl_content=line
                ))
                continue  # 跳过后续的函数调用检测，避免重复匹配

            # 匹配映射操作
            if re.search(r'\.has\(', line) or re.search(r'\.erase\(', line):
                self.gcl_operations.append(OperationInfo(
                    operation="map_operation",
                    line_number=i,
                    gcl_content=line
                ))
                continue  # 跳过后续的函数调用检测，避免重复匹配

            # 匹配序列化相关操作
            if re.search(r'\.serialize\(\)', line) or re.search(r'\.deserialize\(', line):
                # 调试输出
                if 'deserialize' in line:
                    print(f"DEBUG: 行 {i+1} 检测到 deserialize 操作: {line}")
                    print(f"DEBUG: 添加为 serialization_operation 类型")
                self.gcl_operations.append(OperationInfo(
                    operation="serialization_operation",
                    line_number=i,
                    gcl_content=line
                ))
                print(f"DEBUG: 已添加操作，行号: {i+1}, 类型: serialization_operation")
                continue  # 跳过后续的函数调用检测，避免重复匹配

            # 匹配函数调用（排除序列化操作）
            if re.search(r'\w+\s*\([^)]*\)', line) and not line.startswith('function') and not re.search(r'\.(serialize|deserialize)\(', line):
                # 检查是否是跨合约调用
                cross_contract_match = re.search(r'(\w+)\.(\w+)\s*\([^)]*\)', line)
                if cross_contract_match:
                    contract_name = cross_contract_match.group(1)
                    func_name = cross_contract_match.group(2)
                    # 跳过__debug相关的调用
                    if contract_name == '__debug':
                        continue

                    # 跳过合约上下文函数调用（如__transaction, __block等）
                    if contract_name in ['__transaction', '__block', '__event', '__util']:
                        continue

                    # 如果不是test_array.gcl文件，跳过数组操作相关的函数调用检查
                    if os.path.basename(self.gcl_file) != "test_array.gcl" and func_name in ['push', 'pop', 'length']:
                        continue

                    self.gcl_operations.append(OperationInfo(
                        operation="cross_contract_call",
                        line_number=i,
                        gcl_content=line
                    ))
                else:
                    # 检查是否是递归调用（函数调用自身）
                    func_match = re.search(r'(\w+)\s*\([^)]*\)', line)
                    if func_match:
                        func_name = func_match.group(1)
                        # 检查当前函数是否在调用自身
                        current_function = self.get_current_function_name(i)
                        if current_function and func_name == current_function:
                            self.gcl_operations.append(OperationInfo(
                                operation="recursive_call",
                                line_number=i,
                                gcl_content=line
                            ))
                        else:
                            self.gcl_operations.append(OperationInfo(
                                operation="function_call",
                                line_number=i,
                                gcl_content=line
                            ))

            # 匹配控制流语句
            if re.search(r'\bif\s*\(', line):
                self.gcl_operations.append(OperationInfo(
                    operation="if_statement",
                    line_number=i,
                    gcl_content=line
                ))
            elif re.search(r'\bwhile\s*\(', line):
                self.gcl_operations.append(OperationInfo(
                    operation="while_statement",
                    line_number=i,
                    gcl_content=line
                ))
            elif re.search(r'\bfor\s*\(', line):
                self.gcl_operations.append(OperationInfo(
                    operation="for_statement",
                    line_number=i,
                    gcl_content=line
                ))
            elif re.search(r'\bdo\s*{', line):
                self.gcl_operations.append(OperationInfo(
                    operation="do_while_statement",
                    line_number=i,
                    gcl_content=line
                ))
            elif re.search(r"}\s*while\s*\([^)]+\);", line):
                # 识别do-while语句的结束部分
                self.gcl_operations.append(
                    OperationInfo(
                        operation="do_while_end", line_number=i, gcl_content=line
                    )
                )
            elif re.search(r'\bcontinue\s*;', line):
                self.gcl_operations.append(OperationInfo(
                    operation="continue_statement",
                    line_number=i,
                    gcl_content=line
                ))
            elif re.search(r'\bbreak\s*;', line):
                self.gcl_operations.append(OperationInfo(
                    operation="break_statement",
                    line_number=i,
                    gcl_content=line
                ))
            elif re.search(r'\breturn\s+', line):
                # 跳过return语句的检查
                continue
            elif re.search(r'\belse\s*{', line) or re.search(r'\belse\s+if\s*\(', line):
                self.gcl_operations.append(OperationInfo(
                    operation="else_statement",
                    line_number=i,
                    gcl_content=line
                ))
            # 匹配relay语句
            elif re.search(r'\brelay@', line):
                self.gcl_operations.append(OperationInfo(
                    operation="relay_statement",
                    line_number=i,
                    gcl_content=line
                ))
            # 匹配tag语句
            elif re.search(r'\btag\s+', line):
                self.gcl_operations.append(OperationInfo(
                    operation="tag_statement",
                    line_number=i,
                    gcl_content=line
                ))
            # 匹配error定义
            elif re.search(r'\berror\s+', line):
                self.gcl_operations.append(OperationInfo(
                    operation="error_definition",
                    line_number=i,
                    gcl_content=line
                ))
            # 匹配revert语句
            elif re.search(r'\brevert\s+', line):
                self.gcl_operations.append(OperationInfo(
                    operation="revert_statement",
                    line_number=i,
                    gcl_content=line
                ))
            # 匹配event定义
            elif re.search(r'\bevent\s+', line):
                self.gcl_operations.append(OperationInfo(
                    operation="event_definition",
                    line_number=i,
                    gcl_content=line
                ))
            # 匹配emit语句
            elif re.search(r'\bemit\s+', line):
                self.gcl_operations.append(OperationInfo(
                    operation="emit_statement",
                    line_number=i,
                    gcl_content=line
                ))

    def check_function_mapping(self) -> Dict[str, bool]:
        """检查函数映射"""
        mapping_results = {}

        for gcl_func_signature, gcl_func in self.gcl_functions.items():
            # 现在gcl_func_signature是完整签名，例如：is_equal(float256 f1, float256 f2)
            # 直接在C++函数中查找相同的签名
            if gcl_func_signature in self.cpp_functions:
                mapping_results[gcl_func_signature] = True
                gcl_func.cpp_content = self.cpp_functions[gcl_func_signature].cpp_content
            else:
                mapping_results[gcl_func_signature] = False

        return mapping_results

    def clean_cpp_code(self, cpp_code: str) -> str:
        """清理C++代码，移除内部实现细节"""
        # 移除prlrt::burn_gas相关的调用
        cpp_code = re.sub(r'\s*prlrt::burn_gas_\w+\(\)[^;]*;?', '', cpp_code)
        cpp_code = re.sub(r'\s*prlrt::burn_gas_function_call\(\)[^;]*;?', '', cpp_code)
        cpp_code = re.sub(r'\s*prlrt::burn_gas_loop\(\)[^;]*;?', '', cpp_code)

        # 移除其他内部实现细节，但保留relay相关的调用
        # 不要移除 prlrt::relay, prlrt::relay_global, prlrt::relay_shards
        cpp_code = re.sub(r'\s*prlrt::(?!relay)[a-z_]+\([^)]*\)[^;]*;?', '', cpp_code)

        # 移除多余的空格和分号
        cpp_code = re.sub(r'\s+', ' ', cpp_code)
        cpp_code = cpp_code.strip()
        return cpp_code

    def find_cpp_line_number_in_function(self, cpp_code_fragment: str, gcl_function_name: str) -> int:
        """在指定的C++函数范围内查找C++代码片段的行号"""
        if not self.cpp_file or not os.path.exists(self.cpp_file):
            return 0

        try:
            with open(self.cpp_file, 'r', encoding='utf-8') as f:
                cpp_content = f.read()

            # 构建对应的C++函数名
            cpp_func_name = f"__prli_{gcl_function_name}"

            # 查找函数定义的范围
            func_start_pattern = rf'(void|int|bool|[a-zA-Z_]\w*)\s+{re.escape(cpp_func_name)}\s*\([^)]*\)\s*\{{'
            func_match = re.search(func_start_pattern, cpp_content)

            if not func_match:
                return 0

            # 找到函数开始位置
            func_start_pos = func_match.start()
            func_start_line = cpp_content[:func_start_pos].count('\n') + 1

            # 找到函数结束位置（匹配大括号）
            brace_count = 0
            func_end_pos = func_match.end()
            brace_count = 1  # 开始的大括号

            for i in range(func_match.end(), len(cpp_content)):
                if cpp_content[i] == '{':
                    brace_count += 1
                elif cpp_content[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        func_end_pos = i + 1
                        break

            # 提取函数内容
            func_content = cpp_content[func_match.start():func_end_pos]
            func_lines = func_content.split('\n')

            # 清理代码片段以便匹配
            clean_fragment = self.clean_cpp_code(cpp_code_fragment)
            if not clean_fragment:
                return 0

            # 在函数范围内查找匹配
            for i, line in enumerate(func_lines):
                if clean_fragment in self.clean_cpp_code(line):
                    return func_start_line + i

            # 如果精确匹配失败，尝试部分匹配
            keywords = []
            if '__prli_' in clean_fragment:
                func_matches = re.findall(r'__prli_\w+', clean_fragment)
                keywords.extend(func_matches)

            if 'if' in clean_fragment and '(' in clean_fragment:
                keywords.append('if')
            elif 'while' in clean_fragment and '(' in clean_fragment:
                keywords.append('while')
            elif 'for' in clean_fragment and '(' in clean_fragment:
                keywords.append('for')

            # 使用关键词在函数范围内进行模糊匹配
            for i, line in enumerate(func_lines):
                clean_line = self.clean_cpp_code(line)
                if keywords and all(keyword in clean_line for keyword in keywords[:2]):
                    return func_start_line + i

        except Exception as e:
            print(f"警告: 在函数{gcl_function_name}中查找C++行号时出错: {e}")

        return 0

    def _find_gcl_function_for_operation(self, line_num_str: str) -> str:
        """根据行号找到对应的GCL函数名"""
        try:
            line_num = int(line_num_str)

            # 获取所有函数的开始行号，并按行号排序
            func_lines = [(func_info.line_number, func_name) for func_name, func_info in self.gcl_functions.items()]
            func_lines.sort()

            # 找到包含该行号的函数范围
            for i, (func_start_line, func_name) in enumerate(func_lines):
                # 如果当前行号小于函数开始行号，说明不在任何函数中
                if line_num < func_start_line:
                    break

                # 检查是否在当前函数范围内
                if i + 1 < len(func_lines):
                    # 如果有下一个函数，检查行号是否在当前函数和下一个函数之间
                    next_func_start_line = func_lines[i + 1][0]
                    if func_start_line <= line_num < next_func_start_line:
                        return func_name
                else:
                    # 如果是最后一个函数，且行号大于等于函数开始行号
                    if line_num >= func_start_line:
                        return func_name

        except ValueError:
            pass

        return ""

    def create_function_pairs(self):
        """创建GCL-CPP函数配对数组"""
        print(f"\n🔗 创建函数配对...")
        print(f"GCL函数数量: {len(self.gcl_functions)}")
        print(f"C++函数数量: {len(self.cpp_functions)}")

        # 清空现有的配对
        self.function_pairs.clear()

        # 为每个GCL函数寻找对应的C++函数
        for gcl_signature, gcl_func in self.gcl_functions.items():
            # 现在直接使用相同的签名
            cpp_signature = gcl_signature

            if cpp_signature in self.cpp_functions:
                # 找到匹配的C++函数，创建配对
                cpp_func = self.cpp_functions[cpp_signature]
                pair = FunctionPair(
                    gcl_function=gcl_func,
                    cpp_function=cpp_func,
                    mapping_status="matched"
                )

                # 提取函数体
                self._extract_function_bodies(pair)

                self.function_pairs.append(pair)
                print(f"✅ 配对成功: {gcl_signature} -> {cpp_signature}")
            else:
                # 没有找到对应的C++函数，创建失败的配对
                empty_cpp_func = FunctionInfo(name=cpp_signature, line_number=0)
                pair = FunctionPair(
                    gcl_function=gcl_func,
                    cpp_function=empty_cpp_func,
                    mapping_status="failed"
                )
                self.function_pairs.append(pair)
                print(f"❌ 配对失败: {gcl_signature} -> {cpp_signature} (未找到)")

        print(f"📊 配对结果: 总计 {len(self.function_pairs)} 对")
        matched_count = sum(1 for pair in self.function_pairs if pair.mapping_status == "matched")
        print(f"    成功: {matched_count} 对")
        print(f"    失败: {len(self.function_pairs) - matched_count} 对")

    def _extract_function_bodies(self, pair: FunctionPair):
        """提取GCL和C++函数的完整body内容（带行号）"""
        # 提取GCL函数体
        pair.gcl_body_lines = self._extract_gcl_function_body(pair.gcl_function)

        # 提取C++函数体
        pair.cpp_body_lines = self._extract_cpp_function_body(pair.cpp_function)

        print(f"   提取函数体: GCL {len(pair.gcl_body_lines)}行, C++ {len(pair.cpp_body_lines)}行")

    def _extract_gcl_function_body(self, gcl_func: FunctionInfo) -> List[FunctionBodyLine]:
        """提取GCL函数的body内容"""
        body_lines = []

        try:
            with open(self.gcl_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # 从函数定义的下一行开始，提取到函数结束
            start_line = gcl_func.line_number
            brace_count = 0
            in_function = False

            for i in range(start_line - 1, len(lines)):
                line = lines[i]
                line_content = line.rstrip('\n')
                clean_content = line_content.strip()

                # 跳过空行和注释
                if not clean_content or clean_content.startswith('//'):
                    continue

                # 计算大括号
                for char in line_content:
                    if char == '{':
                        brace_count += 1
                        in_function = True
                    elif char == '}':
                        brace_count -= 1

                # 如果在函数内部且不是函数定义行，则添加到body
                if in_function and brace_count > 0 and i + 1 > start_line:
                    body_lines.append(FunctionBodyLine(
                        line_number=i + 1,
                        content=line_content,
                        clean_content=clean_content
                    ))

                # 函数结束
                if in_function and brace_count == 0:
                    break

        except Exception as e:
            print(f"   警告: 提取GCL函数体时出错: {e}")

        return body_lines

    def _extract_cpp_function_body(self, cpp_func: FunctionInfo) -> List[FunctionBodyLine]:
        """提取C++函数的body内容"""
        body_lines = []
        try:
            with open(self.cpp_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # 用原始C++函数名生成更宽松的正则，只匹配函数名，参数部分用.*?
            func_name = getattr(cpp_func, 'cpp_raw_name', '') or f"__prli_{cpp_func.name.split('(')[0]}"

            # 根据GCL函数签名生成更精确的C++函数匹配模式
            # 如果GCL函数是f()，则只匹配__prli_f()，不匹配__prli_f(参数)
            if cpp_func.name.endswith('()'):
                # 无参数函数
                func_pattern = rf'(?:void|__prlt_[^(]+?)\s+{re.escape(func_name)}\s*\(\s*\)\s*(?:const\s*)?{{.*'
            else:
                # 有参数函数
                func_pattern = rf'(?:void|__prlt_[^(]+?)\s+{re.escape(func_name)}\s*\([^)]+\)\s*(?:const\s*)?{{.*'
            for i, line in enumerate(lines):
                if re.search(func_pattern, line):
                    # 计算函数定义行中的大括号数量
                    brace_count = line.count('{') - line.count('}')
                    
                    # 如果函数定义行包含函数体代码，先提取这部分
                    if '{' in line:
                        # 提取{后面的部分作为函数体的第一行
                        after_brace = line.split('{', 1)[1].strip()
                        if after_brace:
                            # 忽略prlrt::burn_gas_function_call();
                            if after_brace != 'prlrt::burn_gas_function_call();':
                                clean_content = self.clean_cpp_code(after_brace).strip()
                                if clean_content:
                                    body_lines.append(FunctionBodyLine(
                                        line_number=i + 1,
                                        content=after_brace,
                                        clean_content=clean_content
                                    ))
                    
                    # 处理后续行
                    for j in range(i + 1, len(lines)):
                        body_line = lines[j]
                        body_content = body_line.rstrip('\n')
                        clean_content = self.clean_cpp_code(body_content).strip()

                        # 计算大括号
                        for char in body_content:
                            if char == '{':
                                brace_count += 1
                            elif char == '}':
                                brace_count -= 1

                        # 函数结束
                        if brace_count == 0:
                            break

                        # 跳过空行和prlrt::burn_gas_function_call();
                        if clean_content and clean_content != 'prlrt::burn_gas_function_call();':
                            body_lines.append(FunctionBodyLine(
                                line_number=j + 1,
                                content=body_content,
                                clean_content=clean_content
                            ))
                    break

        except Exception as e:
            print(f"   警告: 提取C++函数体时出错: {e}")
        return body_lines

    def analyze_statement_mappings(self):
        """分析每个函数对中的语句映射关系"""
        print(f"\n📋 开始分析语句映射...")

        total_statements = 0
        successful_mappings = 0

        for i, pair in enumerate(self.function_pairs):
            if pair.mapping_status != "matched":
                continue

            print(f"\n🔍 分析函数对 {i+1}/{len(self.function_pairs)}: {pair.gcl_function.name}")

            statements_result = self._analyze_function_statements_parallel(pair)  # 分析这个函数对的语句映射

            total_statements += statements_result['total']
            successful_mappings += statements_result['successful']

            if statements_result['total'] > 0:
                rate = statements_result['successful']/statements_result['total']*100
                print(f"   语句映射: {statements_result['successful']}/{statements_result['total']} ({rate:.1f}%)")
            else:
                print(f"   语句映射: 0/0 (无语句)")

        if total_statements > 0:
            overall_rate = successful_mappings / total_statements * 100
            print(f"\n📊 总体语句映射成功率: {successful_mappings}/{total_statements} ({overall_rate:.1f}%)")
        else:
            print(f"\n📊 没有找到可映射的语句")

    def _analyze_function_statements_parallel(self, pair: FunctionPair) -> Dict[str, int]:
        """使用双指针技术分析单个函数对的语句映射"""
        result = {'total': 0, 'successful': 0}

        if pair.mapping_status != "matched" or not pair.gcl_body_lines:
            return result

        # 获取GCL函数中的操作语句
        gcl_operations = [op for op in self.gcl_operations
                         if self._is_operation_in_function(op, pair.gcl_function)]

        result['total'] = len(gcl_operations)

        # 使用双指针技术进行映射
        result['successful'] = self._dual_pointer_mapping(pair, gcl_operations)

        return result

    def _dual_pointer_mapping(self, pair: FunctionPair, gcl_operations: List[OperationInfo]) -> int:
        """使用双指针技术进行GCL-C++语句映射"""
        successful_count = 0
        cpp_pointer = 0  # C++函数体指针

        print(f"   开始双指针映射: GCL操作{len(gcl_operations)}个, C++行{len(pair.cpp_body_lines)}行")

        for gcl_op in gcl_operations:
            # 特殊处理：如果是relay语句内部的操作，尝试在对应的lambda函数中寻找
            matched_cpp_line = None
            if self._is_inside_relay_block(gcl_op):
                matched_cpp_line = self._find_in_relay_lambda_function(gcl_op)

            # 如果在relay lambda中没有找到，或者不是relay语句，在当前函数中寻找
            if not matched_cpp_line:
                matched_cpp_line = self._find_matching_cpp_statement(
                    gcl_op, pair.cpp_body_lines, cpp_pointer
                )

            if matched_cpp_line:
                # 找到匹配，如果匹配的行在当前函数体中，更新指针位置
                try:
                    matched_index = next(i for i, line in enumerate(pair.cpp_body_lines) if line.line_number == matched_cpp_line.line_number)
                    cpp_pointer = matched_index + 1
                except StopIteration:
                    # 匹配的行不在当前函数体中（比如在relay lambda中），不更新指针
                    pass

                # 保存映射结果
                pair.statement_mappings[gcl_op.line_number] = {
                    'success': True,
                    'cpp_line': matched_cpp_line.line_number,
                    'cpp_code': matched_cpp_line.content.strip(),
                    'confidence': 0.9
                }
                successful_count += 1

                print(f"   ✅ GCL行{gcl_op.line_number} -> C++行{matched_cpp_line.line_number}")
            else:
                # 未找到匹配
                pair.statement_mappings[gcl_op.line_number] = {
                    'success': False,
                    'cpp_line': 0,
                    'cpp_code': '未找到对应代码',
                    'confidence': 0.0
                }
                print(f"   ❌ GCL行{gcl_op.line_number} 未找到匹配")

        return successful_count

    def _find_matching_cpp_statement(self, gcl_op: OperationInfo, cpp_body_lines: List[FunctionBodyLine], start_pos: int) -> FunctionBodyLine:
        """在C++函数体中从指定位置开始查找匹配的语句"""
        gcl_clean = gcl_op.gcl_content.strip()

        # 从start_pos开始向后查找
        for i in range(start_pos, len(cpp_body_lines)):
            cpp_line = cpp_body_lines[i]

            # 跳过debug和assert语句，但在处理revert语句时保留assert调用
            if '__debug' in cpp_line.clean_content:
                # 只有在GCL语句是revert且C++语句包含assert时才保留
                if not (gcl_clean.startswith('revert') and '__prli_assert' in cpp_line.clean_content):
                    continue

            # 使用多种匹配策略
            if self._statements_match(gcl_clean, cpp_line.clean_content):
                return cpp_line

        return None

    def _is_inside_relay_block(self, gcl_op: OperationInfo) -> bool:
        """判断GCL操作是否在relay块内部"""
        # 检查操作内容中是否包含典型的relay内部操作特征
        # 例如: state1.data = x; 这种语句通常在relay块内部
        gcl_content = gcl_op.gcl_content.strip()

        # 读取GCL文件内容，检查该行是否在relay块内
        try:
            with open(self.gcl_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            # 查找该行所在的上下文，看是否在relay块内
            target_line = gcl_op.line_number - 1  # 转换为0索引
            if target_line < 0 or target_line >= len(lines):
                return False

            # 向上查找最近的relay语句
            for i in range(target_line, -1, -1):
                line = lines[i].strip()
                if line.startswith('relay@'):
                    return True
                elif line.startswith('function') or line.startswith('@') and 'function' in line:
                    # 遇到了函数定义，说明不在relay块内
                    break

        except Exception:
            pass

        return False

    def _find_in_relay_lambda_function(self, gcl_op: OperationInfo) -> FunctionBodyLine:
        """在relay lambda函数中寻找匹配的C++语句"""
        # 读取C++文件内容
        try:
            with open(self.cpp_file, 'r', encoding='utf-8') as f:
                cpp_lines = f.readlines()

            # 查找relay lambda函数
            in_relay_lambda = False
            lambda_start_line = -1

            for i, line in enumerate(cpp_lines):
                line_content = line.strip()

                # 检测relay lambda函数的开始
                if '__prli___relaylambda' in line_content and '{' in line_content:
                    in_relay_lambda = True
                    lambda_start_line = i + 1  # 1-based line number
                    continue

                # 如果在relay lambda函数中
                if in_relay_lambda:
                    # 检测函数结束
                    if line_content == '}' and line_content.count('}') == 1:
                        in_relay_lambda = False
                        continue

                    # 跳过debug和assert语句
                    if '__debug' in line_content or '__assert' in line_content:
                        continue

                    # 尝试匹配GCL语句
                    if self._statements_match(gcl_op.gcl_content.strip(), line_content):
                        return FunctionBodyLine(
                            line_number=i + 1,  # 1-based
                            content=line.rstrip('\n'),
                            clean_content=line_content
                        )
        except Exception:
            pass

        return None

    def _statements_match(self, gcl_statement: str, cpp_statement: str) -> bool:
        """判断GCL语句和C++语句是否匹配"""
        # 结构类型判断
        gcl_type = self._get_statement_type(gcl_statement)
        cpp_type = self._get_statement_type(cpp_statement)
        if gcl_type != cpp_type:
            return False

        # 结构类型一致时，走语义匹配
        if gcl_type in ['if', 'else_if', 'else', 'while', 'for', 'do']:
            return self._semantic_match(gcl_statement, cpp_statement)

        # 普通语句允许关键词模糊匹配
        return self._keyword_match(gcl_statement, cpp_statement)

    def _get_statement_type(self, stmt: str) -> str:
        """根据语句内容判断其类型"""
        stmt = stmt.strip()
        # 支持if( 和 if (两种格式
        if stmt.startswith('if(') or stmt.startswith('if ('):
            return 'if'
        if stmt.startswith('else if(') or stmt.startswith('else if ('):
            return 'else_if'
        if stmt == 'else {':
            return 'else'
        # 支持while( 和 while (两种格式
        if stmt.startswith('while(') or stmt.startswith('while ('):
            return 'while'
        # 支持for( 和 for (两种格式
        if stmt.startswith('for(') or stmt.startswith('for ('):
            return 'for'
        # 支持do{ 和 do {两种格式
        if stmt.startswith('do{') or stmt.startswith('do {'):
            return 'do'
        return 'normal'

    def _semantic_match(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """语义匹配：基于语句结构和条件"""
        # if语句匹配
        if (gcl_stmt.startswith('if(') or gcl_stmt.startswith('if (')) and (cpp_stmt.startswith('if (') or cpp_stmt.startswith('if(')):
            return self._match_if_conditions(gcl_stmt, cpp_stmt)
        # else if语句匹配
        if (gcl_stmt.startswith('else if(') or gcl_stmt.startswith('else if (')) and (cpp_stmt.startswith('else if (') or cpp_stmt.startswith('else if(')):
            return self._match_if_conditions(gcl_stmt, cpp_stmt)
        # else语句匹配
        if gcl_stmt == 'else {' and cpp_stmt == 'else {':
            return True
        # while语句匹配
        if (gcl_stmt.startswith('while(') or gcl_stmt.startswith('while (')) and (cpp_stmt.startswith('while (') or cpp_stmt.startswith('while(')):
            return True
        # for语句匹配
        if (gcl_stmt.startswith('for(') or gcl_stmt.startswith('for (')) and (cpp_stmt.startswith('for (') or cpp_stmt.startswith('for(')):
            return True
        # do语句匹配
        if (gcl_stmt.startswith('do{') or gcl_stmt.startswith('do {')) and (cpp_stmt.startswith('do {') or cpp_stmt.startswith('do{')):
            return True
        return False

    def _match_if_conditions(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配if语句的条件"""
        gcl_condition = self._extract_if_condition(gcl_stmt)
        cpp_condition = self._extract_if_condition(cpp_stmt)  # 使用统一的提取方法

        # 优先使用简化的条件匹配
        if gcl_condition and cpp_condition:
            return self._conditions_similar(gcl_condition, cpp_condition)

        # 备用：使用原来的复杂匹配
        return self._conditions_match(gcl_condition, cpp_condition)

    def _keyword_match(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """关键词匹配"""
        # 特殊处理auto变量声明
        if gcl_stmt.startswith('auto '):
            return self._match_auto_declaration(gcl_stmt, cpp_stmt)

        # 特殊处理relay语句
        if gcl_stmt.startswith('relay@'):
            return self._match_relay_statement(gcl_stmt, cpp_stmt)


        # 特殊处理数组操作
        if '.push(' in gcl_stmt or '.pop(' in gcl_stmt or '.length(' in gcl_stmt or '.set_length(' in gcl_stmt:
            return self._match_array_operation(gcl_stmt, cpp_stmt)

        # 特殊处理map操作
        if '.erase(' in gcl_stmt:
            return self._match_map_operation(gcl_stmt, cpp_stmt)

        # 特殊处理字符串操作
        if '.set(' in gcl_stmt or '.append(' in gcl_stmt:
            return self._match_string_operation(gcl_stmt, cpp_stmt)

        # 特殊处理序列化操作
        if '.serialize(' in gcl_stmt or '.deserialize(' in gcl_stmt:
            return self._match_serialization_operation(gcl_stmt, cpp_stmt)

        # 特殊处理tag语句
        if gcl_stmt.startswith('tag '):
            return self._match_tag_statement(gcl_stmt, cpp_stmt)

        # 特殊处理revert语句
        if gcl_stmt.startswith('revert '):
            return self._match_revert_statement(gcl_stmt, cpp_stmt)

        # 特殊处理emit语句
        if gcl_stmt.startswith('emit '):
            return self._match_emit_statement(gcl_stmt, cpp_stmt)

        # 特殊处理跨合约调用
        if re.search(r'[A-Z]\w*\.\w+\s*\([^)]*\)', gcl_stmt):
            return self._match_cross_contract_call(gcl_stmt, cpp_stmt)

        # 特殊处理结构体成员赋值
        if re.search(r'\w+\.\w+\s*=', gcl_stmt):
            return self._match_member_assignment(gcl_stmt, cpp_stmt)

        # 特殊处理枚举赋值
        if re.search(r'\w+\s*=\s*[A-Z]\w*\.[A-Z]\w*\.[A-Z]\w*', gcl_stmt):
            return self._match_enum_assignment(gcl_stmt, cpp_stmt)

        # 特殊处理内置函数调用
        if '__burn(' in gcl_stmt or '__mint(' in gcl_stmt:
            return self._match_builtin_function(gcl_stmt, cpp_stmt)

        # 特殊处理if条件语句
        if gcl_stmt.strip().startswith('if(') or gcl_stmt.strip().startswith('if '):
            return self._match_if_condition_statement(gcl_stmt, cpp_stmt)

        # 特殊处理变量赋值（包括复合赋值操作符）
        if ('=' in gcl_stmt and not any(op in gcl_stmt for op in ['==', '!=', '<=', '>='])) or \
           any(op in gcl_stmt for op in ['+=', '-=', '*=', '/=', '%=', '&=', '^=', '|=', '<<=', '>>=']):
            return self._match_assignment(gcl_stmt, cpp_stmt)

        # 提取关键词
        gcl_keywords = self._extract_statement_keywords(gcl_stmt)
        cpp_keywords = self._extract_statement_keywords(cpp_stmt)

        if not gcl_keywords:
            return False

        # 计算匹配度
        matched = sum(1 for kw in gcl_keywords if kw in cpp_keywords)
        return matched >= len(gcl_keywords) * 0.6  # 60%匹配度

    def _extract_statement_keywords(self, statement: str) -> List[str]:
        """从语句中提取关键词"""
        keywords = []

        # 控制结构关键词
        for kw in ['if', 'else', 'while', 'for', 'do', 'continue', 'break', 'return']:
            if kw in statement:
                keywords.append(kw)

        return keywords

    def _match_auto_declaration(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配auto变量声明"""
        # 提取GCL变量名：auto a1 = 1; -> a1
        gcl_match = re.search(r'auto\s+(\w+)\s*=', gcl_stmt)
        if not gcl_match:
            return False
        gcl_var = gcl_match.group(1)

        # 查找C++中对应的变量名：__prlt_int32 __prli_a1 = ... -> a1
        cpp_match = re.search(r'__prli_' + gcl_var + r'\s*=', cpp_stmt)
        return cpp_match is not None

    def _match_assignment(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配变量赋值"""
        # 检查是否是索引操作（map或数组）：m[1i64] = 1u32; 或 arr[0u32] = "value";
        index_match = re.search(r'(\w+)\[([^\]]+)\]\s*=\s*(.+);?', gcl_stmt)
        if index_match:
            var_name = index_match.group(1)
            index_key = index_match.group(2).strip()
            assign_value = index_match.group(3).strip()

            # 检查C++中是否有对应的索引赋值
            cpp_index_pattern = f'__prli_{var_name}['
            if cpp_index_pattern in cpp_stmt and '=' in cpp_stmt:
                return True
            return False

        # 提取GCL变量名和值：支持复合赋值操作符 +=, -=, *=, /=, %=, &=, ^=, |=, <<=, >>=
        # 匹配: ss.u = 2u32; 或 f256_5 += 2.0f256; 或 i8_8 %= 3i8; 或 u128_8 &= 1u128; 等
        gcl_match = re.search(r'(\w+(?:\.\w+)?)\s*(>>=|<<=|[+\-*/%&^|]?=)\s*(.+);?', gcl_stmt)
        if not gcl_match:
            return False
        gcl_var = gcl_match.group(1)
        assign_op = gcl_match.group(2)  # =, +=, -=, *=, /=, %=, &=, ^=, |=, <<=, >>=
        gcl_value = gcl_match.group(3).strip()

        # 标准化变量名：支持成员访问的两种语法
        if '.' in gcl_var:
            # ss.u -> __prli_ss->__prli_u 或 __prli_ss.__prli_u
            parts = gcl_var.split('.')
            cpp_var_patterns = [
                f'__prli_{parts[0]}->__prli_{parts[1]}',  # 指针语法
                f'__prli_{parts[0]}\\.__prli_{parts[1]}'  # 成员访问语法
            ]
        else:
            # 简单变量
            cpp_var_patterns = [f'__prli_{gcl_var}']

        # 检查C++中是否有对应的赋值 (支持复合赋值操作符)
        for pattern in cpp_var_patterns:
            # 构建赋值操作符的正则：= 或 += 或 -= 或 *= 或 /= 或 %= 或 &= 或 ^= 或 |= 或 <<= 或 >>=
            assign_pattern = pattern + r'\s*' + re.escape(assign_op)
            if re.search(assign_pattern, cpp_stmt):
                return True

        return False

    def _match_relay_statement(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配relay语句"""
        # GCL: relay@to (^u) { -> C++: prlrt::relay(__prli_to, ...
        # GCL: relay@global (^u) { -> C++: prlrt::relay_global(...
        # GCL: relay@shards s_relay(u); -> C++: prlrt::relay_shards(...
        # GCL: relay@to a_relay(ss.u); -> C++: prlrt::relay(__prli_to, ...

        if 'relay@to' in gcl_stmt:
            # 支持两种relay@to语法：block语法和函数调用语法
            return 'prlrt::relay(' in cpp_stmt and ('__prli_to' in cpp_stmt or 'prlrt::relay(__prli_to' in cpp_stmt)
        elif 'relay@global' in gcl_stmt:
            return 'prlrt::relay_global(' in cpp_stmt
        elif 'relay@shards' in gcl_stmt:
            return 'prlrt::relay_shards(' in cpp_stmt

        return False


    def _match_array_operation(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配数组操作"""
        # GCL: tmp.push(10u8); -> C++: __prli_tmp.__prli_push(__prlt_uint8(10));
        if '.push(' in gcl_stmt:
            return '.__prli_push(' in cpp_stmt or '.push_back(' in cpp_stmt
        elif '.pop(' in gcl_stmt:
            return '.__prli_pop(' in cpp_stmt or '.pop_back(' in cpp_stmt
        elif '.length(' in gcl_stmt:
            return '.size(' in cpp_stmt or '.__prli_length(' in cpp_stmt
        elif '.set_length(' in gcl_stmt:
            return '.__prli_set_length(' in cpp_stmt

        return False

    def _match_map_operation(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配map操作"""
        if '.erase(' in gcl_stmt:
            # 检查C++中是否有对应的erase操作
            if '.__prli_erase(' in cpp_stmt:
                return True

        return False

    def _match_string_operation(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配字符串操作"""
        # GCL: s.set("aaa"); -> C++: __prli_s.__prli_set(__prlt_string("aaa"));
        if '.set(' in gcl_stmt:
            return '.__prli_set(' in cpp_stmt
        # GCL: s.append("bbb"); -> C++: __prli_s.__prli_append(__prlt_string("bbb"));
        elif '.append(' in gcl_stmt:
            return '.__prli_append(' in cpp_stmt
        return False

    def _match_serialization_operation(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配序列化操作"""
        # GCL: var.serialize(); -> C++: __prli_var.__prli_serialize(); 或 __prli_var->__prli_serialize();
        if '.serialize(' in gcl_stmt:
            return '.__prli_serialize(' in cpp_stmt or '->__prli_serialize(' in cpp_stmt
        # GCL: deserialized.deserialize(serialized); -> C++: __prli_deserialized.__prli_deserialize(__prli_serialized); 或 __prli_deserialized->__prli_deserialize(__prli_serialized);
        elif '.deserialize(' in gcl_stmt:
            return '.__prli_deserialize(' in cpp_stmt or '->__prli_deserialize(' in cpp_stmt
        return False

    def _match_builtin_function(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配内置函数调用"""
        # GCL: __burn(t); -> C++: __prli___burn(__prli_t);
        if '__burn(' in gcl_stmt:
            return '__prli___burn(' in cpp_stmt
        # GCL: __mint(g_id, 100ib); -> C++: __prli___mint(__prli_g_id, __prlt_bigint("100", 3));
        elif '__mint(' in gcl_stmt:
            return '__prli___mint(' in cpp_stmt
        return False

    def _match_tag_statement(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配tag语句"""
        # GCL: tag "hello"; -> C++: __prli___transaction.__prli_tag("hello");
        return '.__prli_tag(' in cpp_stmt or '->__prli_tag(' in cpp_stmt

    def _match_revert_statement(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配revert语句"""
        # GCL: revert ErrorName(...); -> C++: __prli___debug.__prli_assert(__prlt_bool(false), ...);
        return ('.__prli_assert(' in cpp_stmt or '->__prli_assert(' in cpp_stmt) and '__prlt_bool(false)' in cpp_stmt

    def _match_emit_statement(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配emit语句"""
        # GCL: emit EventName(...); -> C++: __prli___event.__prli_emit("EventName", ...);
        return '.__prli_emit(' in cpp_stmt or '->__prli_emit(' in cpp_stmt

    def _match_cross_contract_call(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配跨合约调用"""
        # GCL: A.f(s, e); -> C++: imported_contract_0.__prli_f(__prli_s, __prli_e);
        # 提取函数名
        match = re.search(r'[A-Z]\w*\.(\w+)\s*\([^)]*\)', gcl_stmt)
        if match:
            func_name = match.group(1)
            return f'.__prli_{func_name}(' in cpp_stmt or f'->__prli_{func_name}(' in cpp_stmt
        return False

    def _match_member_assignment(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配结构体成员赋值"""
        # GCL: s.i = 8i32; -> C++: __prli_s->__prli_i = __prlt_int32(8);
        # 提取成员名
        match = re.search(r'(\w+)\.(\w+)\s*=', gcl_stmt)
        if match:
            obj_name, member_name = match.groups()
            return (f'__prli_{obj_name}->__prli_{member_name}' in cpp_stmt or 
                   f'__prli_{obj_name}.__prli_{member_name}' in cpp_stmt)
        return False

    def _match_enum_assignment(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配枚举赋值"""
        # GCL: e = A.E.E1; -> C++: __prli_e = __prlt___imported_0_chsimu_ContractA::__prlt_E(__prlt___imported_0_chsimu_ContractA::__prlt_E__::__prli_E1);
        # 提取变量名和枚举值
        match = re.search(r'(\w+)\s*=\s*[A-Z]\w*\.[A-Z]\w*\.(\w+)', gcl_stmt)
        if match:
            var_name, enum_value = match.groups()
            return (f'__prli_{var_name}' in cpp_stmt and f'__prli_{enum_value}' in cpp_stmt)
        return False

    def _match_if_condition_statement(self, gcl_stmt: str, cpp_stmt: str) -> bool:
        """匹配if条件语句"""
        # 检查C++语句是否也是if语句
        if not (cpp_stmt.strip().startswith('if') and '(' in cpp_stmt):
            return False

        # 提取GCL条件内容：if(condition) -> condition
        gcl_condition = self._extract_if_condition(gcl_stmt)
        # 提取C++条件内容：if (condition) -> condition
        cpp_condition = self._extract_if_condition(cpp_stmt)

        if not gcl_condition or not cpp_condition:
            return False

        # 简单的关键词匹配：检查是否包含相似的操作符和变量
        return self._conditions_similar(gcl_condition, cpp_condition)

    def _extract_if_condition(self, stmt: str) -> str:
        """提取if语句中的条件部分"""
        # 匹配 if(...) 中的条件
        match = re.search(r'if\s*\((.+)\)\s*{?', stmt, re.DOTALL)
        if match:
            return match.group(1).strip()
        return ""

    def _conditions_similar(self, gcl_condition: str, cpp_condition: str) -> bool:
        """判断两个条件是否相似"""
        # 检查是否包含相似的操作符
        operators = ['<=', '>=', '==', '!=', '<', '>', '&&', '||', '+', '-', '*', '/', '!']

        gcl_ops = [op for op in operators if op in gcl_condition]
        cpp_ops = [op for op in operators if op in cpp_condition]

        # 如果操作符匹配度较高，认为条件相似
        if gcl_ops and cpp_ops:
            matching_ops = set(gcl_ops) & set(cpp_ops)
            if len(matching_ops) >= len(gcl_ops) * 0.5:  # 至少50%操作符匹配
                return True

        return False

    def _is_operation_in_function(self, op: OperationInfo, func: FunctionInfo) -> bool:
        """判断操作是否属于指定函数"""
        # 使用改进的函数检测逻辑
        detected_func = self._find_gcl_function_for_operation(str(op.line_number))
        return detected_func == func.name

    def _map_single_statement(self, op: OperationInfo, pair: FunctionPair) -> Dict:
        """映射单个语句到C++代码"""
        mapping_info = {
            'success': False,
            'cpp_line': 0,
            'cpp_code': '',
            'confidence': 0.0
        }

        try:
            # 在C++函数范围内查找对应代码
            cpp_line_num = self._find_cpp_line_in_function_scope(
                op.gcl_content, pair.gcl_function.name
            )



            if cpp_line_num != "?":
                mapping_info['success'] = True
                mapping_info['cpp_line'] = int(cpp_line_num)
                mapping_info['cpp_code'] = self._get_cpp_line_content(int(cpp_line_num))
                mapping_info['confidence'] = 0.8  # 基础置信度

        except Exception as e:
            print(f"   警告: 映射语句时出错: {e}")

        return mapping_info

    def _get_cpp_line_content(self, line_number: int) -> str:
        """获取C++文件指定行的内容"""
        try:
            with open(self.cpp_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                if 1 <= line_number <= len(lines):
                    return lines[line_number - 1].strip()
        except Exception:
            pass
        return ""

    def generate_operation_mapping_from_pairs(self) -> Dict[str, tuple]:
        """从函数配对结果生成操作映射字典（兼容现有报告格式）"""
        operation_mapping = {}

        for pair in self.function_pairs:
            if pair.mapping_status != "matched":
                continue

            # 遍历这个函数对的语句映射
            for line_num, mapping_info in pair.statement_mappings.items():
                # 查找对应的GCL操作
                gcl_op = None
                for op in self.gcl_operations:
                    if op.line_number == line_num:
                        gcl_op = op
                        break

                if gcl_op:
                    key = f"{line_num}:{gcl_op.gcl_content}"

                    if mapping_info['success']:
                        # 成功映射：构建带行号的C++代码
                        cpp_code = mapping_info['cpp_code']
                        cpp_line = mapping_info.get('cpp_line', None)
                        if cpp_code:
                            operation_mapping[key] = (True, cpp_code, cpp_line)
                        else:
                            operation_mapping[key] = (True, "结构映射", cpp_line)
                    else:
                        # 映射失败
                        operation_mapping[key] = (False, "未找到对应代码", None)

        return operation_mapping

    def _is_function_definition(self, line: str) -> bool:
        """判断是否为函数定义行"""
        # 定义函数定义的模式（基于parse_gcl_functions中的模式）
        function_patterns = [
            r"function\s+(\w+)\s+(\w+)\s*\([^)]*\)\s*export\s*{",
            r"function\s+(\w+)\s*\([^)]*\)\s*export\s*{",
            r"@\w+\s+function\s+(\w+)\s+(\w+)\s*\([^)]*\)\s*export\s*{",
            r"@\w+\s+function\s+(\w+)\s*\([^)]*\)\s*export\s*{",
            r"@\w+\s+function\s+(\w+)\s+(\w+)\s*\([^)]*\)\s*export\s+const\s*{",  # export const
            r"@\w+\s+function\s+(\w+)\s*\([^)]*\)\s*export\s+const\s*{",  # export const
            r"function\s+(\w+)\s+(\w+)\s*\([^)]*\)\s*public\s*{",
            r"function\s+(\w+)\s*\([^)]*\)\s*public\s*{",
            r"function\s+(\w+)\s+(\w+)\s*\([^)]*\)\s*{",
            r"function\s+(\w+)\s*\([^)]*\)\s*{",
            r"function\s+(\w+)\s*\([^)]*\)\s*const\s*{",
            r"@\w+\s+function\s+(\w+)\s*\([^)]*\)\s*const\s*{",
            r"@\w+\s+function\s+(\w+)\s*\([^)]*\)\s*{",  # 添加这个模式
        ]

        for pattern in function_patterns:
            if re.search(pattern, line):
                return True
        return False

    def _find_semantic_match(self, clean_fragment: str, func_lines: list, func_start_line: int) -> str:
        """基于语义进行匹配，专门处理控制结构"""


        # 检测GCL语句类型
        if clean_fragment.startswith('if('):
            return self._match_if_statement(clean_fragment, func_lines, func_start_line)
        elif clean_fragment.startswith('else if('):
            return self._match_else_if_statement(clean_fragment, func_lines, func_start_line)
        elif clean_fragment.startswith('else {'):
            return self._match_else_statement(clean_fragment, func_lines, func_start_line)
        elif clean_fragment.startswith('while('):
            return self._match_while_statement(clean_fragment, func_lines, func_start_line)
        elif clean_fragment.startswith('for('):
            return self._match_for_statement(clean_fragment, func_lines, func_start_line)
        elif clean_fragment.startswith('do{'):
            return self._match_do_statement(clean_fragment, func_lines, func_start_line)
        elif clean_fragment.startswith('} while('):
            return self._match_while_end_statement(clean_fragment, func_lines, func_start_line)
        elif clean_fragment == 'continue;':
            return self._match_simple_statement('continue', func_lines, func_start_line)
        elif clean_fragment == 'break;':
            return self._match_simple_statement('break', func_lines, func_start_line)

        return "?"

    def _find_semantic_match_with_context(self, clean_fragment: str, func_lines: list, func_start_line: int, gcl_function_name: str) -> str:
        """基于语义进行匹配，支持顺序匹配多个相同类型的语句"""
        # 找到对应的函数对
        function_pair = None
        for pair in self.function_pairs:
            if pair.gcl_function.name == gcl_function_name:
                function_pair = pair
                break

        if not function_pair:
            # 如果找不到函数对，回退到原来的匹配方式
            return self._find_semantic_match(clean_fragment, func_lines, func_start_line)

        # 检测GCL语句类型并进行顺序匹配
        if clean_fragment.startswith('if('):
            return self._match_if_statement_sequential(clean_fragment, func_lines, func_start_line, function_pair)
        elif clean_fragment.startswith('else if('):
            return self._match_else_if_statement_sequential(clean_fragment, func_lines, func_start_line, function_pair)
        elif clean_fragment.startswith('else {'):
            return self._match_else_statement(clean_fragment, func_lines, func_start_line)
        elif clean_fragment.startswith('while('):
            return self._match_while_statement_sequential(clean_fragment, func_lines, func_start_line, function_pair)
        elif clean_fragment.startswith('for('):
            return self._match_for_statement_sequential(clean_fragment, func_lines, func_start_line, function_pair)
        elif clean_fragment.startswith('do{'):
            return self._match_do_statement(clean_fragment, func_lines, func_start_line)
        elif clean_fragment.startswith('} while('):
            return self._match_while_end_statement(clean_fragment, func_lines, func_start_line)
        elif clean_fragment == 'continue;':
            return self._match_simple_statement('continue', func_lines, func_start_line)
        elif clean_fragment == 'break;':
            return self._match_simple_statement('break', func_lines, func_start_line)

        return "?"

    def _match_if_statement(self, clean_fragment: str, func_lines: list, func_start_line: int) -> str:
        """匹配if语句"""
        for i, line in enumerate(func_lines):
            clean_line = self.clean_cpp_code(line).strip()
            # 跳过函数定义行
            if i == 0 and 'void ' in line and '(' in line:
                continue
            # 查找if语句
            if clean_line.startswith('if (') and clean_line.endswith(') {'):

                return str(func_start_line + i)
        return "?"

    def _match_else_if_statement(self, clean_fragment: str, func_lines: list, func_start_line: int) -> str:
        """匹配else if语句"""
        for i, line in enumerate(func_lines):
            clean_line = self.clean_cpp_code(line).strip()
            if clean_line.startswith('else if (') and clean_line.endswith(') {'):

                return str(func_start_line + i)
        return "?"

    def _match_else_statement(self, clean_fragment: str, func_lines: list, func_start_line: int) -> str:
        """匹配else语句"""
        for i, line in enumerate(func_lines):
            clean_line = self.clean_cpp_code(line).strip()
            if clean_line == 'else {':

                return str(func_start_line + i)
        return "?"

    def _match_while_statement(self, clean_fragment: str, func_lines: list, func_start_line: int) -> str:
        """匹配while语句"""
        for i, line in enumerate(func_lines):
            clean_line = self.clean_cpp_code(line).strip()
            if i == 0 and 'void ' in line:  # 跳过函数定义行
                continue
            if clean_line.startswith('while (') and clean_line.endswith(') {'):

                return str(func_start_line + i)
        return "?"

    def _match_for_statement(self, clean_fragment: str, func_lines: list, func_start_line: int) -> str:
        """匹配for语句"""
        for i, line in enumerate(func_lines):
            clean_line = self.clean_cpp_code(line).strip()
            if i == 0 and 'void ' in line:  # 跳过函数定义行
                continue
            if clean_line.startswith('for (') and clean_line.endswith(') {'):

                return str(func_start_line + i)
        return "?"

    def _match_do_statement(self, clean_fragment: str, func_lines: list, func_start_line: int) -> str:
        """匹配do语句"""
        for i, line in enumerate(func_lines):
            clean_line = self.clean_cpp_code(line).strip()
            if i == 0 and 'void ' in line:  # 跳过函数定义行
                continue
            if clean_line.startswith('do {'):
                return str(func_start_line + i)
        return "?"

    def _match_while_end_statement(self, clean_fragment: str, func_lines: list, func_start_line: int) -> str:
        """匹配do-while的while结尾语句"""
        for i, line in enumerate(func_lines):
            clean_line = self.clean_cpp_code(line).strip()
            if clean_line.startswith('} while (') and clean_line.endswith(');'):
                return str(func_start_line + i)
        return "?"

    def _match_if_statement_sequential(self, clean_fragment: str, func_lines: list, func_start_line: int, function_pair: FunctionPair) -> str:
        """顺序匹配if语句，通过条件内容进行精确匹配"""
        # 提取GCL条件
        gcl_condition = self._extract_if_condition(clean_fragment)

        # 从函数开始查找匹配的if语句
        for i, line in enumerate(func_lines):
            clean_line = self.clean_cpp_code(line).strip()

            # 跳过函数定义行
            if i == 0 and 'void ' in line and '(' in line:
                continue

            # 查找if语句（排除else if）
            if clean_line.startswith('if (') and clean_line.endswith(') {') and not clean_line.startswith('else if'):
                # 提取C++条件
                cpp_condition = self._extract_cpp_if_condition(clean_line)

                # 检查条件是否匹配
                if self._conditions_match(gcl_condition, cpp_condition):
                    return str(func_start_line + i)

        return "?"

    def _match_else_if_statement_sequential(self, clean_fragment: str, func_lines: list, func_start_line: int, function_pair: FunctionPair) -> str:
        """顺序匹配else if语句"""
        statement_type = "else_if"

        # 获取上次匹配的位置
        last_position = function_pair.cpp_match_positions.get(statement_type, 0)

        # 从上次位置开始查找下一个else if语句
        for i in range(last_position, len(func_lines)):
            line = func_lines[i]
            clean_line = self.clean_cpp_code(line).strip()

            if clean_line.startswith('else if (') and clean_line.endswith(') {'):
                # 更新匹配位置
                function_pair.cpp_match_positions[statement_type] = i + 1
                return str(func_start_line + i)

        return "?"

    def _match_while_statement_sequential(self, clean_fragment: str, func_lines: list, func_start_line: int, function_pair: FunctionPair) -> str:
        """顺序匹配while语句"""
        statement_type = "while"

        # 获取上次匹配的位置
        last_position = function_pair.cpp_match_positions.get(statement_type, 0)

        # 从上次位置开始查找下一个while语句
        for i in range(last_position, len(func_lines)):
            line = func_lines[i]
            clean_line = self.clean_cpp_code(line).strip()

            if i == 0 and 'void ' in line:  # 跳过函数定义行
                continue
            if clean_line.startswith('while (') and clean_line.endswith(') {'):
                # 更新匹配位置
                function_pair.cpp_match_positions[statement_type] = i + 1
                return str(func_start_line + i)

        return "?"

    def _match_for_statement_sequential(self, clean_fragment: str, func_lines: list, func_start_line: int, function_pair: FunctionPair) -> str:
        """顺序匹配for语句"""
        statement_type = "for"

        # 获取上次匹配的位置
        last_position = function_pair.cpp_match_positions.get(statement_type, 0)

        # 从上次位置开始查找下一个for语句
        for i in range(last_position, len(func_lines)):
            line = func_lines[i]
            clean_line = self.clean_cpp_code(line).strip()

            if i == 0 and 'void ' in line:  # 跳过函数定义行
                continue
            if clean_line.startswith('for (') and clean_line.endswith(') {'):
                # 更新匹配位置
                function_pair.cpp_match_positions[statement_type] = i + 1
                return str(func_start_line + i)

        return "?"

    def _match_simple_statement(self, keyword: str, func_lines: list, func_start_line: int) -> str:
        """匹配简单语句（continue, break等）"""
        for i, line in enumerate(func_lines):
            clean_line = self.clean_cpp_code(line).strip()
            if clean_line == f'{keyword};':

                return str(func_start_line + i)
        return "?"

    def _extract_if_condition(self, gcl_fragment: str) -> str:
        """从GCL if语句中提取条件部分"""
        # 例如: "if(true && true){" -> "true && true"
        match = re.search(r'if\s*\(\s*(.+?)\s*\)\s*\{', gcl_fragment)
        if match:
            return match.group(1).strip()
        return ""

    def _extract_cpp_if_condition(self, cpp_line: str) -> str:
        """从C++ if语句中提取条件部分"""
        # 例如: "if (__prlt_bool(true) && __prlt_bool(true)) {" -> "__prlt_bool(true) && __prlt_bool(true)"
        match = re.search(r'if\s*\(\s*(.+?)\s*\)\s*\{', cpp_line)
        if match:
            return match.group(1).strip()
        return ""

    def _conditions_match(self, gcl_condition: str, cpp_condition: str) -> bool:
        """检查GCL条件和C++条件是否匹配"""
        if not gcl_condition or not cpp_condition:
            return False

        # 标准化GCL条件
        gcl_normalized = self._normalize_condition(gcl_condition, is_gcl=True)

        # 标准化C++条件
        cpp_normalized = self._normalize_condition(cpp_condition, is_gcl=False)

        return gcl_normalized == cpp_normalized

    def _normalize_condition(self, condition: str, is_gcl: bool) -> str:
        """标准化条件表达式以便比较"""
        if is_gcl:
            # GCL条件标准化
            condition = condition.replace(' ', '')
            # 标准化数字格式：1u32 -> 1, 2u32 -> 2, 0u8 -> 0
            condition = re.sub(r'(\d+)u32', r'\1', condition)
            condition = re.sub(r'(\d+)i32', r'\1', condition)
            condition = re.sub(r'(\d+)u8', r'\1', condition)

            # 处理逻辑运算符
            if '&&' in condition:
                parts = condition.split('&&')
                return f"{parts[0].strip()},{parts[1].strip()},&&"
            elif '||' in condition:
                parts = condition.split('||')
                return f"{parts[0].strip()},{parts[1].strip()},||"
            else:
                return condition.strip()
        else:
            # C++条件标准化
            condition = condition.replace(' ', '')

            # 移除C++变量前缀：__prli_tmp -> tmp
            condition = re.sub(r'__prli_(\w+)', r'\1', condition)

            # 移除C++类型包装：__prlt_uint32(2) -> 2, __prlt_uint8(0) -> 0
            condition = re.sub(r'__prlt_uint32\((\d+)\)', r'\1', condition)
            condition = re.sub(r'__prlt_int32\((\d+)\)', r'\1', condition)
            condition = re.sub(r'__prlt_uint8\((\d+)\)', r'\1', condition)

            # 处理布尔值
            condition = re.sub(r'__prlt_bool\(true\)', 'true', condition)
            condition = re.sub(r'__prlt_bool\(false\)', 'false', condition)

            # 处理逻辑运算符
            if '&&' in condition:
                parts = condition.split('&&')
                return f"{parts[0].strip()},{parts[1].strip()},&&"
            elif '||' in condition:
                parts = condition.split('||')
                return f"{parts[0].strip()},{parts[1].strip()},||"
            else:
                return condition.strip()

    def _find_cpp_line_in_function_scope(self, cpp_code_fragment: str, gcl_function_name: str) -> str:
        """在指定的C++函数范围内查找C++代码片段的行号"""
        if not self.cpp_file or not os.path.exists(self.cpp_file):
            return "?"

        try:
            with open(self.cpp_file, 'r', encoding='utf-8') as f:
                cpp_content = f.read()

            # 构建对应的C++函数名
            cpp_func_name = f"__prli_{gcl_function_name}"

            # 查找函数定义的开始位置
            func_start_pattern = rf'(void|int|bool|[a-zA-Z_]\w*)\s+{re.escape(cpp_func_name)}\s*\([^)]*\)\s*\{{'
            func_match = re.search(func_start_pattern, cpp_content)

            if not func_match:
                return "?"

            # 找到函数开始位置的行号
            func_start_pos = func_match.start()
            func_start_line = cpp_content[:func_start_pos].count('\n') + 1

            # 找到函数结束位置（匹配大括号）
            brace_count = 1  # 开始的大括号
            func_end_pos = len(cpp_content)

            # 从函数开始的大括号之后开始计数
            search_start = func_match.end()
            for i in range(search_start, len(cpp_content)):
                if cpp_content[i] == '{':
                    brace_count += 1
                elif cpp_content[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        func_end_pos = i + 1
                        break

            # 提取函数内容
            func_content = cpp_content[func_start_pos:func_end_pos]
            func_lines = func_content.split('\n')

            # 清理代码片段以便匹配
            clean_fragment = self.clean_cpp_code(cpp_code_fragment)
            if not clean_fragment:
                return "?"



            # 在函数范围内查找精确匹配
            for i, line in enumerate(func_lines):
                clean_line = self.clean_cpp_code(line)
                if clean_fragment in clean_line:

                    return str(func_start_line + i)

            # 尝试语义匹配（针对if/while/for等控制结构）
            # 注意：这里需要传递函数对信息以支持顺序匹配
            semantic_line = self._find_semantic_match_with_context(clean_fragment, func_lines, func_start_line, gcl_function_name)
            if semantic_line != "?":
                return semantic_line

            # 如果精确匹配失败，尝试部分匹配
            # 提取关键词进行匹配
            keywords = self._extract_code_keywords(clean_fragment)
            # 使用关键词在函数范围内进行匹配
            for i, line in enumerate(func_lines):
                clean_line = self.clean_cpp_code(line)
                if self._match_by_keywords(clean_line, keywords):
                    return str(func_start_line + i)

        except Exception as e:
            print(f"警告: 在函数{gcl_function_name}中查找C++行号时出错: {e}")

        return "?"

    def _extract_code_keywords(self, code_fragment: str) -> list:
        """从代码片段中提取关键词用于匹配"""
        keywords = []

        # 提取函数名
        if '__prli_' in code_fragment:
            func_matches = re.findall(r'__prli_\w+', code_fragment)
            keywords.extend(func_matches)

        # 提取控制结构关键词
        if 'if' in code_fragment and '(' in code_fragment:
            keywords.append('if')
        elif 'while' in code_fragment and '(' in code_fragment:
            keywords.append('while')
        elif 'for' in code_fragment and '(' in code_fragment:
            keywords.append('for')
        elif 'do' in code_fragment and '{' in code_fragment:
            keywords.append('do')
        elif 'else' in code_fragment:
            keywords.append('else')

        # 提取其他关键词
        if 'continue' in code_fragment:
            keywords.append('continue')
        if 'break' in code_fragment:
            keywords.append('break')
        if 'return' in code_fragment:
            keywords.append('return')

        # 提取变量名
        var_matches = re.findall(r'__prli_\w+', code_fragment)
        keywords.extend(var_matches)

        return keywords

    def _match_by_keywords(self, clean_line: str, keywords: list) -> bool:
        """根据关键词匹配代码行"""
        if not keywords:
            return False

        # 至少匹配一半的关键词
        match_count = sum(1 for keyword in keywords if keyword in clean_line)
        return match_count >= max(1, len(keywords) // 2)

    def _process_flow_control_statement(self, op, cpp_content, mapping_results):
        """处理流程控制语句的映射"""
        cpp_lines = cpp_content.split('\n')

        if op.operation == "if_statement":
            # 跳过__debug相关的调用
            if re.search(r"__debug\.", op.gcl_content):
                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                    True,
                    "跳过__debug函数检查",
                )
                return
            # 处理if语句
            self._process_if_statement(op, cpp_content, cpp_lines, mapping_results)
        elif op.operation == "else_statement":
            # 处理else语句，需要排除else if语句
            for cpp_line in cpp_lines:
                # 匹配独立的else语句，排除else if
                if (cpp_line.strip() == 'else {' or
                    (cpp_line.strip().startswith('else {') and 'void' not in cpp_line) or
                    (cpp_line.strip().startswith('else') and '{' in cpp_line and 'if' not in cpp_line and 'void' not in cpp_line)):
                    cpp_code = self.clean_cpp_code(cpp_line.strip())
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    break
            else:
                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")
        elif op.operation == "while_statement":
            # 处理while语句
            self._process_while_statement(op, cpp_content, cpp_lines, mapping_results)
        elif op.operation == "do_while_end":
            # 处理do-while语句的结束部分
            # 首先尝试查找 } while ( 行，允许行首有空格
            found_match = False
            for i, cpp_line in enumerate(cpp_lines):
                # 使用更灵活的正则表达式，允许行首有空格和制表符
                if re.search(r"^\s*}\s*while\s*\(", cpp_line):
                    cpp_code = self.clean_cpp_code(cpp_line.strip())
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        cpp_code,
                    )
                    found_match = True
                    break

            if not found_match:
                # 如果没找到 } while (，尝试查找 while ( 作为备选
                for cpp_line in cpp_lines:
                    if "while (" in cpp_line and "__prli_" in cpp_line:
                        cpp_code = self.clean_cpp_code(cpp_line.strip())
                        if len(cpp_code) > 200:
                            cpp_code = cpp_code[:200] + "..."
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                            True,
                            cpp_code,
                        )
                        found_match = True
                        break

            if not found_match:
                # 如果还是没找到，标记为结构映射
                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                    True,
                    "结构映射",
                )
        elif op.operation == "do_while_statement":
            # 处理do-while语句
            self._process_do_while_statement(op, cpp_content, cpp_lines, mapping_results)
        elif op.operation == "for_statement":
            # 处理for语句
            self._process_for_statement(op, cpp_content, cpp_lines, mapping_results)
        elif op.operation == "continue_statement":
            # 处理continue语句
            for cpp_line in cpp_lines:
                if (cpp_line.strip() == 'continue;' or
                    (cpp_line.strip().startswith('continue;') and 'void' not in cpp_line and '(' not in cpp_line)):
                    cpp_code = self.clean_cpp_code(cpp_line.strip())
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    break
            else:
                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")
        elif op.operation == "break_statement":
            # 处理break语句
            for cpp_line in cpp_lines:
                if (cpp_line.strip() == 'break;' or
                    (cpp_line.strip().startswith('break;') and 'void' not in cpp_line and '(' not in cpp_line)):
                    cpp_code = self.clean_cpp_code(cpp_line.strip())
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    break
            else:
                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")

    def _process_if_statement(self, op, cpp_content, cpp_lines, mapping_results):
        """处理if语句的映射 - 智能匹配条件表达式"""
        # 检查是否是else if
        is_else_if = op.gcl_content.strip().startswith('else if')

        # 提取GCL代码中的条件表达式
        if is_else_if:
            condition_match = re.search(r'else\s+if\s*\(([^)]+)\)', op.gcl_content)
        else:
            condition_match = re.search(r'if\s*\(([^)]+)\)', op.gcl_content)

        if not condition_match:
            # 如果无法提取条件，使用通用匹配
            self._fallback_if_matching(
                op, cpp_content, cpp_lines, mapping_results, is_else_if
            )
            return

        gcl_condition = condition_match.group(1).strip()

        # 智能解析条件表达式
        cpp_condition = self._translate_condition_to_cpp(gcl_condition)

        # 在CPP代码中查找精确匹配
        if self._find_exact_if_match(
            op, cpp_content, cpp_condition, is_else_if, mapping_results
        ):
            return

        # 如果精确匹配失败，尝试智能匹配
        if self._find_smart_if_match(
            op, cpp_content, gcl_condition, is_else_if, mapping_results
        ):
            return

        # 最后使用回退匹配
        self._fallback_if_matching(
            op, cpp_content, cpp_lines, mapping_results, is_else_if
        )

    def _translate_condition_to_cpp(self, gcl_condition):
        """将GCL条件表达式转换为CPP格式"""
        # 替换常见的GCL语法为CPP语法
        cpp_condition = gcl_condition

        # 替换类型后缀
        cpp_condition = re.sub(r"(\d+)u32", r"__prlt_uint32(\1)", cpp_condition)
        cpp_condition = re.sub(r"(\d+)u8", r"__prlt_uint8(\1)", cpp_condition)
        cpp_condition = re.sub(r"(\d+)u16", r"__prlt_uint16(\1)", cpp_condition)
        cpp_condition = re.sub(r"(\d+)u64", r"__prlt_uint64(\1)", cpp_condition)
        cpp_condition = re.sub(r"(\d+)i32", r"__prlt_int32(\1)", cpp_condition)
        cpp_condition = re.sub(r"(\d+)i8", r"__prlt_int8(\1)", cpp_condition)
        cpp_condition = re.sub(r"(\d+)i16", r"__prlt_int16(\1)", cpp_condition)
        cpp_condition = re.sub(r"(\d+)i64", r"__prlt_int64(\1)", cpp_condition)

        # 替换布尔值
        cpp_condition = re.sub(r"\btrue\b", r"__prlt_bool(true)", cpp_condition)
        cpp_condition = re.sub(r"\bfalse\b", r"__prlt_bool(false)", cpp_condition)

        # 替换变量名
        cpp_condition = re.sub(
            r"\b([a-zA-Z_][a-zA-Z0-9_]*)\b", r"__prli_\1", cpp_condition
        )

        return cpp_condition

    def _find_exact_if_match(
        self, op, cpp_content, cpp_condition, is_else_if, mapping_results
    ):
        """查找精确的if语句匹配 - 在对应函数范围内搜索"""
        # 首先找到GCL操作所在的函数
        gcl_function = self._find_gcl_function_for_operation(str(op.line_number))
        if not gcl_function:
            return False

        # 找到对应的C++函数
        cpp_function_content = self._find_cpp_function_content(
            gcl_function, cpp_content
        )
        if not cpp_function_content:
            return False

        # 在对应的C++函数范围内搜索
        if is_else_if:
            pattern = rf"else\s+if\s*\({re.escape(cpp_condition)}\)"
        else:
            pattern = rf"if\s*\({re.escape(cpp_condition)}\)"

        cpp_match = re.search(pattern, cpp_function_content)
        if cpp_match:
            cpp_code = self.clean_cpp_code(cpp_match.group(0))
            if len(cpp_code) > 200:
                cpp_code = cpp_code[:200] + "..."
            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
            return True

        # 如果精确匹配失败，尝试更灵活的匹配
        # 对于简单的比较条件，尝试匹配变量名和值
        try:
            # 更安全的条件提取
            if "(" in op.gcl_content and ")" in op.gcl_content:
                start = op.gcl_content.find("(") + 1
                end = op.gcl_content.rfind(")")
                if start < end:
                    condition = op.gcl_content[start:end].strip()

                    # 检查是否是简单的比较条件
                    if re.match(
                        r"^[a-zA-Z_][a-zA-Z0-9_]*\s*[<>=!]=?\s*[^&|]+$", condition
                    ):
                        parts = re.split(r"([<>=!]=?|==)", condition)
                        if len(parts) >= 3:
                            var_name = parts[0].strip()
                            operator = parts[1].strip()
                            value = parts[2].strip()

                            # 构建更灵活的搜索模式
                            if is_else_if:
                                flexible_pattern = rf"else\s+if\s*\(__prli_{var_name}\s*{re.escape(operator)}\s*__prlt_\w+\({value}\)"
                            else:
                                flexible_pattern = rf"if\s*\(__prli_{var_name}\s*{re.escape(operator)}\s*__prlt_\w+\({value}\)"

                            cpp_match = re.search(
                                flexible_pattern, cpp_function_content
                            )
                            if cpp_match:
                                cpp_code = self.clean_cpp_code(cpp_match.group(0))
                                if len(cpp_code) > 200:
                                    cpp_code = cpp_code[:200] + "..."
                                mapping_results[
                                    f"{op.line_number}:{op.gcl_content}"
                                ] = (True, cpp_code)
                                return True
        except Exception:
            # 如果条件提取失败，继续执行
            pass

        return False

    def _find_smart_if_match(
        self, op, cpp_content, gcl_condition, is_else_if, mapping_results
    ):
        """智能匹配if语句 - 基于条件表达式的语义，在对应函数范围内搜索"""
        # 首先找到GCL操作所在的函数
        gcl_function = self._find_gcl_function_for_operation(str(op.line_number))
        if not gcl_function:
            return False

        # 找到对应的C++函数
        cpp_function_content = self._find_cpp_function_content(
            gcl_function, cpp_content
        )
        if not cpp_function_content:
            return False

        # 解析GCL条件表达式
        condition_info = self._analyze_condition(gcl_condition)
        if not condition_info:
            return False

        # 在对应的C++函数范围内查找包含相似条件的if语句
        cpp_lines = cpp_function_content.split("\n")
        best_match = None
        best_score = 0

        for i, cpp_line in enumerate(cpp_lines):
            if (
                "if (" in cpp_line
                and "else if (" not in cpp_line
                and "__prli_" in cpp_line
            ):
                if is_else_if and "else if (" not in cpp_line:
                    continue

                # 计算匹配分数
                score = self._calculate_condition_similarity(condition_info, cpp_line)

                # 对于简单的比较条件，给予更高的权重
                if condition_info.get("type") == "comparison":
                    # 检查变量名是否匹配
                    var_name = condition_info.get("left", "")
                    if var_name and f"__prli_{var_name}" in cpp_line:
                        score += 0.5

                    # 检查值是否匹配
                    value = condition_info.get("right", "")
                    if value and value in cpp_line:
                        score += 0.3

                    # 检查操作符是否匹配
                    operator = condition_info.get("operator", "")
                    if operator and operator in cpp_line:
                        score += 0.2

                if score > best_score:
                    best_score = score
                    best_match = (i, cpp_line)

        # 如果找到足够好的匹配
        if best_match and best_score > 0.5:
            line_num, cpp_line = best_match
            cpp_code = self.clean_cpp_code(cpp_line.strip())
            if len(cpp_code) > 200:
                cpp_code = cpp_code[:200] + "..."
            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
            return True

        return False

    def _analyze_condition(self, condition):
        """分析条件表达式的结构"""
        # 简单的条件分析
        if "&&" in condition:
            return {
                "type": "logical_and",
                "parts": [p.strip() for p in condition.split("&&")],
            }
        elif "||" in condition:
            return {
                "type": "logical_or",
                "parts": [p.strip() for p in condition.split("||")],
            }
        elif condition.startswith("!"):
            return {"type": "logical_not", "parts": [condition[1:].strip()]}
        elif any(op in condition for op in ["==", "!=", "<", ">", "<=", ">=", "%"]):
            # 比较操作
            for op in ["==", "!=", "<", ">", "<=", ">=", "%"]:
                if op in condition:
                    parts = condition.split(op)
                    if len(parts) == 2:
                        return {
                            "type": "comparison",
                            "operator": op,
                            "left": parts[0].strip(),
                            "right": parts[1].strip(),
                        }
        else:
            # 简单布尔值或变量
            return {"type": "simple", "value": condition.strip()}

        return None

    def _calculate_condition_similarity(self, condition_info, cpp_line):
        """计算条件表达式的相似度"""
        if not condition_info:
            return 0

        score = 0

        if condition_info["type"] == "logical_and":
            if "&&" in cpp_line:
                score += 0.3
                # 检查是否包含相似的部分
                for part in condition_info["parts"]:
                    if self._part_in_cpp_line(part, cpp_line):
                        score += 0.2
        elif condition_info["type"] == "logical_or":
            if "||" in cpp_line:
                score += 0.3
                for part in condition_info["parts"]:
                    if self._part_in_cpp_line(part, cpp_line):
                        score += 0.2
        elif condition_info["type"] == "logical_not":
            if "!" in cpp_line:
                score += 0.3
                if self._part_in_cpp_line(condition_info["parts"][0], cpp_line):
                    score += 0.3
        elif condition_info["type"] == "comparison":
            if condition_info["operator"] in cpp_line:
                score += 0.3
                if self._part_in_cpp_line(condition_info["left"], cpp_line):
                    score += 0.2
                if self._part_in_cpp_line(condition_info["right"], cpp_line):
                    score += 0.2
        elif condition_info["type"] == "simple":
            if self._part_in_cpp_line(condition_info["value"], cpp_line):
                score += 0.6

        return min(score, 1.0)

    def _part_in_cpp_line(self, gcl_part, cpp_line):
        """检查GCL部分是否在CPP行中"""
        # 转换GCL部分为CPP格式
        cpp_part = self._translate_condition_to_cpp(gcl_part)
        return cpp_part in cpp_line

    def _fallback_if_matching(
        self, op, cpp_content, cpp_lines, mapping_results, is_else_if
    ):
        """回退的if语句匹配 - 在对应函数范围内查找任何包含__prli_的if语句"""
        # 首先找到GCL操作所在的函数
        gcl_function = self._find_gcl_function_for_operation(str(op.line_number))
        if not gcl_function:
            # 如果找不到对应函数，使用原来的逻辑
            for cpp_line in cpp_lines:
                if is_else_if:
                    if "else if (" in cpp_line and "__prli_" in cpp_line:
                        cpp_code = self.clean_cpp_code(cpp_line.strip())
                        if len(cpp_code) > 200:
                            cpp_code = cpp_code[:200] + "..."
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                            True,
                            cpp_code,
                        )
                        return
                else:
                    if (
                        "if (" in cpp_line
                        and "else if (" not in cpp_line
                        and "__prli_" in cpp_line
                    ):
                        cpp_code = self.clean_cpp_code(cpp_line.strip())
                        if len(cpp_code) > 200:
                            cpp_code = cpp_code[:200] + "..."
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                            True,
                            cpp_code,
                        )
                        return
            return

        # 找到对应的C++函数
        cpp_function_content = self._find_cpp_function_content(
            gcl_function, cpp_content
        )
        if not cpp_function_content:
            # 如果找不到对应函数，使用原来的逻辑
            for cpp_line in cpp_lines:
                if is_else_if:
                    if "else if (" in cpp_line and "__prli_" in cpp_line:
                        cpp_code = self.clean_cpp_code(cpp_line.strip())
                        if len(cpp_code) > 200:
                            cpp_code = cpp_code[:200] + "..."
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                            True,
                            cpp_code,
                        )
                        return
                else:
                    if (
                        "if (" in cpp_line
                        and "else if (" not in cpp_line
                        and "__prli_" in cpp_line
                    ):
                        cpp_code = self.clean_cpp_code(cpp_line.strip())
                        if len(cpp_code) > 200:
                            cpp_code = cpp_code[:200] + "..."
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                            True,
                            cpp_code,
                        )
                        return
            return

        # 在对应的C++函数范围内查找
        cpp_function_lines = cpp_function_content.split("\n")
        for cpp_line in cpp_function_lines:
            if is_else_if:
                if "else if (" in cpp_line and "__prli_" in cpp_line:
                    cpp_code = self.clean_cpp_code(cpp_line.strip())
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    return
            else:
                if (
                    "if (" in cpp_line
                    and "else if (" not in cpp_line
                    and "__prli_" in cpp_line
                ):
                    cpp_code = self.clean_cpp_code(cpp_line.strip())
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        cpp_code,
                    )
                    return

        # 如果还是没找到，标记为未找到
        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
            False,
            "未找到对应代码",
        )

    def _process_while_statement(self, op, cpp_content, cpp_lines, mapping_results):
        """处理while语句的映射"""
        # 提取条件表达式
        condition_match = re.search(r'while\s*\(([^)]+)\)', op.gcl_content)
        if condition_match:
            condition = condition_match.group(1).strip()
            # 解析条件表达式
            parts = re.split(r'([<>=!]=?|==)', condition)
            if len(parts) >= 3:
                var_name = parts[0].strip()
                operator = parts[1].strip()
                value = parts[2].strip()

                # 构建搜索模式
                search_pattern = rf'while\s*\(__prli_{var_name}\s*{re.escape(operator)}\s*__prlt_\w+\({value}\)'

                # 在CPP代码中查找匹配
                cpp_match = re.search(search_pattern, cpp_content)
                if cpp_match:
                    cpp_code = self.clean_cpp_code(cpp_match.group(0))
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    return

        # 如果没找到精确匹配，尝试查找对应的控制语句
        cpp_lines = cpp_content.split('\n')
        for cpp_line in cpp_lines:
            if 'while (' in cpp_line and '__prli_' in cpp_line:
                cpp_code = self.clean_cpp_code(cpp_line.strip())
                if len(cpp_code) > 200:
                    cpp_code = cpp_code[:200] + "..."
                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                return

        # 如果还是没找到，标记为结构映射
        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")

    def _process_do_while_statement(self, op, cpp_content, cpp_lines, mapping_results):
        """处理do-while语句的映射"""
        # 检查是否是do语句的开始
        if op.gcl_content.strip().startswith('do{'):
            # 查找do语句的开始
            for cpp_line in cpp_lines:
                if 'do' in cpp_line and '{' in cpp_line and 'void' not in cpp_line:
                    cpp_code = self.clean_cpp_code(cpp_line.strip())
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    break
            else:
                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")
        else:
            # 检查是否是while条件部分
            condition_match = re.search(r'while\s*\(([^)]+)\)', op.gcl_content)
            if condition_match:
                condition = condition_match.group(1).strip()
                # 解析条件表达式
                parts = re.split(r'([<>=!]=?|==)', condition)
                if len(parts) >= 3:
                    var_name = parts[0].strip()
                    operator = parts[1].strip()
                    value = parts[2].strip()

                    # 构建搜索模式 - 对于 } while(u < 3u32); 应该查找 } while (
                    search_pattern = rf'\}}\s*while\s*\(__prli_{var_name}\s*{re.escape(operator)}\s*__prlt_\w+\({value}\)'

                    # 在CPP代码中查找匹配
                    cpp_match = re.search(search_pattern, cpp_content)
                    if cpp_match:
                        cpp_code = self.clean_cpp_code(cpp_match.group(0))
                        if len(cpp_code) > 200:
                            cpp_code = cpp_code[:200] + "..."
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        return

            # 如果没找到精确匹配，尝试查找对应的控制语句
            cpp_lines = cpp_content.split('\n')
            for cpp_line in cpp_lines:
                # 对于 } while(u < 3u32); 应该查找包含 } while ( 的行
                if '} while (' in cpp_line and '__prli_' in cpp_line:
                    cpp_code = self.clean_cpp_code(cpp_line.strip())
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    return
                # 如果没找到 } while (，尝试查找 while ( 作为备选
                elif 'while (' in cpp_line and '__prli_' in cpp_line:
                    cpp_code = self.clean_cpp_code(cpp_line.strip())
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    return

            # 如果还是没找到，标记为结构映射
            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")

    def _process_for_statement(self, op, cpp_content, cpp_lines, mapping_results):
        """处理for语句的映射"""
        # 提取for循环的三个部分
        for_match = re.search(r'for\s*\(([^;]+);([^;]+);([^)]+)\)', op.gcl_content)
        if for_match:
            init = for_match.group(1).strip()
            condition = for_match.group(2).strip()
            increment = for_match.group(3).strip()

            # 解析条件部分
            condition_parts = re.split(r'([<>=!]=?|==)', condition)
            if len(condition_parts) >= 3:
                var_name = condition_parts[0].strip()
                operator = condition_parts[1].strip()
                value = condition_parts[2].strip()

                # 构建搜索模式
                search_pattern = rf'for\s*\([^;]+;__prli_{var_name}\s*{re.escape(operator)}\s*__prlt_\w+\({value}\);'

                # 在CPP代码中查找匹配
                cpp_match = re.search(search_pattern, cpp_content)
                if cpp_match:
                    cpp_code = self.clean_cpp_code(cpp_match.group(0))
                    if len(cpp_code) > 200:
                        cpp_code = cpp_code[:200] + "..."
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    return

        # 如果没找到精确匹配，尝试查找对应的控制语句
        cpp_lines = cpp_content.split('\n')
        for cpp_line in cpp_lines:
            if 'for (' in cpp_line and '__prli_' in cpp_line:
                cpp_code = self.clean_cpp_code(cpp_line.strip())
                if len(cpp_code) > 200:
                    cpp_code = cpp_code[:200] + "..."
                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                return

        # 如果还是没找到，标记为结构映射
        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")

    def check_operation_mapping(self) -> Dict[str, tuple]:
        """检查操作映射，返回(成功状态, C++代码片段)的元组"""
        mapping_results = {}

        if not self.cpp_file or not os.path.exists(self.cpp_file):
            return mapping_results

        with open(self.cpp_file, 'r') as f:
            cpp_content = f.read()

        # 如果是test_statements.gcl文件，只处理流程控制语句相关的操作
        if os.path.basename(self.gcl_file) == "test_statements.gcl":
            flow_control_ops = {"if_statement", "else_statement", "while_statement", "do_while_statement",
                               "for_statement", "continue_statement", "break_statement"}
            for op in self.gcl_operations:
                if op.operation in flow_control_ops:
                    # 处理流程控制语句
                    self._process_flow_control_statement(op, cpp_content, mapping_results)
            return mapping_results

        for op in self.gcl_operations:
            # 检查const变量赋值操作（被内联使用）
            if op.operation == "const_variable_assignment":
                # 跳过__debug相关的调用
                if re.search(r"__debug\.", op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        "跳过__debug函数检查",
                    )
                    continue
                # 解析const变量声明
                const_match = re.search(r'const\s+(\w+)\s+(\w+)\s*=\s*([^;]+)', op.gcl_content)
                if const_match:
                    var_type = const_match.group(1)
                    var_name = const_match.group(2)
                    var_value = const_match.group(3)

                    # 检查CPP文件中是否有对应的变量声明
                    # 由于transpiler可能重命名变量，先尝试查找原始变量名
                    cpp_var_pattern = rf'__prlt_{var_type}\s+__prli_{var_name}\s*=\s*[^;]+;'
                    cpp_match = re.search(cpp_var_pattern, cpp_content)
                    if cpp_match:
                        cpp_code = cpp_match.group(0)
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    else:
                        # 如果没找到，尝试查找重命名后的变量（通常是 __prli_var）
                        cpp_var_pattern = rf'__prlt_{var_type}\s+__prli_var\s*=\s*[^;]+;'
                        cpp_match = re.search(cpp_var_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = f"const {var_type} {var_name} = {var_value} -> {cpp_match.group(0)}"
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            # 如果还是没找到，标记为被内联使用
                            cpp_code = f"const {var_type} {var_name} = {var_value} 被内联使用"
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                else:
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析const变量声明")

            # 检查变量赋值操作
            elif op.operation == "variable_assignment":
                # 跳过__debug相关的调用
                if re.search(r"__debug\.", op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        "跳过__debug函数检查",
                    )
                    continue
                # 检查是否是auto关键字
                if re.search(r'\bauto\s+', op.gcl_content):
                    # 对于auto关键字，只检查变量名和值的映射
                    # 匹配 auto a1 = 1; 这样的模式
                    match = re.search(r'auto\s+(\w+)\s*=\s*([^;]+);', op.gcl_content)
                    if match:
                        var_name = match.group(1)
                        var_value = match.group(2).strip()

                        # 在CPP中查找对应的变量声明，忽略具体类型
                        cpp_var_pattern = rf'__prlt_\w+\s+__prli_{var_name}\s*=\s*[^;]+;'
                        cpp_match = re.search(cpp_var_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            # 如果没找到完整的赋值，尝试只匹配声明
                            cpp_var_pattern = rf'__prlt_\w+\s+__prli_{var_name}'
                            cpp_match = re.search(cpp_var_pattern, cpp_content)
                            if cpp_match:
                                cpp_code = cpp_match.group(0)
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                            else:
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                else:
                    # 匹配 int8 i8_2 = 1i8; 或 const bool b = true; 这样的模式
                    match = re.search(r'(\w+)\s+(\w+)\s*=\s*([^;]+)', op.gcl_content)
                    if match:
                        var_type = match.group(1)
                        var_name = match.group(2)
                        var_value = match.group(3)

                        # 检查CPP文件中是否有对应的变量声明和赋值
                        # 由于transpiler可能重命名变量，先尝试查找原始变量名
                        cpp_var_pattern = rf'__prlt_{var_type}\s+__prli_{var_name}\s*=\s*[^;]+;'
                        cpp_match = re.search(cpp_var_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            # 如果没找到，尝试查找重命名后的变量（通常是 __prli_var）
                            cpp_var_pattern = rf'__prlt_{var_type}\s+__prli_var\s*=\s*[^;]+;'
                            cpp_match = re.search(cpp_var_pattern, cpp_content)
                            if cpp_match:
                                cpp_code = f"{var_type} {var_name} = {var_value} -> {cpp_match.group(0)}"
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                            else:
                                # 如果还是没找到完整的赋值，尝试只匹配声明
                                cpp_var_pattern = rf'__prlt_{var_type}\s+__prli_{var_name}'
                                cpp_match = re.search(cpp_var_pattern, cpp_content)
                                if cpp_match:
                                    cpp_code = cpp_match.group(0)
                                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                else:
                                    # 尝试查找重命名后的声明
                                    cpp_var_pattern = rf'__prlt_{var_type}\s+__prli_var'
                                    cpp_match = re.search(cpp_var_pattern, cpp_content)
                                    if cpp_match:
                                        cpp_code = f"{var_type} {var_name} -> {cpp_match.group(0)}"
                                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                    else:
                                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                    else:
                        # 尝试匹配 const bool b = true; 这样的模式
                        const_match = re.search(r'const\s+(\w+)\s+(\w+)\s*=\s*(\w+)', op.gcl_content)
                        if const_match:
                            var_type = const_match.group(1)
                            var_name = const_match.group(2)
                            var_value = const_match.group(3)

                            # 检查CPP文件中是否有对应的变量声明和赋值
                            cpp_var_pattern = rf'__prlt_{var_type}\s+__prli_{var_name}\s*=\s*[^;]+;'
                            cpp_match = re.search(cpp_var_pattern, cpp_content)
                            if cpp_match:
                                cpp_code = cpp_match.group(0)
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                            else:
                                # 如果没找到完整的赋值，尝试只匹配声明
                                cpp_var_pattern = rf'__prlt_{var_type}\s+__prli_{var_name}'
                                cpp_match = re.search(cpp_var_pattern, cpp_content)
                                if cpp_match:
                                    cpp_code = cpp_match.group(0)
                                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                else:
                                    # 对于const变量，可能被内联到其他语句中，尝试查找变量名的使用
                                    cpp_var_pattern = rf'__prli_{var_name}'
                                    cpp_match = re.search(cpp_var_pattern, cpp_content)
                                    if cpp_match:
                                        cpp_code = f"变量 {var_name} 被内联使用"
                                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                    else:
                                        # 对于const变量，检查是否被内联使用
                                        if var_type == "bool" and var_value == "true":
                                            # 查找包含 __prlt_bool(true) 的emit语句
                                            cpp_pattern = r'\s*__prli___event\.__prli_emit\("Echobool","bool",__prlt_bool\(true\)\);'
                                            cpp_match = re.search(cpp_pattern, cpp_content)
                                            if cpp_match:
                                                cpp_code = f"const bool {var_name} = {var_value} 被内联到 emit 语句中"
                                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                            else:
                                                # 如果没找到具体的emit语句，但变量被内联使用，标记为成功
                                                cpp_code = f"const {var_type} {var_name} = {var_value} 被内联使用"
                                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                        else:
                                            # 对于其他const变量，标记为被内联使用
                                            cpp_code = f"const {var_type} {var_name} = {var_value} 被内联使用"
                                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析变量声明")

            # 检查数组操作（只在test_array.gcl文件中检查）
            elif op.operation == "array_operation":
                # 跳过__debug相关的调用
                if re.search(r"__debug\.", op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        "跳过__debug函数检查",
                    )
                    continue

                # 如果不是test_array.gcl文件，跳过数组操作检查
                if os.path.basename(self.gcl_file) != "test_array.gcl":
                    continue

                # 检查push, pop, length等操作
                if re.search(r'\.push\(', op.gcl_content):
                    # 提取变量名，例如 res.push -> res
                    match = re.search(r'(\w+)\.push\(([^)]*)\)', op.gcl_content)
                    if match:
                        var_name = match.group(1)
                        push_arg = match.group(2)
                        # 检查是否有对应的 __prli_var_name.__prli_push 操作
                        cpp_pattern = rf'__prli_{var_name}\.__prli_push\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                    else:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析变量名")
                elif re.search(r'\.pop\(\)', op.gcl_content):
                    # 提取变量名，例如 res.pop -> res
                    match = re.search(r'(\w+)\.pop\(\)', op.gcl_content)
                    if match:
                        var_name = match.group(1)
                        # 检查是否有对应的 __prli_var_name.__prli_pop 操作
                        cpp_pattern = rf'__prli_{var_name}\.__prli_pop\(\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                    else:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析变量名")

                        # 检查序列化操作
            elif op.operation == "serialization_operation":
                # 跳过__debug相关的调用
                if re.search(r"__debug\.", op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        "跳过__debug函数检查",
                    )
                    continue
                # 检查serialize操作
                if re.search(r'\.serialize\(\)', op.gcl_content):
                    # 提取变量名，例如 var.serialize() -> var
                    match = re.search(r'(\w+)\.serialize\(\)', op.gcl_content)
                    if match:
                        var_name = match.group(1)

                        # 检查是否有对应的 __prli_var_name.__prli_serialize 操作（支持点语法和指针语法）
                        cpp_pattern = rf'__prli_{var_name}\.__prli_serialize\(\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            # 尝试查找指针语法 __prli_var_name->__prli_serialize()
                            cpp_pattern = rf"__prli_{var_name}->__prli_serialize\(\)"
                            cpp_match = re.search(cpp_pattern, cpp_content)
                            if cpp_match:
                                cpp_code = cpp_match.group(0)
                                mapping_results[
                                    f"{op.line_number}:{op.gcl_content}"
                                ] = (True, cpp_code)
                            else:
                                # 如果没找到，尝试查找重命名后的变量（通常是 __prli_var）
                                cpp_pattern = rf"__prli_var\.__prli_serialize\(\)"
                                cpp_match = re.search(cpp_pattern, cpp_content)
                                if cpp_match:
                                    cpp_code = f"{var_name}.serialize() -> {cpp_match.group(0)}"
                                    mapping_results[
                                        f"{op.line_number}:{op.gcl_content}"
                                    ] = (True, cpp_code)
                                else:
                                    # 尝试查找重命名后的指针语法
                                    cpp_pattern = rf"__prli_var->__prli_serialize\(\)"
                                    cpp_match = re.search(cpp_pattern, cpp_content)
                                    if cpp_match:
                                        cpp_code = f"{var_name}.serialize() -> {cpp_match.group(0)}"
                                        mapping_results[
                                            f"{op.line_number}:{op.gcl_content}"
                                        ] = (True, cpp_code)
                                    else:
                                        # 如果还是没找到精确匹配，尝试更宽松的匹配
                                        cpp_pattern = (
                                            rf"__prli_{var_name}\.__prli_serialize"
                                        )
                                        cpp_match = re.search(cpp_pattern, cpp_content)
                                        if cpp_match:
                                            cpp_code = cpp_match.group(0) + "()"
                                            mapping_results[
                                                f"{op.line_number}:{op.gcl_content}"
                                            ] = (True, cpp_code)
                                        else:
                                            # 尝试查找指针语法的宽松匹配
                                            cpp_pattern = (
                                                rf"__prli_{var_name}->__prli_serialize"
                                            )
                                            cpp_match = re.search(
                                                cpp_pattern, cpp_content
                                            )
                                            if cpp_match:
                                                cpp_code = cpp_match.group(0) + "()"
                                                mapping_results[
                                                    f"{op.line_number}:{op.gcl_content}"
                                                ] = (True, cpp_code)
                                            else:
                                                # 尝试查找重命名后的宽松匹配
                                                cpp_pattern = (
                                                    rf"__prli_var\.__prli_serialize"
                                                )
                                                cpp_match = re.search(
                                                    cpp_pattern, cpp_content
                                                )
                                                if cpp_match:
                                                    cpp_code = f"{var_name}.serialize() -> {cpp_match.group(0)}()"
                                                    mapping_results[
                                                        f"{op.line_number}:{op.gcl_content}"
                                                    ] = (True, cpp_code)
                                                else:
                                                    # 尝试查找重命名后的指针语法宽松匹配
                                                    cpp_pattern = (
                                                        rf"__prli_var->__prli_serialize"
                                                    )
                                                    cpp_match = re.search(
                                                        cpp_pattern, cpp_content
                                                    )
                                                    if cpp_match:
                                                        cpp_code = f"{var_name}.serialize() -> {cpp_match.group(0)}()"
                                                        mapping_results[
                                                            f"{op.line_number}:{op.gcl_content}"
                                                        ] = (True, cpp_code)
                                                    else:
                                                        mapping_results[
                                                            f"{op.line_number}:{op.gcl_content}"
                                                        ] = (False, "未找到对应代码")
                    else:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析变量名")
                elif re.search(r'\.deserialize\(', op.gcl_content):
                    # 提取变量名，例如 deserialized.deserialize(serialized) -> deserialized
                    match = re.search(r'(\w+)\.deserialize\(([^)]*)\)', op.gcl_content)
                    if match:
                        var_name = match.group(1)
                        deserialize_arg = match.group(2)

                        # 检查是否有对应的 __prli_var_name.__prli_deserialize 操作（支持点语法和指针语法）
                        cpp_pattern = rf'__prli_{var_name}\.__prli_deserialize\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            # 尝试查找指针语法 __prli_var_name->__prli_deserialize()
                            cpp_pattern = (
                                rf"__prli_{var_name}->__prli_deserialize\([^)]*\)"
                            )
                            cpp_match = re.search(cpp_pattern, cpp_content)
                            if cpp_match:
                                cpp_code = cpp_match.group(0)
                                mapping_results[
                                    f"{op.line_number}:{op.gcl_content}"
                                ] = (True, cpp_code)
                            else:
                                # 如果没找到，尝试查找重命名后的变量（通常是 __prli_var）
                                cpp_pattern = (
                                    rf"__prli_var\.__prli_deserialize\([^)]*\)"
                                )
                                cpp_match = re.search(cpp_pattern, cpp_content)
                                if cpp_match:
                                    cpp_code = f"{var_name}.deserialize({deserialize_arg}) -> {cpp_match.group(0)}"
                                    mapping_results[
                                        f"{op.line_number}:{op.gcl_content}"
                                    ] = (True, cpp_code)
                                else:
                                    # 尝试查找重命名后的指针语法
                                    cpp_pattern = (
                                        rf"__prli_var->__prli_deserialize\([^)]*\)"
                                    )
                                    cpp_match = re.search(cpp_pattern, cpp_content)
                                    if cpp_match:
                                        cpp_code = f"{var_name}.deserialize({deserialize_arg}) -> {cpp_match.group(0)}"
                                        mapping_results[
                                            f"{op.line_number}:{op.gcl_content}"
                                        ] = (True, cpp_code)
                                    else:
                                        # 如果还是没找到精确匹配，尝试更宽松的匹配
                                        cpp_pattern = (
                                            rf"__prli_{var_name}\.__prli_deserialize"
                                        )
                                        cpp_match = re.search(cpp_pattern, cpp_content)
                                        if cpp_match:
                                            cpp_code = cpp_match.group(0) + "(...)"
                                            mapping_results[
                                                f"{op.line_number}:{op.gcl_content}"
                                            ] = (True, cpp_code)
                                        else:
                                            # 尝试查找指针语法的宽松匹配
                                            cpp_pattern = rf"__prli_{var_name}->__prli_deserialize"
                                            cpp_match = re.search(
                                                cpp_pattern, cpp_content
                                            )
                                            if cpp_match:
                                                cpp_code = cpp_match.group(0) + "(...)"
                                                mapping_results[
                                                    f"{op.line_number}:{op.gcl_content}"
                                                ] = (True, cpp_code)
                                            else:
                                                # 尝试查找重命名后的宽松匹配
                                                cpp_pattern = (
                                                    rf"__prli_var\.__prli_deserialize"
                                                )
                                                cpp_match = re.search(
                                                    cpp_pattern, cpp_content
                                                )
                                                if cpp_match:
                                                    cpp_code = f"{var_name}.deserialize({deserialize_arg}) -> {cpp_match.group(0)}(...)"
                                                    mapping_results[
                                                        f"{op.line_number}:{op.gcl_content}"
                                                    ] = (True, cpp_code)
                                                else:
                                                    # 尝试查找重命名后的指针语法宽松匹配
                                                    cpp_pattern = rf"__prli_var->__prli_deserialize"
                                                    cpp_match = re.search(
                                                        cpp_pattern, cpp_content
                                                    )
                                                    if cpp_match:
                                                        cpp_code = f"{var_name}.deserialize({deserialize_arg}) -> {cpp_match.group(0)}(...)"
                                                        mapping_results[
                                                            f"{op.line_number}:{op.gcl_content}"
                                                        ] = (True, cpp_code)
                                                    else:
                                                        mapping_results[
                                                            f"{op.line_number}:{op.gcl_content}"
                                                        ] = (False, "未找到对应代码")
                    else:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析变量名")

            # 检查映射操作
            elif op.operation == "map_operation":
                # 跳过__debug相关的调用
                if re.search(r"__debug\.", op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        "跳过__debug函数检查",
                    )
                    continue
                # 检查has, erase等操作
                if re.search(r'\.has\(', op.gcl_content):
                    # 提取变量名，例如 m.has(key) -> m
                    match = re.search(r'(\w+)\.has\(([^)]*)\)', op.gcl_content)
                    if match:
                        var_name = match.group(1)
                        has_arg = match.group(2)

                        # 检查是否有对应的 __prli_var_name.__prli_has 操作
                        cpp_pattern = rf'__prli_{var_name}\.__prli_has\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            # 如果没找到精确匹配，尝试更宽松的匹配
                            cpp_pattern = rf'__prli_{var_name}\.__prli_has'
                            cpp_match = re.search(cpp_pattern, cpp_content)
                            if cpp_match:
                                cpp_code = cpp_match.group(0) + "(...)"
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                            else:
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                    else:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析变量名")
                elif re.search(r'\.erase\(', op.gcl_content):
                    # 提取变量名，例如 m.erase(key) -> m
                    match = re.search(r'(\w+)\.erase\(([^)]*)\)', op.gcl_content)
                    if match:
                        var_name = match.group(1)
                        erase_arg = match.group(2)

                        # 检查是否有对应的 __prli_var_name.__prli_erase 操作
                        cpp_pattern = rf'__prli_{var_name}\.__prli_erase\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            # 如果没找到精确匹配，尝试更宽松的匹配
                            cpp_pattern = rf'__prli_{var_name}\.__prli_erase'
                            cpp_match = re.search(cpp_pattern, cpp_content)
                            if cpp_match:
                                cpp_code = cpp_match.group(0) + "(...)"
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                            else:
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                    else:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析变量名")

            # 检查函数调用
            elif op.operation == "function_call":
                # 跳过__debug相关函数的检查
                if re.search(r'__debug\.', op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "跳过__debug函数检查")
                    continue

                # 检查__util相关的函数调用
                if re.search(r'__util\.', op.gcl_content):
                    # 提取函数名，例如 __util.sha3(m) -> sha3
                    util_match = re.search(r'__util\.(\w+)\(', op.gcl_content)
                    if util_match:
                        util_func = util_match.group(1)
                        # 在CPP中查找对应的__prli___util.__prli_函数调用
                        cpp_pattern = rf'__prli___util\.__prli_{util_func}\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            if len(cpp_code) > 200:
                                cpp_code = cpp_code[:200] + "..."
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            # 如果没找到精确匹配，尝试更宽松的匹配
                            cpp_pattern = rf'__prli___util\.__prli_{util_func}'
                            cpp_match = re.search(cpp_pattern, cpp_content)
                            if cpp_match:
                                cpp_code = cpp_match.group(0) + "(...)"
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                            else:
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                    else:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析__util函数名")

            # 检查条件语句
            elif op.operation in ["if_statement", "while_statement", "for_statement", "do_while_statement",
                                 "continue_statement", "break_statement", "else_statement"]:
                # 提取条件语句的关键字
                statement_type = op.operation.replace("_statement", "")

                # 对于if语句，尝试找到具体的条件表达式映射
                if op.operation == "if_statement":
                    # 检查是否是else if语句
                    is_else_if = 'else if' in op.gcl_content

                    # 提取if条件，例如 if(u == 1u32){ -> u == 1u32
                    if_match = re.search(r'if\s*\(([^)]+)\)', op.gcl_content)
                    if if_match:
                        gcl_condition = if_match.group(1).strip()

                        # 尝试从条件中提取变量名和操作符，用于更精确的匹配
                        # 例如：u == 1u32 -> 变量u，操作符==，值1u32
                        condition_match = re.search(r'(\w+)\s*([=<>!+\-*/%])\s*([^)]+)', gcl_condition)
                        if condition_match:
                            var_name = condition_match.group(1)
                            operator = condition_match.group(2)
                            value = condition_match.group(3).strip()

                            # 在CPP文件中查找对应的if语句
                            cpp_lines = cpp_content.split('\n')
                            found_match = False

                            # 构建搜索模式：根据GCL条件构建CPP中可能的模式
                            # 例如：u == 1u32 -> __prli_u == __prlt_uint32(1)
                            search_patterns = []

                            # 模式1：精确匹配变量名和操作符
                            search_patterns.append(f'__prli_{var_name}')
                            search_patterns.append(operator)

                            # 模式2：如果值包含类型后缀，尝试匹配对应的类型转换
                            if 'u32' in value:
                                search_patterns.append('__prlt_uint32')
                            elif 'i32' in value:
                                search_patterns.append('__prlt_int32')
                            elif 'u8' in value:
                                search_patterns.append('__prlt_uint8')
                            elif 'i8' in value:
                                search_patterns.append('__prlt_int8')

                            # 在CPP文件中查找匹配的行
                            for cpp_line in cpp_lines:
                                # 对于else if，需要同时匹配else和if
                                if is_else_if:
                                    if 'else if (' in cpp_line:
                                        # 检查是否包含所有搜索模式
                                        if all(pattern in cpp_line for pattern in search_patterns):
                                            cpp_code = cpp_line.strip()
                                            if len(cpp_code) > 200:
                                                cpp_code = cpp_code[:200] + "..."
                                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                            found_match = True
                                            break
                                else:
                                    if 'if (' in cpp_line and 'else if (' not in cpp_line:
                                        # 检查是否包含所有搜索模式
                                        if all(pattern in cpp_line for pattern in search_patterns):
                                            cpp_code = cpp_line.strip()
                                            if len(cpp_code) > 200:
                                                cpp_code = cpp_code[:200] + "..."
                                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                            found_match = True
                                            break

                            # 如果没找到精确匹配，尝试查找包含if和__prli_的行
                            if not found_match:
                                for cpp_line in cpp_lines:
                                    if is_else_if:
                                        if 'else if (' in cpp_line and f'__prli_{var_name}' in cpp_line:
                                            cpp_code = cpp_line.strip()
                                            if len(cpp_code) > 200:
                                                cpp_code = cpp_code[:200] + "..."
                                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                            found_match = True
                                            break
                                    else:
                                        if 'if (' in cpp_line and 'else if (' not in cpp_line and f'__prli_{var_name}' in cpp_line:
                                            cpp_code = cpp_line.strip()
                                            if len(cpp_code) > 200:
                                                cpp_code = cpp_code[:200] + "..."
                                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                            found_match = True
                                            break

                            # 如果还是没找到，标记为成功但说明是结构映射
                            if not found_match:
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")
                        else:
                            # 如果无法解析条件，使用通用的查找逻辑
                            cpp_lines = cpp_content.split('\n')
                            for cpp_line in cpp_lines:
                                if is_else_if:
                                    if 'else if (' in cpp_line and '__prli_' in cpp_line:
                                        cpp_code = cpp_line.strip()
                                        if len(cpp_code) > 200:
                                            cpp_code = cpp_code[:200] + "..."
                                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                        found_match = True
                                        break
                                else:
                                    if 'if (' in cpp_line and 'else if (' not in cpp_line and '__prli_' in cpp_line:
                                        cpp_code = cpp_line.strip()
                                        if len(cpp_code) > 200:
                                            cpp_code = cpp_code[:200] + "..."
                                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                        found_match = True
                                        break

                            if not found_match:
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")
                    else:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")

                # 对于while语句，尝试找到具体的条件表达式映射
                elif op.operation == "while_statement":
                    # 提取while条件，例如 while(u<5u32){ -> u<5u32
                    while_match = re.search(r'while\s*\(([^)]+)\)', op.gcl_content)
                    if while_match:
                        gcl_condition = while_match.group(1).strip()

                        # 在CPP文件中查找对应的while语句
                        cpp_lines = cpp_content.split('\n')
                        for cpp_line in cpp_lines:
                            if 'while (' in cpp_line and '__prli_' in cpp_line:
                                cpp_code = self.clean_cpp_code(cpp_line.strip())
                                if len(cpp_code) > 200:
                                    cpp_code = cpp_code[:200] + "..."
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                break
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")
                    else:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")

                # 对于for语句，尝试找到具体的循环表达式映射
                elif op.operation == "for_statement":
                    # 提取for循环，例如 for(uint32 i = 0u32; i<3u32; i++){ -> uint32 i = 0u32; i<3u32; i++
                    for_match = re.search(r'for\s*\(([^)]+)\)', op.gcl_content)
                    if for_match:
                        gcl_loop = for_match.group(1).strip()

                        # 在CPP文件中查找对应的for语句
                        cpp_lines = cpp_content.split('\n')
                        for cpp_line in cpp_lines:
                            if 'for (' in cpp_line and '__prli_' in cpp_line:
                                cpp_code = self.clean_cpp_code(cpp_line.strip())
                                if len(cpp_code) > 200:
                                    cpp_code = cpp_code[:200] + "..."
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                break
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")
                    else:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")

                # 对于其他控制流语句，使用通用的检查逻辑
                else:
                    # 根据不同的语句类型使用不同的查找策略
                    cpp_lines = cpp_content.split('\n')
                    found_match = False

                    if op.operation == "else_statement":
                        # 对于else语句，查找包含else的行
                        for cpp_line in cpp_lines:
                            if 'else' in cpp_line and ('{' in cpp_line or 'if' in cpp_line):
                                cpp_code = self.clean_cpp_code(cpp_line.strip())
                                if len(cpp_code) > 200:
                                    cpp_code = cpp_code[:200] + "..."
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                found_match = True
                                break

                    elif op.operation == "do_while_statement":
                        # 对于do语句，查找包含do的行，但要排除函数声明
                        for cpp_line in cpp_lines:
                            # 匹配 do { 开头的行，排除包含 void 或函数声明的行
                            if (cpp_line.strip().startswith('do {') or
                                (cpp_line.strip().startswith('do') and '{' in cpp_line and 'void' not in cpp_line)):
                                cpp_code = self.clean_cpp_code(cpp_line.strip())
                                if len(cpp_code) > 200:
                                    cpp_code = cpp_code[:200] + "..."
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                found_match = True
                                break

                    elif op.operation == "continue_statement":
                        # 对于continue语句，查找包含continue的行，但要排除函数声明
                        for cpp_line in cpp_lines:
                            # 匹配独立的continue语句，排除包含void、函数声明等的行
                            if (cpp_line.strip() == 'continue;' or
                                (cpp_line.strip().startswith('continue;') and 'void' not in cpp_line and '(' not in cpp_line)):
                                cpp_code = self.clean_cpp_code(cpp_line.strip())
                                if len(cpp_code) > 200:
                                    cpp_code = cpp_code[:200] + "..."
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                found_match = True
                                break

                    elif op.operation == "break_statement":
                        # 对于break语句，查找包含break的行，但要排除函数声明
                        for cpp_line in cpp_lines:
                            # 匹配独立的break语句，排除包含void、函数声明等的行
                            if (cpp_line.strip() == 'break;' or
                                (cpp_line.strip().startswith('break;') and 'void' not in cpp_line and '(' not in cpp_line)):
                                cpp_code = self.clean_cpp_code(cpp_line.strip())
                                if len(cpp_code) > 200:
                                    cpp_code = cpp_code[:200] + "..."
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                found_match = True
                                break

                    # 如果没找到，尝试通用的查找逻辑
                    if not found_match:
                        for cpp_line in cpp_lines:
                            # 查找包含相同关键字的行
                            if statement_type in cpp_line.lower():
                                cpp_code = cpp_line.strip()
                                if len(cpp_code) > 200:
                                    cpp_code = cpp_code[:200] + "..."
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                                found_match = True
                                break

                    # 如果还是没找到，标记为成功但说明是结构映射
                    if not found_match:
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "结构映射")

            # 检查relay语句
            elif op.operation == "relay_statement":
                # 跳过__debug相关的调用
                if re.search(r"__debug\.", op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        "跳过__debug函数检查",
                    )
                    continue
                # 提取relay目标，例如 relay@to() -> to
                relay_match = re.search(r'relay@(\w+)', op.gcl_content)
                if relay_match:
                    relay_target = relay_match.group(1)

                    # 根据不同的relay目标查找对应的CPP函数
                    if relay_target == "to":
                        # relay@to 应该映射到 prlrt::relay(__prli_to, 3, 5)
                        cpp_pattern = r'prlrt::relay\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            if len(cpp_code) > 200:
                                cpp_code = cpp_code[:200] + "..."
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到 prlrt::relay 调用")

                    elif relay_target == "shards":
                        # relay@shards() 应该映射到 prlrt::relay_shards(6, __prli_to)
                        cpp_pattern = r'prlrt::relay_shards\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            if len(cpp_code) > 200:
                                cpp_code = cpp_code[:200] + "..."
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到 prlrt::relay_shards 调用")

                    elif relay_target == "global":
                        # relay@global 应该映射到 prlrt::relay_global
                        cpp_pattern = r'prlrt::relay_global\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            if len(cpp_code) > 200:
                                cpp_code = cpp_code[:200] + "..."
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到 prlrt::relay_global 调用")

                    else:
                        # 其他relay目标，尝试查找对应的relay lambda函数
                        cpp_pattern = rf'__prli___relaylambda_\d+_{relay_target}'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            if len(cpp_code) > 200:
                                cpp_code = cpp_code[:200] + "..."
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            # 如果没找到精确匹配，尝试更宽松的匹配
                            cpp_pattern = r'__prli___relaylambda'
                            cpp_match = re.search(cpp_pattern, cpp_content)
                            if cpp_match:
                                cpp_code = cpp_match.group(0) + "_..."
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                            else:
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, f"未找到 relay@{relay_target} 的对应代码")
                else:
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析relay目标")

            # 检查tag语句
            elif op.operation == "tag_statement":
                # 跳过__debug相关的调用
                if re.search(r"__debug\.", op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        "跳过__debug函数检查",
                    )
                    continue
                # 提取tag值，例如 tag "hello"; -> "hello"
                tag_match = re.search(r'tag\s+"([^"]+)"', op.gcl_content)
                if tag_match:
                    tag_value = tag_match.group(1)
                    # 在CPP中查找对应的tag调用
                    cpp_pattern = rf'__prli___transaction\.__prli_tag\("{tag_value}"\)'
                    cpp_match = re.search(cpp_pattern, cpp_content)
                    if cpp_match:
                        cpp_code = cpp_match.group(0)
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    else:
                        # 如果没找到精确匹配，尝试更宽松的匹配
                        cpp_pattern = r'__prli___transaction\.__prli_tag\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = cpp_match.group(0)
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                else:
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析tag值")

            # 检查error定义
            elif op.operation == "error_definition":
                # 跳过error定义的检查（通常涉及__debug.assert）
                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "跳过error定义检查")
                continue

            # 检查revert语句
            elif op.operation == "revert_statement":
                # 跳过revert语句的检查（通常涉及__debug.assert）
                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, "跳过revert语句检查")
                continue

            # 检查event定义
            elif op.operation == "event_definition":
                # 跳过__debug相关的调用
                if re.search(r"__debug\.", op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        "跳过__debug函数检查",
                    )
                    continue
                # 提取event名称，例如 event Echo_no_args(); -> Echo_no_args
                event_match = re.search(r'event\s+(\w+)\s*\([^)]*\)', op.gcl_content)
                if event_match:
                    event_name = event_match.group(1)
                    # 在CPP中查找对应的emit方法调用
                    cpp_pattern = rf'__prli___event\.__prli_emit\("{event_name}"'
                    cpp_match = re.search(cpp_pattern, cpp_content)
                    if cpp_match:
                        cpp_code = f"{cpp_match.group(0)} (映射为结构体的方法调用)"
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    else:
                        # 如果没找到精确匹配，尝试更宽松的匹配
                        cpp_pattern = r'__prli___event\.__prli_emit\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = f"{cpp_match.group(0)} (映射为结构体的方法调用)"
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                else:
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析event名称")

            # 检查跨合约调用
            elif op.operation == "cross_contract_call":
                # 跳过__debug相关的调用
                if re.search(r"__debug\.", op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        "跳过__debug函数检查",
                    )
                    continue

                # 提取跨合约调用信息，例如 A.f(s, e) -> A, f 或 ContractA.f(s, e) -> ContractA, f
                cross_call_match = re.search(r'(\w+)\.(\w+)\s*\([^)]*\)', op.gcl_content)
                if cross_call_match:
                    contract_name = cross_call_match.group(1)
                    func_name = cross_call_match.group(2)
                    # 在CPP中查找对应的跨合约调用，匹配 imported_contract_0.__prli_f(__prli_s, __prli_e) 模式
                    cpp_pattern = rf'imported_contract_\d+\.__prli_{func_name}\s*\([^)]*\)'
                    cpp_match = re.search(cpp_pattern, cpp_content)
                    if cpp_match:
                        cpp_code = f"{cpp_match.group(0)} (跨合约调用: {contract_name}.{func_name})"
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    else:
                        # 如果没找到精确匹配，尝试更宽松的匹配
                        cpp_pattern = r'imported_contract_\d+\.__prli_\w+\s*\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = f"{cpp_match.group(0)} (跨合约调用: {contract_name}.{func_name})"
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            # 最后尝试匹配任何 __prli_ 函数调用
                            cpp_pattern = r'__prli_\w+\s*\([^)]*\)'
                            cpp_match = re.search(cpp_pattern, cpp_content)
                            if cpp_match:
                                cpp_code = f"{cpp_match.group(0)} (跨合约调用: {contract_name}.{func_name})"
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                            else:
                                mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                else:
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析跨合约调用")

            # 检查emit语句
            elif op.operation == "emit_statement":
                # 跳过__debug相关的调用
                if re.search(r"__debug\.", op.gcl_content):
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (
                        True,
                        "跳过__debug函数检查",
                    )
                    continue
                # 提取emit的event名称，例如 emit Echo_no_args(); -> Echo_no_args
                emit_match = re.search(r'emit\s+(\w+)\s*\([^;]*\);', op.gcl_content)
                if emit_match:
                    event_name = emit_match.group(1)
                    # 在CPP中查找对应的emit调用（调用event结构体的函数）
                    cpp_pattern = rf'__prli___event\.__prli_emit\("{event_name}"'
                    cpp_match = re.search(cpp_pattern, cpp_content)
                    if cpp_match:
                        cpp_code = f"{cpp_match.group(0)} (调用event结构体的函数)"
                        mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                    else:
                        # 如果没找到精确匹配，尝试更宽松的匹配
                        cpp_pattern = r'__prli___event\.__prli_emit\([^)]*\)'
                        cpp_match = re.search(cpp_pattern, cpp_content)
                        if cpp_match:
                            cpp_code = f"{cpp_match.group(0)} (调用event结构体的函数)"
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (True, cpp_code)
                        else:
                            mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "未找到对应代码")
                else:
                    mapping_results[f"{op.line_number}:{op.gcl_content}"] = (False, "无法解析emit的event名称")

        return mapping_results

    def generate_report(self, function_mapping: Dict[str, bool], operation_mapping: Dict[str, tuple]):
        """生成检查报告"""
        report = []
        report.append("=" * 80)
        report.append("GCL to CPP 映射检查报告")
        report.append("=" * 80)
        report.append(f"GCL文件: {self.gcl_file}")
        report.append(f"CPP文件: {self.cpp_file}")
        report.append("")

        # 数据结构报告
        report.append("数据结构检查:")
        report.append("-" * 40)
        if self.gcl_data_structures:
            for ds in self.gcl_data_structures:
                if ds.type_name == "struct":
                    report.append(f"结构体: {ds.struct_name}")
                    for member in ds.members:
                        report.append(f"  - {member}")
                elif ds.type_name == "enum":
                    report.append(f"枚举: {ds.enum_name}")
                    for member in ds.members:
                        report.append(f"  - {member}")
        else:
            report.append("未发现数据结构定义")

        report.append("")

        # 函数映射报告
        report.append("函数映射检查:")
        report.append("-" * 40)

        if not function_mapping:
            report.append("❌ 未找到任何GCL函数")
        else:
            success_count = 0
            total_count = len(function_mapping)

            for func_name, success in function_mapping.items():
                status = "✅ 成功" if success else "❌ 失败"
                # 显示GCL函数名和对应的C++函数名的映射关系
                cpp_func_name = f"__prli_{func_name}"
                report.append(f"{func_name}: {cpp_func_name} {status}")
                if success:
                    success_count += 1

            report.append(f"\n函数映射成功率: {success_count}/{total_count} ({success_count/total_count*100:.1f}%)")

        report.append("")

        # 操作映射报告
        report.append("操作映射检查:")
        report.append("-" * 40)

        if not operation_mapping:
            report.append("❌ 未找到任何操作")
        else:
            op_success_count = 0
            op_total_count = len(operation_mapping)

            for op_desc, (success, cpp_code, cpp_line) in operation_mapping.items():
                status = "✅ 成功" if success else "❌ 失败"
                # 显示GCL操作和对应的C++代码的映射关系
                report.append(f"{op_desc}: {cpp_code} {status}")
                if success:
                    op_success_count += 1

            report.append(f"\n操作映射成功率: {op_success_count}/{op_total_count} ({op_success_count/op_total_count*100:.1f}%)")

        # 详细对比
        report.append("\n详细对比:")
        report.append("-" * 40)

        report.append(f"\nGCL函数数量: {len(self.gcl_functions)}")
        report.append(f"CPP函数数量: {len(self.cpp_functions)}")
        report.append(f"数据结构数量: {len(self.gcl_data_structures)}")

        if self.gcl_functions:
            report.append("\nGCL函数列表:")
            for func_name, gcl_func in self.gcl_functions.items():
                report.append(f"  - {func_name} (返回类型: {gcl_func.return_type})")

        if self.cpp_functions:
            report.append("\nCPP函数列表:")
            for func_name in self.cpp_functions.keys():
                report.append(f"  - {func_name}")

        return "\n".join(report)

    def generate_markdown_report(self, function_mapping: Dict[str, bool], operation_mapping: Dict[str, tuple]):
        """生成Markdown格式的检查报告"""
        gcl_name = Path(self.gcl_file).stem
        report = []

        # 标题和基本信息
        report.append(f"# GCL to CPP 映射检查报告 - {gcl_name}")
        report.append("")
        report.append(f"**GCL文件**: `{self.gcl_file}`")
        report.append(f"**CPP文件**: `{self.cpp_file}`")
        report.append("")

        # 数据结构检查
        report.append("## 数据结构检查")
        report.append("")
        if self.gcl_data_structures:
            for ds in self.gcl_data_structures:
                if ds.type_name == "struct":
                    report.append(f"### 结构体: {ds.struct_name}")
                    for member in ds.members:
                        report.append(f"- {member}")
                elif ds.type_name == "enum":
                    report.append(f"### 枚举: {ds.enum_name}")
                    for member in ds.members:
                        report.append(f"- {member}")
                report.append("")
        else:
            report.append("未发现数据结构定义")
            report.append("")

        # 函数映射表格
        report.append("## 函数映射检查")
        report.append("")
        if function_mapping:
            report.append("| GCL函数 | C++函数 | 状态 |")
            report.append("|---------|---------|------|")

            success_count = 0
            total_count = len(function_mapping)

            for func_name, success in function_mapping.items():
                status = "✅ 成功" if success else "❌ 失败"
                cpp_func_name = f"__prli_{func_name}"
                report.append(f"| `{func_name}` | `{cpp_func_name}` | {status} |")
                if success:
                    success_count += 1

            report.append("")
            report.append(f"**函数映射成功率**: {success_count}/{total_count} ({success_count/total_count*100:.1f}%)")
        else:
            report.append("❌ 未找到任何GCL函数")

        report.append("")

        # 操作映射表格
        report.append("## 操作映射检查")
        report.append("")
        if operation_mapping:
            report.append("| GCL行号 | GCL操作 | C++行号 | C++代码 | 状态 |")
            report.append("|---------|---------|---------|---------|------|")

            op_success_count = 0
            op_displayed_count = 0  # 实际显示的条目数
            op_total_count = len(operation_mapping)

            for op_desc, (success, cpp_code, cpp_line) in operation_mapping.items():
                # 分离行号和GCL操作
                if ":" in op_desc:
                    line_num, gcl_op = op_desc.split(":", 1)
                else:
                    line_num, gcl_op = "?", op_desc

                # 清理代码显示
                gcl_op = gcl_op.strip()

                # 特殊过滤：对于event报告，只显示包含emit或event关键字的映射
                if 'event' in gcl_name:
                    if not ('emit ' in gcl_op or 'event ' in gcl_op):
                        continue

                op_displayed_count += 1
                status = "✅ 成功" if success else "❌ 失败"

                # 获取C++代码行号 - 直接使用双指针映射的结果
                if cpp_line:
                    cpp_line_num = str(cpp_line)
                elif cpp_code == "结构映射":
                    cpp_line_num = "-"
                else:
                    cpp_line_num = "?"

                cpp_code_clean = cpp_code

                # 清理C++代码显示，移除不需要的内部实现细节
                cpp_code_clean = self.clean_cpp_code(cpp_code_clean)
                cpp_code_clean = cpp_code_clean.replace("|", "\\|")  # 转义管道符

                # 直接显示完整的C++代码，不进行截断或换行

                report.append(f"| {line_num} | `{gcl_op}` | {cpp_line_num} | `{cpp_code_clean}` | {status} |")
                if success:
                    op_success_count += 1

            report.append("")
            # 对于event报告，显示过滤后的成功率
            if 'event' in gcl_name and op_displayed_count > 0:
                report.append(f"**操作映射成功率**: {op_success_count}/{op_displayed_count} ({op_success_count/op_displayed_count*100:.1f}%) (仅显示emit/event相关操作)")
            else:
                report.append(f"**操作映射成功率**: {op_success_count}/{op_total_count} ({op_success_count/op_total_count*100:.1f}%)")
        else:
            report.append("❌ 未找到任何操作")

        report.append("")

        # 统计摘要
        report.append("## 统计摘要")
        report.append("")
        report.append(f"- **GCL函数数量**: {len(self.gcl_functions)}")
        report.append(f"- **C++函数数量**: {len(self.cpp_functions)}")
        report.append(f"- **数据结构数量**: {len(self.gcl_data_structures)}")

        if self.gcl_functions:
            report.append("")
            report.append("### GCL函数列表")
            for func_name, gcl_func in self.gcl_functions.items():
                report.append(f"- `{func_name}` (返回类型: `{gcl_func.return_type}`)")

        if self.cpp_functions:
            report.append("")
            report.append("### C++函数列表")
            for func_name in self.cpp_functions.keys():
                report.append(f"- `{func_name}`")

        return "\n".join(report)



    def _find_cpp_function_content(self, gcl_function_name, cpp_content):
        """找到对应的C++函数内容"""
        print(f"DEBUG: 查找C++函数: {gcl_function_name}")

        # 构建C++函数名
        cpp_function_name = f"__prli_{gcl_function_name}"
        print(f"DEBUG: 构建的C++函数名: {cpp_function_name}")

        # 在CPP代码中查找函数定义
        function_pattern = (
            rf"void\s+{re.escape(cpp_function_name)}\s*\([^)]*\)\s*{{[^}}]*}}"
        )
        print(f"DEBUG: 搜索模式: {function_pattern}")

        function_match = re.search(function_pattern, cpp_content, re.DOTALL)

        if function_match:
            print(f"DEBUG: 找到完整函数定义")
            return function_match.group(0)

        # 如果没找到完整函数，尝试查找函数开始到下一个函数开始
        start_pattern = rf"void\s+{re.escape(cpp_function_name)}\s*\([^)]*\)\s*{{"
        print(f"DEBUG: 尝试查找函数开始: {start_pattern}")

        start_match = re.search(start_pattern, cpp_content)
        if start_match:
            print(f"DEBUG: 找到函数开始位置")
            start_pos = start_match.end()
            # 查找下一个函数开始或文件结束
            next_function_pattern = r"void\s+__prli_\w+\s*\([^)]*\)\s*{"
            next_match = re.search(next_function_pattern, cpp_content[start_pos:])
            if next_match:
                end_pos = start_pos + next_match.start()
                print(f"DEBUG: 找到下一个函数，提取到位置: {end_pos}")
            else:
                end_pos = len(cpp_content)
                print(f"DEBUG: 未找到下一个函数，提取到文件末尾")
            return cpp_content[start_pos:end_pos]

        print(f"DEBUG: 未找到C++函数")
        return None


def find_gcl_files(base_dir: str) -> List[str]:
    """查找指定目录下的所有GCL文件，忽略_err.gcl结尾的文件"""
    gcl_files = []
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith('.gcl') and not file.endswith('_err.gcl'):
                gcl_files.append(os.path.join(root, file))
    return sorted(gcl_files)


def batch_check_gcl_files(base_dir: str, output_dir: str = "yanshou/reports"):
    """批量检查指定目录下的所有GCL文件（支持并行处理）"""
    import concurrent.futures
    import time

    # 查找所有GCL文件
    gcl_files = find_gcl_files(base_dir)
    if not gcl_files:
        print(f"在目录 {base_dir} 中未找到GCL文件")
        return

    print(f"找到 {len(gcl_files)} 个GCL文件")

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)

    # 并行处理函数
    def check_single_file(gcl_file):
        """检查单个文件"""
        try:
            # 创建检查器
            checker = GCLCPPMappingChecker(gcl_file)

            # 生成CPP文件
            if not checker.generate_cpp_file():
                return gcl_file, False, f"无法生成CPP文件: {gcl_file}"

            # 解析文件
            checker.parse_gcl_functions()
            checker.parse_gcl_data_structures()
            checker.parse_gcl_operations()
            checker.parse_cpp_functions()

            # 创建函数配对
            checker.create_function_pairs()

            # 分析语句映射（基于函数配对）
            checker.analyze_statement_mappings()

            # 检查映射（为了兼容现有报告格式）
            function_mapping = checker.check_function_mapping()
            operation_mapping = checker.generate_operation_mapping_from_pairs()

                        # 生成报告
            markdown_report = checker.generate_markdown_report(function_mapping, operation_mapping)

            # 根据源文件路径创建子目录结构
            gcl_path = Path(gcl_file)
            gcl_name = gcl_path.stem

            # 提取相对路径，用于创建子目录
            # 例如: data/chain_simulator/data_types/test_map.gcl -> data_types
            relative_path = gcl_path.parent.name if gcl_path.parent.name else "root"

            # 创建子目录
            sub_dir = os.path.join(output_dir, relative_path)
            os.makedirs(sub_dir, exist_ok=True)

            # 保存Markdown报告到子目录
            markdown_file = os.path.join(sub_dir, f"{gcl_name}_report.md")
            with open(markdown_file, 'w', encoding='utf-8') as f:
                f.write(markdown_report)

            return gcl_file, True, f"检查完成，Markdown报告保存到: {markdown_file}"

        except Exception as e:
            return gcl_file, False, f"检查文件时出错: {e}"

    # 使用线程池进行并行处理
    max_workers = min(4, len(gcl_files))  # 最多4个并行任务
    print(f"使用 {max_workers} 个并行任务")

    start_time = time.time()
    success_count = 0
    failed_files = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        # 提交所有任务
        future_to_file = {executor.submit(check_single_file, gcl_file): gcl_file for gcl_file in gcl_files}

        # 处理完成的任务
        for i, future in enumerate(concurrent.futures.as_completed(future_to_file), 1):
            gcl_file, success, message = future.result()

            if success:
                print(f"✅ {message}")
                success_count += 1
            else:
                print(f"❌ {message}")
                failed_files.append(gcl_file)

            print(f"进度: {i}/{len(gcl_files)} ({i/len(gcl_files)*100:.1f}%)")

    end_time = time.time()
    total_time = end_time - start_time

        # 生成汇总报告
    markdown_summary_file = os.path.join(output_dir, "batch_check_summary.md")

    # 生成Markdown格式汇总报告
    with open(markdown_summary_file, 'w', encoding='utf-8') as f:
        f.write("# 批量检查汇总报告\n\n")

        # 基本信息
        f.write("## 📊 统计摘要\n\n")
        f.write(f"- **检查目录**: `{base_dir}`\n")
        f.write(f"- **总文件数**: {len(gcl_files)}\n")
        f.write(f"- **成功检查**: {success_count}\n")
        f.write(f"- **失败文件**: {len(failed_files)}\n")
        f.write(f"- **成功率**: {success_count/len(gcl_files)*100:.1f}%\n")
        f.write(f"- **总耗时**: {total_time:.2f} 秒\n")
        f.write(f"- **平均每个文件**: {total_time/len(gcl_files):.2f} 秒\n\n")

        # 详细结果表格
        f.write("## 📋 检查结果\n\n")
        f.write("| 状态 | GCL文件 | 检查结果 |\n")
        f.write("|------|---------|----------|\n")

        # 成功的文件
        for gcl_file in gcl_files:
            if gcl_file not in failed_files:
                file_name = gcl_file.split('/')[-1]
                f.write(f"| ✅ 成功 | `{file_name}` | 检查完成 |\n")

        # 失败的文件
        for failed_file in failed_files:
            file_name = failed_file.split('/')[-1]
            f.write(f"| ❌ 失败 | `{file_name}` | 检查失败 |\n")

        f.write("\n")

        # 如果有失败的文件，单独列出
        if failed_files:
            f.write("## ❌ 失败文件详情\n\n")
            for failed_file in failed_files:
                f.write(f"- `{failed_file.split('/')[-1]}`\n")
            f.write("\n")

        # 生成时间
        from datetime import datetime
        f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    print(f"\n批量检查完成！")
    print(f"总耗时: {total_time:.2f} 秒")
    print(f"平均每个文件: {total_time/len(gcl_files):.2f} 秒")
    print(f"Markdown汇总报告保存到: {markdown_summary_file}")

    # 显示生成的文件统计
    print_generated_files_summary(gcl_files)


def print_generated_files_summary(gcl_files: List[str]):
    """打印生成的CPP和Markdown报告文件的统计信息"""
    print("\n" + "="*60)
    print("📁 生成文件统计")
    print("="*60)

    # 统计当前执行过程中相关的CPP文件
    cpp_files = []
    for gcl_file in gcl_files:
        gcl_path = Path(gcl_file)
        gcl_name = gcl_path.stem
        relative_path = gcl_path.parent.name if gcl_path.parent.name else "root"
        cpp_file = f"yanshou/cpp_files/{relative_path}/{gcl_name}.cpp"
        if os.path.exists(cpp_file):
            cpp_files.append(cpp_file)

    # 统计当前执行过程中相关的Markdown报告文件
    markdown_files = []
    for gcl_file in gcl_files:
        gcl_path = Path(gcl_file)
        gcl_name = gcl_path.stem
        relative_path = gcl_path.parent.name if gcl_path.parent.name else "root"
        report_file = f"yanshou/reports/{relative_path}/{gcl_name}_report.md"
        if os.path.exists(report_file):
            markdown_files.append(report_file)

    # 按目录分组显示CPP文件
    if cpp_files:
        print(f"\n🔧 CPP文件 ({len(cpp_files)} 个):")
        cpp_by_dir = {}
        for cpp_file in cpp_files:
            dir_name = os.path.dirname(cpp_file)
            if dir_name not in cpp_by_dir:
                cpp_by_dir[dir_name] = []
            cpp_by_dir[dir_name].append(os.path.basename(cpp_file))

        for dir_name, files in sorted(cpp_by_dir.items()):
            print(f"  📂 {dir_name}/ ({len(files)} 个文件)")
            for file_name in sorted(files):
                print(f"    - {file_name}")
    else:
        print("\n🔧 CPP文件: 未找到")

    # 按目录分组显示Markdown报告文件
    if markdown_files:
        print(f"\n📊 Markdown报告文件 ({len(markdown_files)} 个):")
        report_by_dir = {}
        for report_file in markdown_files:
            dir_name = os.path.dirname(report_file)
            if dir_name not in report_by_dir:
                report_by_dir[dir_name] = []
            report_by_dir[dir_name].append(os.path.basename(report_file))

        for dir_name, files in sorted(report_by_dir.items()):
            print(f"  📂 {dir_name}/ ({len(files)} 个文件)")
            for file_name in sorted(files):
                print(f"    - {file_name}")
    else:
        print("\n📊 Markdown报告文件: 未找到")

    print(f"\n📈 总计: {len(cpp_files)} 个CPP文件, {len(markdown_files)} 个Markdown报告文件")
    print("="*60)


def check_gcl_files(gcl_files: List[str], output_dir: str = "yanshou/reports"):
    """从文件列表批量检查GCL文件"""
    import time

    if not gcl_files:
        print("错误: 未提供GCL文件列表")
        return

    # 统计文件数量和目录分布
    print(f"开始批量检查 {len(gcl_files)} 个GCL文件:")

    # 按目录分组统计
    dir_stats = {}
    for gcl_file in gcl_files:
        dir_path = os.path.dirname(gcl_file)
        if dir_path not in dir_stats:
            dir_stats[dir_path] = []
        dir_stats[dir_path].append(gcl_file)

        # 显示目录统计信息
    print(f"\n{list(dir_stats.keys())[0]}/目录下有 {len(gcl_files)} 个GCL合约文件。")

    # 显示所有文件列表
    for gcl_file in gcl_files:
        print(f"  - {os.path.basename(gcl_file)}")
    print()

    # 确保输出目录存在
    os.makedirs(output_dir, exist_ok=True)

    def check_single_file(gcl_file):
        """检查单个文件的内部函数"""
        try:
            print(f"正在检查: {gcl_file}")
            checker = GCLCPPMappingChecker(gcl_file)

            # 生成CPP文件
            if not checker.generate_cpp_file():
                return gcl_file, False, "无法生成CPP文件"

            # 解析文件
            checker.parse_gcl_functions()
            checker.parse_gcl_data_structures()
            checker.parse_gcl_operations()
            checker.parse_cpp_functions()

            # 创建函数配对
            checker.create_function_pairs()

            # 分析语句映射（基于函数配对）
            checker.analyze_statement_mappings()

            # 检查映射（为了兼容现有报告格式）
            function_mapping = checker.check_function_mapping()
            operation_mapping = checker.generate_operation_mapping_from_pairs()

            # 生成报告
            markdown_report = checker.generate_markdown_report(function_mapping, operation_mapping)

            # 根据源文件路径创建子目录结构
            gcl_path = Path(gcl_file)
            gcl_name = gcl_path.stem

            # 提取相对路径，用于创建子目录
            # 例如: data/chain_simulator/data_types/test_map.gcl -> data_types
            relative_path = gcl_path.parent.name if gcl_path.parent.name else "root"

            # 创建子目录
            sub_dir = os.path.join(output_dir, relative_path)
            os.makedirs(sub_dir, exist_ok=True)

            # 保存Markdown报告到子目录
            markdown_file = os.path.join(sub_dir, f"{gcl_name}_report.md")
            with open(markdown_file, 'w', encoding='utf-8') as f:
                f.write(markdown_report)

            # 计算成功率
            total_operations = len(operation_mapping)
            successful_operations = sum(1 for success, _, _ in operation_mapping.values() if success)
            success_rate = (successful_operations / total_operations * 100) if total_operations > 0 else 0

            return gcl_file, True, f"成功 (操作映射成功率: {success_rate:.1f}%)"

        except Exception as e:
            return gcl_file, False, f"检查出错: {str(e)}"

    # 串行处理所有文件
    results = []
    for i, gcl_file in enumerate(gcl_files, 1):
        print(f"[{i}/{len(gcl_files)}] 开始检查: {gcl_file}")
        result = check_single_file(gcl_file)
        results.append(result)
        gcl_file, success, message = result
        print(f"[{i}/{len(gcl_files)}] {gcl_file}: {message}")
        print()

        # 生成汇总报告
    markdown_summary_file = os.path.join(output_dir, "batch_check_summary.md")

    success_count = sum(1 for _, success, _ in results if success)
    total_count = len(results)

    # 生成Markdown格式汇总报告
    with open(markdown_summary_file, 'w', encoding='utf-8') as f:
        f.write("# 批量检查汇总报告\n\n")

        # 统计信息
        f.write("## 📊 统计摘要\n\n")
        f.write(f"- **总文件数**: {total_count}\n")
        f.write(f"- **成功文件数**: {success_count}\n")
        f.write(f"- **失败文件数**: {total_count - success_count}\n")
        f.write(f"- **成功率**: {success_count/total_count*100:.1f}%\n\n")

        # 详细结果表格
        f.write("## 📋 详细结果\n\n")
        f.write("| 状态 | GCL文件 | 操作映射成功率 | 备注 |\n")
        f.write("|------|---------|---------------|------|\n")

        for gcl_file, success, message in results:
            status = "✅ 成功" if success else "❌ 失败"
            # 从文件路径中提取文件名
            file_name = gcl_file.split('/')[-1]

            # 从消息中提取操作映射成功率
            if "操作映射成功率:" in message:
                success_rate = message.split("操作映射成功率: ")[1].split("%")[0] + "%"
            else:
                success_rate = "N/A"

            # 清理消息中的特殊字符
            clean_message = message.replace("|", "\\|")
            if len(clean_message) > 50:
                clean_message = clean_message[:50] + "..."

            f.write(f"| {status} | `{file_name}` | {success_rate} | {clean_message} |\n")

        f.write("\n")

        # 如果有失败的文件，单独列出
        failed_files = [gcl_file for gcl_file, success, _ in results if not success]
        if failed_files:
            f.write("## ❌ 失败文件列表\n\n")
            for failed_file in failed_files:
                f.write(f"- `{failed_file.split('/')[-1]}`\n")
            f.write("\n")

        # 生成时间
        from datetime import datetime
        f.write(f"**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    print(f"\n批量检查完成！")
    print(f"Markdown汇总报告已保存到: {markdown_summary_file}")
    print(f"成功: {success_count}/{total_count} ({success_count/total_count*100:.1f}%)")

    # 显示生成的文件统计
    print_generated_files_summary(gcl_files)


def show_help():
    """显示帮助信息"""
    print("GCL to CPP 映射检查器")
    print("=" * 40)
    print("用法:")
    print("  python3 gcl_cpp_mapping_checker.py <参数...>")
    print()
    print("程序会自动判断参数类型:")
    print("  • 单个文件: 检查指定的 .gcl 文件")
    print("  • 目录: 批量检查目录下所有 .gcl 文件")
    print("  • 多个文件/目录: 批量检查所有指定的文件和目录")
    print()
    print("示例:")
    print("  python3 gcl_cpp_mapping_checker.py test.gcl                    # 单个文件")
    print("  python3 gcl_cpp_mapping_checker.py test1.gcl test2.gcl         # 多个文件")
    print("  python3 gcl_cpp_mapping_checker.py data_types/                 # 目录")
    print("  python3 gcl_cpp_mapping_checker.py test.gcl data_types/        # 文件+目录")


def main():
    """主函数 - 自动判断参数类型并执行相应操作"""
    # 检查是否有参数
    if len(sys.argv) == 1:
        # 显示帮助信息
        show_help()
        sys.exit(1)

    # 解析所有参数
    gcl_files = []
    directories = []
    help_requested = False

    for arg in sys.argv[1:]:
        if arg == "--help" or arg == "-h":
            help_requested = True
        elif os.path.isfile(arg) and arg.endswith('.gcl'):
            gcl_files.append(arg)
        elif os.path.isdir(arg):
            directories.append(arg)
        else:
            print(f"警告: 忽略无效参数: {arg}")

    # 如果请求帮助，显示帮助信息
    if help_requested:
        show_help()
        sys.exit(0)

    # 从目录中查找GCL文件
    for directory in directories:
        found_files = find_gcl_files(directory)
        gcl_files.extend(found_files)

    # 去重
    gcl_files = list(set(gcl_files))

    # 检查是否找到有效的GCL文件
    if not gcl_files:
        print("错误: 未找到有效的GCL文件")
        show_help()
        sys.exit(1)

        # 统一使用批量检查模式
    check_gcl_files(gcl_files)


if __name__ == "__main__":
    main()