#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GCL to EWASM 函数映射检查器
用于检查GCL文件中的函数定义与EWASM文件中生成的函数是否一一对应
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
import sys
from datetime import datetime
import yaml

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
    wat_content: str = ""

    def __post_init__(self):
        if self.parameters is None:
            self.parameters = []


@dataclass
class OperationInfo:
    """操作信息"""
    operation: str
    line_number: int
    gcl_content: str
    wat_content: str = ""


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
class SpecialOperationInfo:
    """特殊指令信息"""
    operation: str      # 逻辑指令名（如 "gas.cost"）
    wat_instruction: str = ""  # 实际找到的WAT指令
    found_in_wat: bool = False  # 是否在WAT中找到
    line_number: int = 0
    gcl_content: str = ""


class GCLEWASMMappingChecker:
    """GCL到eWASM指令映射检查器"""

    def __init__(self, gcl_file: str, wat_file: str = None):
        self.gcl_file = gcl_file
        self.wat_file = wat_file
        self.extend_wat_file = None  # 新增：extend.wat文件路径
        self.extend_wat_content = ""  # 新增：extend.wat文件内容
        self.gcl_functions: Dict[str, FunctionInfo] = {}
        self.wat_functions: Dict[str, FunctionInfo] = {}
        self.gcl_operations: List[OperationInfo] = []
        self.wat_operations: List[OperationInfo] = []
        self.gcl_data_structures: List[DataStructureInfo] = []
        self.special_operations: List[SpecialOperationInfo] = []  # 特殊指令列表
        self.transpiler_path = path_config.transpiler_path
        self.config_path = os.path.join(path_config.gcl_bin_path, "config.yaml")
        self.mapping_config = self.load_mapping_config()

    def load_mapping_config(self) -> Dict[str, str]:
        """加载映射配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
                return config.get('replacements', {})
        except Exception as e:
            print(f"警告: 无法加载配置文件 {self.config_path}: {e}")
            return {}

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

    def generate_wat_file(self) -> bool:
        """使用transpiler生成extend.wat文件"""
        if not os.path.exists(self.transpiler_path):
            print(f"错误: transpiler不存在: {self.transpiler_path}")
            return False

        try:
            # 生成文件路径
            gcl_path = Path(self.gcl_file)
            gcl_name = gcl_path.stem

            # 提取相对路径，用于创建子目录
            relative_path = gcl_path.parent.name if gcl_path.parent.name else "root"

            # 创建必要的目录 - 使用脚本所在目录的绝对路径
            script_dir = Path(__file__).parent
            extend_wat_dir = script_dir / "extend_wat_files" / relative_path
            wat_dir = script_dir / "wat_files" / relative_path
            os.makedirs(extend_wat_dir, exist_ok=True)
            os.makedirs(wat_dir, exist_ok=True)

            # 设置目标文件路径
            extend_wat_path = extend_wat_dir / f"{gcl_name}.extend.wat"
            wat_path = wat_dir / f"{gcl_name}.wat"
            self.extend_wat_file = str(extend_wat_path)
            self.wat_file = str(wat_path)

            # 检查是否已经存在extend.wat和wat文件，如果存在则直接使用
            if os.path.exists(extend_wat_path) and os.path.exists(wat_path):
                print(f"✅ 使用已存在的extend.wat文件: {gcl_name}")
                print(f"✅ 使用已存在的wat文件: {gcl_name}")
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
            yanshou_dir = os.path.abspath("yanshou")

            if len(all_files) == 1:
                # 单文件编译，添加ewasm和bin参数
                abs_gcl_file = os.path.abspath(self.gcl_file)
                cmd = [
                    "./transpiler_cmd",
                    "--contract",
                    abs_gcl_file,
                    "--ewasm",
                    "--bin",
                    "--perf",
                    "--profiling",
                ]
            else:
                # 多文件编译，添加ewasm和bin参数
                abs_files = [os.path.abspath(f) for f in all_files]
                files_str = ",".join(abs_files)
                cmd = ["./transpiler_cmd", "--contracts", files_str, "--ewasm", "--bin", "--perf", "--profiling"]
                print(f"使用多文件编译: {files_str}")

            # 设置环境变量，确保能找到共享库
            env = os.environ.copy()
            env['LD_LIBRARY_PATH'] = f"{transpiler_dir}:{env.get('LD_LIBRARY_PATH', '')}"
            env['PATH'] = f"{transpiler_dir}:{env.get('PATH', '')}"

            print(f"执行transpiler_cmd命令: {' '.join(cmd)}")
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=30, cwd=transpiler_dir, env=env)

            if result.returncode == 0:
                print("✅ transpiler_cmd 执行成功")
                # 持续检查文件是否生成，最多等待10秒
                import time
                import shutil

                # 原始文件路径 - transpiler会在GCL文件同目录下生成
                gcl_name = gcl_path.stem
                original_extend_wat_path = gcl_path.parent / f"{gcl_name}.extend.wat"
                original_wat_path = gcl_path.parent / f"{gcl_name}.wat"

                max_wait_time = 120  # 最大等待时间（秒）
                check_interval = 0.5  # 检查间隔（秒）
                waited_time = 0

                print(f"等待生成extend.wat文件: {original_extend_wat_path}")
                print(f"等待生成wat文件: {original_wat_path}")

                print(f"开始等待文件生成...")
                print(f"  - 最大等待时间: {max_wait_time} 秒")
                print(f"  - 检查间隔: {check_interval} 秒")
                print(f"  - 目标extend.wat文件: {original_extend_wat_path}")
                print(f"  - 目标wat文件: {original_wat_path}")

                # 先等待一小段时间让文件系统同步
                print("等待文件系统同步...")
                time.sleep(1)
                print("开始检查文件生成状态...")

                while (
                    not os.path.exists(original_extend_wat_path)
                    or not os.path.exists(original_wat_path)
                ) and waited_time < max_wait_time:
                    time.sleep(check_interval)
                    waited_time += check_interval
                    if waited_time % 5 == 0:  # 每5秒打印一次进度
                        print(f"已等待 {waited_time} 秒...")
                        print(f"  - 检查extend.wat文件: {original_extend_wat_path}")
                        print(
                            f"  - extend.wat文件存在: {'是' if os.path.exists(original_extend_wat_path) else '否'}"
                        )
                        print(f"  - 检查wat文件: {original_wat_path}")
                        print(
                            f"  - wat文件存在: {'是' if os.path.exists(original_wat_path) else '否'}"
                        )
                        # 检查文件是否存在
                        if os.path.exists(original_extend_wat_path) and os.path.exists(
                            original_wat_path
                        ):
                            print(f"✅ 发现所有文件")
                            break

                # 检查是否有可用的extend.wat和wat文件
                if os.path.exists(original_extend_wat_path) and os.path.exists(
                    original_wat_path
                ):
                    # 增加文件大小验证，确保文件完全写入
                    print("正在验证生成的文件完整性...")

                    # 验证文件大小
                    extend_wat_size = os.path.getsize(original_extend_wat_path)
                    wat_size = os.path.getsize(original_wat_path)

                    print(f"  - extend.wat文件大小: {extend_wat_size} 字节")
                    print(f"  - wat文件大小: {wat_size} 字节")

                    # 检查文件是否为空或过小（小于100字节认为无效）
                    if extend_wat_size < 100 or wat_size < 100:
                        print(f"⚠️ 生成的文件过小，可能未完全写入")
                        print(
                            f"  - extend.wat文件大小: {extend_wat_size} 字节 (期望 > 100)"
                        )
                        print(f"  - wat文件大小: {wat_size} 字节 (期望 > 100)")

                        # 等待更长时间让文件系统完全同步
                        print("等待文件系统完全同步...")
                        time.sleep(5)

                        # 重新检查文件大小
                        extend_wat_size = os.path.getsize(original_extend_wat_path)
                        wat_size = os.path.getsize(original_wat_path)
                        print(f"重新检查后文件大小:")
                        print(f"  - extend.wat文件大小: {extend_wat_size} 字节")
                        print(f"  - wat文件大小: {wat_size} 字节")

                        # 如果文件仍然过小，尝试重新生成
                        if extend_wat_size < 100 or wat_size < 100:
                            print(f"❌ 文件大小仍然不足，尝试重新生成...")

                            # 删除可能损坏的文件
                            if os.path.exists(original_extend_wat_path):
                                os.remove(original_extend_wat_path)
                            if os.path.exists(original_wat_path):
                                os.remove(original_wat_path)

                            # 重新执行transpiler
                            print("重新执行transpiler_cmd...")
                            retry_result = subprocess.run(
                                cmd,
                                capture_output=True,
                                text=True,
                                timeout=30,
                                cwd=transpiler_dir,
                                env=env,
                            )

                            if retry_result.returncode == 0:
                                print("✅ 重试transpiler_cmd成功")
                                # 等待文件重新生成
                                time.sleep(3)

                                # 重新检查文件
                                if os.path.exists(
                                    original_extend_wat_path
                                ) and os.path.exists(original_wat_path):
                                    extend_wat_size = os.path.getsize(
                                        original_extend_wat_path
                                    )
                                    wat_size = os.path.getsize(original_wat_path)

                                    if extend_wat_size >= 100 and wat_size >= 100:
                                        print(f"✅ 重试后文件生成成功")
                                        print(
                                            f"  - extend.wat文件大小: {extend_wat_size} 字节"
                                        )
                                        print(f"  - wat文件大小: {wat_size} 字节")
                                    else:
                                        print(f"❌ 重试后文件仍然无效")
                                        return False
                                else:
                                    print(f"❌ 重试后文件仍未生成")
                                    return False
                            else:
                                print(f"❌ 重试transpiler_cmd失败")
                                return False

                    # 验证文件内容（检查文件开头是否包含有效内容）
                    try:
                        with open(original_extend_wat_path, "r", encoding="utf-8") as f:
                            extend_wat_content = f.read(100)  # 读取前100个字符

                        with open(original_wat_path, "r", encoding="utf-8") as f:
                            wat_content = f.read(100)  # 读取前100个字符

                        # 检查文件内容是否有效
                        if not extend_wat_content.strip() or not wat_content.strip():
                            print(f"❌ 生成的文件内容为空")
                            return False

                        # 检查extend.wat文件是否包含WebAssembly模块声明
                        if not extend_wat_content.startswith("(module"):
                            print(
                                f"⚠️ extend.wat文件可能格式不正确，开头内容: {extend_wat_content[:50]}..."
                            )

                        print(f"✅ 文件内容验证通过")

                    except Exception as e:
                        print(f"❌ 文件内容验证失败: {e}")
                        return False

                    # 移动生成的文件到对应的目录
                    print("正在复制生成的文件...")

                    # 定义可靠的复制函数
                    def reliable_copy_file(
                        src_path, dst_path, max_retries=3, retry_delay=1
                    ):
                        """可靠的文件复制函数，包含重试机制和完整性验证"""
                        for attempt in range(max_retries):
                            try:
                                print(
                                    f"  尝试复制 {src_path} -> {dst_path} (第{attempt + 1}次)"
                                )

                                # 确保目标目录存在
                                os.makedirs(os.path.dirname(dst_path), exist_ok=True)

                                # 先删除可能存在的目标文件
                                if os.path.exists(dst_path):
                                    os.remove(dst_path)
                                    time.sleep(0.1)  # 短暂等待文件系统同步

                                # 使用copy2进行复制
                                shutil.copy2(str(src_path), dst_path)

                                # 等待文件系统同步
                                time.sleep(0.5)

                                # 验证复制结果
                                if not os.path.exists(dst_path):
                                    raise Exception("目标文件不存在")

                                src_size = os.path.getsize(src_path)
                                dst_size = os.path.getsize(dst_path)

                                if dst_size == 0:
                                    raise Exception(
                                        f"复制后文件大小为0 (原始: {src_size} 字节)"
                                    )

                                if dst_size != src_size:
                                    raise Exception(
                                        f"文件大小不匹配 (原始: {src_size}, 复制后: {dst_size})"
                                    )

                                # 验证文件内容开头
                                try:
                                    with open(dst_path, "r", encoding="utf-8") as f:
                                        content_start = f.read(100)
                                        if not content_start.strip():
                                            raise Exception("复制后文件内容为空")
                                        if str(dst_path).endswith(
                                            ".extend.wat"
                                        ) and not content_start.startswith("(module"):
                                            raise Exception("extend.wat文件格式不正确")
                                except Exception as content_error:
                                    raise Exception(
                                        f"文件内容验证失败: {content_error}"
                                    )

                                print(f"  ✅ 文件复制成功: {src_size} 字节")
                                return True

                            except Exception as e:
                                print(f"  ❌ 第{attempt + 1}次复制失败: {e}")
                                if attempt < max_retries - 1:
                                    print(f"  ⏳ 等待 {retry_delay} 秒后重试...")
                                    time.sleep(retry_delay)
                                    retry_delay *= 2  # 指数退避
                                else:
                                    print(f"  ❌ 所有重试都失败了")
                                    return False
                        return False

                    # 复制extend.wat文件
                    print("正在复制extend.wat文件...")
                    if not reliable_copy_file(
                        original_extend_wat_path, extend_wat_path
                    ):
                        print(f"❌ extend.wat文件复制失败")
                        return False

                    # 复制wat文件
                    print("正在复制wat文件...")
                    if not reliable_copy_file(original_wat_path, wat_path):
                        print(f"❌ wat文件复制失败")
                        return False

                    print(f"✅ 所有文件复制成功")

                    self.extend_wat_file = str(
                        extend_wat_path
                    )  # 更新extend_wat_file路径
                    self.wat_file = str(wat_path)  # 更新wat_file路径
                    print(f"✅ 成功生成extend.wat文件: {extend_wat_path}")
                    print(f"✅ 成功生成wat文件: {wat_path}")

                    # 使用wasm_transpiler应用config.yaml中的替换规则到extend.wat文件
                    print("正在应用config.yaml中的替换规则到extend.wat文件...")
                    try:
                        wasm_transpiler_cmd = [
                            os.path.join(
                                os.path.dirname(path_config.transpiler_path),
                                "wasm_transpiler",
                            ),
                            "--config="
                            + os.path.join(
                                os.path.dirname(path_config.transpiler_path),
                                "config.yaml",
                            ),
                            "--input=" + str(extend_wat_path),
                            "--output=" + str(extend_wat_path),
                        ]

                        print(
                            f"执行wasm_transpiler命令: {' '.join(wasm_transpiler_cmd)}"
                        )

                        # 切换到wasm_transpiler目录
                        wasm_transpiler_dir = os.path.dirname(
                            path_config.transpiler_path
                        )
                        env = os.environ.copy()
                        env["LD_LIBRARY_PATH"] = (
                            f"{wasm_transpiler_dir}:{env.get('LD_LIBRARY_PATH', '')}"
                        )

                        print(f"执行wasm_transpiler命令: {' '.join(wasm_transpiler_cmd)}")
                        result = subprocess.run(
                            wasm_transpiler_cmd,
                            capture_output=True,
                            text=True,
                            timeout=30,
                            cwd=wasm_transpiler_dir,
                            env=env,
                        )

                        if result.returncode == 0:
                            print(
                                "✅ wasm_transpiler执行成功，extend.wat文件替换规则已应用"
                            )

                            # 验证wasm_transpiler执行后的文件完整性
                            print("正在验证wasm_transpiler执行后的文件完整性...")
                            try:
                                if os.path.exists(extend_wat_path):
                                    final_size = os.path.getsize(extend_wat_path)
                                    print(
                                        f"  - wasm_transpiler后的文件大小: {final_size} 字节"
                                    )

                                    if final_size == 0:
                                        print(
                                            f"⚠️ wasm_transpiler后文件为空，尝试恢复..."
                                        )
                                        # 重新复制原始文件
                                        if reliable_copy_file(
                                            original_extend_wat_path, extend_wat_path
                                        ):
                                            print(f"✅ 文件恢复成功")
                                        else:
                                            print(f"❌ 文件恢复失败")
                                            return False
                                    elif final_size < 100:
                                        print(
                                            f"⚠️ wasm_transpiler后文件过小，可能有问题"
                                        )
                                    else:
                                        print(f"✅ wasm_transpiler后文件大小正常")
                                else:
                                    print(f"❌ wasm_transpiler后文件不存在")
                                    return False
                            except Exception as e:
                                print(f"⚠️ 验证wasm_transpiler结果时出错: {e}")
                                return False
                        else:
                            print(
                                f"⚠️ wasm_transpiler执行失败，返回码: {result.returncode}"
                            )
                            if result.stderr:
                                print(f"wasm_transpiler错误: {result.stderr}")
                    except Exception as e:
                        print(f"⚠️ 执行wasm_transpiler时出错: {e}")
                        return False

                    return True
                else:
                    print(
                        f"❌ transpiler执行成功但extend.wat或wat文件未生成（等待{max_wait_time}秒后）"
                    )
                    print(
                        f"  - extend.wat文件: {original_extend_wat_path} (存在: {'是' if os.path.exists(original_extend_wat_path) else '否'})"
                    )
                    print(
                        f"  - wat文件: {original_wat_path} (存在: {'是' if os.path.exists(original_wat_path) else '否'})"
                    )
                    return False
            else:
                print(f"❌ transpiler_cmd 执行失败，返回码: {result.returncode}")
                if result.stderr:
                    print(f"transpiler错误输出: {result.stderr}")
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
        function_patterns = [
            # 有返回类型的export函数: function return_type func_name() export{
            r'function\s+(\w+)\s+(\w+)\s*\([^)]*\)\s*export\s*{([^}]+)}',
            # 无返回类型的export函数: function func_name(params) export {
            r'function\s+(\w+)\s*\([^)]*\)\s*export\s*{([^}]+)}',
            # 有返回类型的非export函数: function return_type func_name() {
            r'function\s+(\w+)\s+(\w+)\s*\([^)]*\)\s*{([^}]+)}',
            # 无返回类型的非export函数: function func_name(params) {
            r'function\s+(\w+)\s*\([^)]*\)\s*{([^}]+)}',
        ]

        for pattern in function_patterns:
            matches = re.finditer(pattern, content, re.DOTALL)
            for match in matches:
                groups = match.groups()
                is_export = 'export' in match.group(0)

                if len(groups) == 3:  # 有返回类型
                    return_type = groups[0]
                    func_name = groups[1]
                    func_content = groups[2].strip()
                elif len(groups) == 2:  # 无返回类型
                    return_type = "void"
                    func_name = groups[0]
                    func_content = groups[1].strip()
                else:
                    continue

                self.gcl_functions[func_name] = FunctionInfo(
                    name=func_name,
                    return_type=return_type,
                    export=is_export,
                    gcl_content=func_content,
                    line_number=content[:match.start()].count('\n') + 1
                )

    def parse_gcl_operations(self):
        """解析GCL文件中的操作"""
        with open(self.gcl_file, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # 检查是否为ewasm/encrypt目录，如果是则跳过数学操作符识别
        is_encrypt_dir = "ewasm/encrypt" in self.gcl_file

        # 首先解析函数参数类型
        function_types = {}
        current_function = None

        for i, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith('//'):
                continue

            # 匹配函数声明
            func_match = re.search(r"function\s+(\w+)\s*\(([^)]*)\)", line)
            if func_match:
                current_function = func_match.group(1)
                params_str = func_match.group(2)
                # 解析参数类型
                if "bigint" in params_str:
                    function_types[current_function] = "bigint"
                elif "int128" in params_str:
                    function_types[current_function] = "int128"
                elif "int256" in params_str:
                    function_types[current_function] = "int256"
                elif "int512" in params_str:
                    function_types[current_function] = "int512"
                elif "uint128" in params_str:
                    function_types[current_function] = "uint128"
                elif "uint256" in params_str:
                    function_types[current_function] = "uint256"
                elif "uint512" in params_str:
                    function_types[current_function] = "uint512"
                elif "float256" in params_str:
                    function_types[current_function] = "float256"
                elif "float512" in params_str:
                    function_types[current_function] = "float512"
                elif "float1024" in params_str:
                    function_types[current_function] = "float1024"



        # 然后解析操作
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith("//"):
                continue

            # 查找当前行所属的函数
            current_func = None
            for j in range(i - 1, 0, -1):
                if "function" in lines[j - 1]:
                    func_match = re.search(r"function\s+(\w+)", lines[j - 1])
                    if func_match:
                        current_func = func_match.group(1)
                        break

            # 获取数据类型
            data_type = (
                function_types.get(current_func, "unknown")
                if current_func
                else "unknown"
            )

            # 新增：识别加密函数调用
            if "__util.sm1_encrypt" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="sm1_encrypt",
                        line_number=i,
                        gcl_content=f"encryption operation: {line}",
                    )
                )
            elif "__util.sm1_decrypt" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="sm1_decrypt",
                        line_number=i,
                        gcl_content=f"decryption operation: {line}",
                    )
                )
            elif "__util.sm2_sign" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="sm2_sign",
                        line_number=i,
                        gcl_content=f"signature operation: {line}",
                    )
                )
            elif "__util.sm2_verify" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="sm2_verify",
                        line_number=i,
                        gcl_content=f"verification operation: {line}",
                    )
                )
            elif "__util.sm3" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="sm3_hash",
                        line_number=i,
                        gcl_content=f"hash operation: {line}",
                    )
                )
            elif "__util.sha3" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="sha3_hash",
                        line_number=i,
                        gcl_content=f"sha3 hash operation: {line}",
                    )
                )
            elif "__util.md5" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="md5_hash",
                        line_number=i,
                        gcl_content=f"md5 hash operation: {line}",
                    )
                )
            elif "__util.sm4_encrypt" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="sm4_encrypt",
                        line_number=i,
                        gcl_content=f"sm4 encryption operation: {line}",
                    )
                )
            elif "__util.sm4_decrypt" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="sm4_decrypt",
                        line_number=i,
                        gcl_content=f"sm4 decryption operation: {line}",
                    )
                )
            elif "__util.keccak256" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="keccak256_hash",
                        line_number=i,
                        gcl_content=f"keccak256 hash operation: {line}",
                    )
                )
            elif "__util.base64_decode" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="base64_decode",
                        line_number=i,
                        gcl_content=f"base64 decode operation: {line}",
                    )
                )
            # 在ewasm/encrypt目录中跳过hex_encode识别
            elif "__util.hex_encode" in line and not is_encrypt_dir:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="hex_encode",
                        line_number=i,
                        gcl_content=f"hex encode operation: {line}",
                    )
                )
            # 新增：识别事件emit语句
            elif "emit " in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="event_emit",
                        line_number=i,
                        gcl_content=f"event emission: {line}",
                    )
                )
            # 新增：识别result.record语句
            elif "result.record" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="result_record",
                        line_number=i,
                        gcl_content=f"result record operation: {line}",
                    )
                )
            # 新增：识别exception语句
            elif "exception" in line:
                self.gcl_operations.append(
                    OperationInfo(
                        operation="exception",
                        line_number=i,
                        gcl_content=f"exception operation: {line}",
                    )
                )

            # 在ewasm/encrypt目录中跳过数学操作符识别
            if is_encrypt_dir:
                continue

            # 匹配 __debug.print 中的操作
            elif "__debug.print" in line:
                # 跳过 bigint 比较操作，不进行解析
                if data_type == "bigint" and any(op in line for op in ["==", "!=", "<", ">", "<=", ">="]):
                    continue

                # 检查是否包含操作
                if "==" in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="equality",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )
                elif "!=" in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="inequality",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )
                elif "<" in line and "<=" not in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="less_than",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )
                elif ">" in line and ">=" not in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="greater_than",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )
                elif "<=" in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="less_equal",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )
                elif ">=" in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="greater_equal",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )
                elif "+" in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="addition",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )
                elif "-" in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="subtraction",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )
                elif "*" in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="multiplication",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )
                elif "/" in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="division",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )
                elif "%" in line:
                    self.gcl_operations.append(
                        OperationInfo(
                            operation="modulo",
                            line_number=i,
                            gcl_content=f"{data_type} operation: {line}",
                        )
                    )

            # 匹配直接的算术运算（如果不在 __debug.print 中）
            elif re.search(r"(\w+)\s*\+\s*(\w+)", line):  # 加法
                self.gcl_operations.append(
                    OperationInfo(
                        operation="addition",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )
            elif re.search(r"(\w+)\s*-\s*(\w+)", line):  # 减法
                self.gcl_operations.append(
                    OperationInfo(
                        operation="subtraction",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )
            elif re.search(r"(\w+)\s*\*\s*(\w+)", line):  # 乘法
                self.gcl_operations.append(
                    OperationInfo(
                        operation="multiplication",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )
            elif re.search(r"(\w+)\s*/\s*(\w+)", line):  # 除法
                self.gcl_operations.append(
                    OperationInfo(
                        operation="division",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )
            elif re.search(r"(\w+)\s*%\s*(\w+)", line):  # 取模
                self.gcl_operations.append(
                    OperationInfo(
                        operation="modulo",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )

            # 匹配直接的比较运算（如果不在 __debug.print 中）
            elif re.search(r"(\w+)\s*==\s*(\w+)", line):  # 等于
                self.gcl_operations.append(
                    OperationInfo(
                        operation="equality",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )
            elif re.search(r"(\w+)\s*!=\s*(\w+)", line):  # 不等于
                self.gcl_operations.append(
                    OperationInfo(
                        operation="inequality",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )
            elif re.search(r"(\w+)\s*<\s*(\w+)", line):  # 小于
                self.gcl_operations.append(
                    OperationInfo(
                        operation="less_than",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )
            elif re.search(r"(\w+)\s*>\s*(\w+)", line):  # 大于
                self.gcl_operations.append(
                    OperationInfo(
                        operation="greater_than",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )
            elif re.search(r"(\w+)\s*<=\s*(\w+)", line):  # 小于等于
                self.gcl_operations.append(
                    OperationInfo(
                        operation="less_equal",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )
            elif re.search(r"(\w+)\s*>=\s*(\w+)", line):  # 大于等于
                self.gcl_operations.append(
                    OperationInfo(
                        operation="greater_equal",
                        line_number=i,
                        gcl_content=f"{data_type} operation: {line}",
                    )
                )



    def parse_wat_functions(self):
        """解析WAT文件中的函数"""
        if not self.wat_file or not os.path.exists(self.wat_file):
            return

        with open(self.wat_file, "r", encoding="utf-8") as f:
            content = f.read()

        # 匹配WAT文件中的函数定义
        function_pattern = r"\(func\s+(\w+)\s*\([^)]*\)\s*\([^)]*\)\s*([^)]*)\)"
        for match in re.finditer(function_pattern, content, re.DOTALL):
            func_name = match.group(1)
            func_content = match.group(2).strip()

            self.wat_functions[func_name] = FunctionInfo(
                name=func_name,
                wat_content=func_content,
                line_number=content[: match.start()].count("\n") + 1,
            )

    def parse_wat_operations(self):
        """解析wat文件中的操作"""
        # 优先使用extend.wat文件，如果不存在或不完整，则使用wat文件
        wat_file_to_parse = None

        if self.extend_wat_file and os.path.exists(self.extend_wat_file):
            # 检查extend.wat文件是否完整（至少包含基本的WebAssembly结构）
            try:
                with open(self.extend_wat_file, 'r', encoding='utf-8') as f:
                    extend_wat_content = f.read()
                    # 保存extend.wat文件内容，避免重复读取
                    self.extend_wat_content = extend_wat_content

                    # 检查extend.wat文件是否包含密码函数
                    has_crypto_functions = any(func in extend_wat_content for func in [
                        'sm1.enc', 'sm1.dec', 'sm2.sign',
                        'sm2.verify', 'sm3.hash', 'sm4.enc', 'sm4.dec'
                    ])

                    # 为了正确显示实际的GCL函数名，优先使用wat文件
                    if self.wat_file and os.path.exists(self.wat_file):
                        wat_file_to_parse = self.wat_file
                        print(f"✅ 使用wat文件进行解析以获取实际的GCL函数名: {self.wat_file}")
                    elif len(extend_wat_content) > 1000 and '(module' in extend_wat_content and has_crypto_functions:
                        wat_file_to_parse = self.extend_wat_file
                        print(f"⚠️ wat文件不可用，使用extend.wat文件进行解析: {self.extend_wat_file}")
                    else:
                        print(f"⚠️ extend.wat文件不完整或缺少密码函数，切换到使用wat文件")
                        wat_file_to_parse = self.wat_file
            except Exception as e:
                print(f"⚠️ 读取extend.wat文件失败: {e}，切换到使用wat文件")
                wat_file_to_parse = self.wat_file
        else:
            wat_file_to_parse = self.wat_file

        if not wat_file_to_parse or not os.path.exists(wat_file_to_parse):
            print(f"❌ 没有找到可用的wat文件进行解析")
            return

        print(f"📖 解析wat文件: {wat_file_to_parse}")

        try:
            with open(wat_file_to_parse, 'r', encoding='utf-8') as f:
                wat_content = f.read()

            # 查找所有函数调用和密码函数
            function_calls = re.findall(r'call \$env\.(\w+)', wat_content)

            # 查找GCLLongInt_函数调用（用于整数运算）
            gcl_longint_calls = re.findall(r'call \$(GCLLongInt_\w+)', wat_content)

            # 查找密码函数（新格式）
            crypto_functions = re.findall(r'(sm1\.enc|sm1\.dec|sm2\.sign|sm2\.verify|sm3\.hash|sm4\.enc|sm4\.dec)', wat_content)

            # 处理标准函数调用
            for call in function_calls:
                # 查找函数调用的上下文（前后几行）
                call_pattern = rf'call \$env\.{re.escape(call)}'
                matches = re.finditer(call_pattern, wat_content)

                for match in matches:
                    # 获取函数调用前后的内容
                    start_pos = max(0, match.start() - 200)
                    end_pos = min(len(wat_content), match.end() + 200)
                    context = wat_content[start_pos:end_pos]

                    # 创建操作信息
                    operation_info = OperationInfo(
                        operation=f"call {call}",
                        line_number=wat_content[:match.start()].count('\n') + 1,
                        gcl_content="",  # 这个在wat文件中没有对应的GCL内容
                        wat_content=context.strip()
                    )
                    self.wat_operations.append(operation_info)

            # 处理GCLLongInt_函数调用（用于整数运算）
            for call in gcl_longint_calls:
                # 查找函数调用的上下文（前后几行）
                call_pattern = rf'call \${re.escape(call)}'
                matches = re.finditer(call_pattern, wat_content)

                for match in matches:
                    # 获取函数调用前后的内容
                    start_pos = max(0, match.start() - 200)
                    end_pos = min(len(wat_content), match.end() + 200)
                    context = wat_content[start_pos:end_pos]

                    # 创建操作信息，将GCLLongInt_函数映射到相应的标准指令
                    operation_info = OperationInfo(
                        operation=f"call {call}",
                        line_number=wat_content[:match.start()].count('\n') + 1,
                        gcl_content="",  # 这个在wat文件中没有对应的GCL内容
                        wat_content=context.strip()
                    )
                    self.wat_operations.append(operation_info)

            # 处理密码函数
            for crypto_func in crypto_functions:
                # 查找密码函数的上下文（前后几行）
                crypto_pattern = rf'{re.escape(crypto_func)}'
                matches = re.finditer(crypto_pattern, wat_content)

                for match in matches:
                    # 获取密码函数前后的内容
                    start_pos = max(0, match.start() - 200)
                    end_pos = min(len(wat_content), match.end() + 200)
                    context = wat_content[start_pos:end_pos]

                    # 创建操作信息
                    operation_info = OperationInfo(
                        operation=crypto_func,
                        line_number=wat_content[:match.start()].count('\n') + 1,
                        gcl_content="",  # 这个在wat文件中没有对应的GCL内容
                        wat_content=context.strip()
                    )
                    self.wat_operations.append(operation_info)

        except Exception as e:
            print(f"❌ 解析wat文件时出错: {e}")

    def check_special_operations(self):
        """检查特殊指令并找到对应的WAT代码"""
        # 特殊指令映射表：逻辑指令名 -> WAT模式列表
        special_mappings = {
            "gas.cost": ["prlrt::burn_gas_unsigned_long_long_"],
            "gas.check": ["gas.check"],
            "garbage.collect": ["garbage.collect"],
            "result.record": ["GCLReportReturnValue", "call $env.GCLResult_Record"],
            "exception": ["GCLEvent_Exception"],
            "event": ["event"]
        }

        wat_content = ""

        # 优先使用wat文件获取实际函数名
        if self.wat_file and os.path.exists(self.wat_file):
            try:
                with open(self.wat_file, 'r', encoding='utf-8') as f:
                    wat_content = f.read()
            except Exception as e:
                print(f"⚠️ 读取wat文件失败: {e}")

        # 如果wat文件没有内容，使用extend.wat文件
        if not wat_content and self.extend_wat_content:
            wat_content = self.extend_wat_content

        if not wat_content:
            print("⚠️ 没有可用的WAT内容进行特殊指令检查")
            return

        # 检查每个特殊指令
        for operation_name, wat_patterns in special_mappings.items():
            special_op = SpecialOperationInfo(operation=operation_name)

            # 检查是否在WAT中找到任何匹配的模式
            for pattern in wat_patterns:
                if pattern in wat_content:
                    special_op.found_in_wat = True
                    special_op.wat_instruction = pattern
                    break

            self.special_operations.append(special_op)

    def check_instruction_mapping(self) -> Dict[str, tuple]:
        """检查指令映射，返回(成功状态, WAT指令)的元组"""
        mapping_results = {}

        # 根据配置文件中的映射关系检查
        for gcl_op in self.gcl_operations:
            op_key = f"{gcl_op.line_number}:{gcl_op.gcl_content}"

            # bigint 比较操作现在也进行检查

            # 根据操作类型查找对应的eWASM指令
            expected_instruction = self.get_expected_instruction(gcl_op)


            if expected_instruction:
                # 检查WAT文件中是否包含预期的指令，并获取实际找到的指令名
                actual_instruction = self.find_actual_instruction_in_wat(expected_instruction)
                if actual_instruction:
                    mapping_results[op_key] = (True, actual_instruction)
                else:
                    mapping_results[op_key] = (
                        False,
                        f"未找到预期指令: {expected_instruction}",
                    )

            else:
                mapping_results[op_key] = (False, "无法确定预期指令")


        return mapping_results

    def get_operation_symbol(self, operation: str) -> str:
        """获取操作符符号"""
        symbol_map = {
            "addition": "+",
            "subtraction": "-",
            "multiplication": "*",
            "division": "/",
            "modulo": "%",
            "equality": "==",
            "inequality": "!=",
            "less_than": "<",
            "greater_than": ">",
            "less_equal": "<=",
            "greater_equal": ">=",
        }
        return symbol_map.get(operation, operation)

    def get_expected_instruction(self, gcl_op: OperationInfo) -> Optional[str]:
        """根据GCL操作获取预期的eWASM指令"""
        operation = gcl_op.operation
        gcl_content = gcl_op.gcl_content.lower()

        # 新增：加密操作指令映射
        if operation == "sm1_encrypt":
            return "sm1.enc"
        elif operation == "sm1_decrypt":
            return "sm1.dec"
        elif operation == "sm2_sign":
            return "sm2.sign"
        elif operation == "sm2_verify":
            return "sm2.verify"
        elif operation == "sm3_hash":
            return "sm3.hash"
        elif operation == "sha3_hash":
            return "call $env.GCLUtil_SHA3"
        elif operation == "md5_hash":
            return "call $env.GCLUtil_MD5"
        elif operation == "sm4_encrypt":
            return "sm4.enc"
        elif operation == "sm4_decrypt":
            return "sm4.dec"
        elif operation == "keccak256_hash":
            return "call $env.GCLUtil_Keccak256"
        elif operation == "base64_decode":
            return "call $env.GCLUtil_Base64Decode"
        elif operation == "hex_encode":
            return "call $env.GCLUtil_HexEncode"
        # 新增：事件发射操作指令映射
        elif operation == "event_emit":
            return "event"
        # 新增：result.record操作指令映射
        elif operation == "result_record":
            return "call $env.GCLResult_Record"
        # 新增：exception操作指令映射
        elif operation == "exception":
            return "call $env.GCLException_Throw"

        # 根据操作类型和数据类型确定预期指令
        if operation == "addition":
            # 检查操作数类型
            if "bigint" in gcl_content:
                return "bigint.add"  # bigint 类型使用 bigint.add
            elif "int128" in gcl_content:
                return "i128.add"
            elif "int256" in gcl_content:
                return "i256.add"
            elif "int512" in gcl_content:
                return "i512.add"
            elif "uint128" in gcl_content:
                return "i128.add"
            elif "uint256" in gcl_content:
                return "i256.add"
            elif "uint512" in gcl_content:
                return "i512.add"
            elif "float256" in gcl_content:
                return "f256.add"
            elif "float512" in gcl_content:
                return "f512.add"
            elif "float1024" in gcl_content:
                return "f1024.add"

        elif operation == "subtraction":
            if "bigint" in gcl_content:
                return "bigint.sub"  # bigint 类型使用 bigint.sub
            elif "int128" in gcl_content:
                return "i128.sub"
            elif "int256" in gcl_content:
                return "i256.sub"
            elif "int512" in gcl_content:
                return "i512.sub"
            elif "uint128" in gcl_content:
                return "i128.sub"
            elif "uint256" in gcl_content:
                return "i256.sub"
            elif "uint512" in gcl_content:
                return "i512.sub"
            elif "float256" in gcl_content:
                return "f256.sub"
            elif "float512" in gcl_content:
                return "f512.sub"
            elif "float1024" in gcl_content:
                return "f1024.sub"

        elif operation == "multiplication":
            if "bigint" in gcl_content:
                return "bigint.mul"  # bigint 类型使用 bigint.mul
            elif "int128" in gcl_content:
                return "i128.mul"
            elif "int256" in gcl_content:
                return "i256.mul"
            elif "int512" in gcl_content:
                return "i512.mul"
            elif "uint128" in gcl_content:
                return "i128.mul"
            elif "uint256" in gcl_content:
                return "i256.mul"
            elif "uint512" in gcl_content:
                return "i512.mul"
            elif "float256" in gcl_content:
                return "f256.mul"
            elif "float512" in gcl_content:
                return "f512.mul"
            elif "float1024" in gcl_content:
                return "f1024.mul"

        elif operation == "division":
            # 修复：所有整数类型都使用相同的除法指令
            if "bigint" in gcl_content:
                return "bigint.div"  # bigint 类型使用 bigint.div
            elif "int128" in gcl_content or "uint128" in gcl_content:
                return "i128.div_s"
            elif "int256" in gcl_content or "uint256" in gcl_content:
                return "i256.div_s"
            elif "int512" in gcl_content or "uint512" in gcl_content:
                return "i512.div_s"
            elif "float256" in gcl_content:
                return "f256.div"
            elif "float512" in gcl_content:
                return "f512.div"
            elif "float1024" in gcl_content:
                return "f1024.div"

        elif operation == "modulo":
            # 修复：所有整数类型都使用相同的取余指令
            if "bigint" in gcl_content:
                return "bigint.rem"  # bigint 类型使用 bigint.rem
            elif "int128" in gcl_content or "uint128" in gcl_content:
                return "i128.rem_s"
            elif "int256" in gcl_content or "uint256" in gcl_content:
                return "i256.rem_s"
            elif "int512" in gcl_content or "uint512" in gcl_content:
                return "i512.rem_s"

        # 对于所有整数类型，所有比较操作都映射到相同的指令
        elif operation in [
            "equality",
            "inequality",
            "less_than",
            "greater_than",
            "less_equal",
            "greater_equal",
        ]:
            # 对于 bigint 比较操作，映射到bigint.eq
            if "bigint" in gcl_content:
                return "bigint.eq"
            elif "int128" in gcl_content or "uint128" in gcl_content:
                return "i128.eq"
            elif "int256" in gcl_content or "uint256" in gcl_content:
                return "i256.eq"
            elif "int512" in gcl_content or "uint512" in gcl_content:
                return "i512.eq"
            elif "float256" in gcl_content:
                return "f256.eq"
            elif "float512" in gcl_content:
                return "f512.eq"
            elif "float1024" in gcl_content:
                return "f1024.eq"

        elif operation == "debug_print":
            # 对于 debug_print，我们需要分析其中的操作
            # 检查是否包含整数操作
            if any(int_type in gcl_content for int_type in ["int128", "uint128"]):
                # 尝试识别 debug_print 中的操作
                if "+" in gcl_content:
                    return "i128.add"
                elif "-" in gcl_content:
                    return "i128.sub"
                elif "*" in gcl_content:
                    return "i128.mul"
                elif "/" in gcl_content:
                    return "i128.div_s"
                elif "%" in gcl_content:
                    return "i128.rem_s"
                # 所有比较操作都映射到i128.eq
                elif any(
                    op in gcl_content for op in ["==", "!=", "<", ">", "<=", ">="]
                ):
                    return "i128.eq"
            elif any(int_type in gcl_content for int_type in ["int256", "uint256"]):
                if "+" in gcl_content:
                    return "i256.add"
                elif "-" in gcl_content:
                    return "i256.sub"
                elif "*" in gcl_content:
                    return "i256.mul"
                elif "/" in gcl_content:
                    return "i256.div_s"
                elif "%" in gcl_content:
                    return "i256.rem_s"
                elif any(
                    op in gcl_content for op in ["==", "!=", "<", ">", "<=", ">="]
                ):
                    return "i256.eq"
            elif any(int_type in gcl_content for int_type in ["int512", "uint512"]):
                if "+" in gcl_content:
                    return "i512.add"
                elif "-" in gcl_content:
                    return "i512.sub"
                elif "*" in gcl_content:
                    return "i512.mul"
                elif "/" in gcl_content:
                    return "i512.div_s"
                elif "%" in gcl_content:
                    return "i512.rem_s"
                elif any(
                    op in gcl_content for op in ["==", "!=", "<", ">", "<=", ">="]
                ):
                    return "i512.eq"
            elif "bigint" in gcl_content:
                # bigint 类型的debug_print操作处理
                if "+" in gcl_content:
                    return "bigint.add"
                elif "-" in gcl_content:
                    return "bigint.sub"
                elif "*" in gcl_content:
                    return "bigint.mul"
                elif "/" in gcl_content:
                    return "bigint.div"
                elif "%" in gcl_content:
                    return "bigint.rem"
                elif any(
                    op in gcl_content for op in ["==", "!=", "<", ">", "<=", ">="]
                ):
                    return "bigint.eq"

        return None

    def find_instruction_in_wat(self, instruction: str) -> bool:
        """在WAT文件中查找指定的指令"""
        if not self.wat_file or not os.path.exists(self.wat_file):
            return False

        with open(self.wat_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 直接查找指令
        if instruction in content:
            return True

        # 如果直接查找失败，尝试查找对应的GCL函数调用
        # 首先尝试从配置文件中的映射关系查找
        for gcl_func, wasm_inst in self.mapping_config.items():
            if wasm_inst == instruction:
                # 找到了对应的GCL函数，现在在WAT中查找这个函数调用
                if f"call $env.{gcl_func}" in content:
                    return True

        # 如果配置文件查找失败，尝试直接查找常见的GCL函数调用模式
        # 根据指令类型和文件内容推断可能的GCL函数

        # 处理 bigint 指令
        if "bigint" in instruction:
            if "add" in instruction:
                if "call $GCLBigintAdd" in content:
                    return True
            elif "sub" in instruction:
                if "call $GCLBigintSub" in content:
                    return True
            elif "mul" in instruction:
                if "call $GCLBigintMul" in content:
                    return True
            elif "div" in instruction:
                if "call $GCLBigintDiv" in content:
                    return True
            elif "rem" in instruction:
                if "call $GCLBigintMod" in content:
                    return True
            elif "eq" in instruction:
                if "call $GCLBigintCompare" in content:
                    return True

        if "i128" in instruction:
            if "add" in instruction:
                if (
                    "call $GCLLongInt_Add_128" in content
                    or "call $GCLULongInt_Add_128" in content
                ):
                    return True
            elif "sub" in instruction:
                if (
                    "call $GCLLongInt_Sub_128" in content
                    or "call $GCLULongInt_Sub_128" in content
                ):
                    return True
            elif "mul" in instruction:
                if (
                    "call $GCLLongInt_Mul_128" in content
                    or "call $GCLULongInt_Mul_128" in content
                ):
                    return True
            elif "div" in instruction:
                if (
                    "call $GCLLongInt_Div_128" in content
                    or "call $GCLULongInt_Div_128" in content
                ):
                    return True
            elif "rem" in instruction:
                if (
                    "call $GCLLongInt_Mod_128" in content
                    or "call $GCLULongInt_Mod_128" in content
                ):
                    return True
            elif "eq" in instruction:
                if (
                    "call $GCLLongInt_Compare_128" in content
                    or "call $GCLULongInt_Compare_128" in content
                ):
                    return True
        elif "i256" in instruction:
            if "add" in instruction:
                if (
                    "call $GCLLongInt_Add_256" in content
                    or "call $GCLULongInt_Add_256" in content
                ):
                    return True
            elif "sub" in instruction:
                if (
                    "call $GCLLongInt_Sub_256" in content
                    or "call $GCLULongInt_Sub_256" in content
                ):
                    return True
            elif "mul" in instruction:
                if (
                    "call $GCLLongInt_Mul_256" in content
                    or "call $GCLULongInt_Mul_256" in content
                ):
                    return True
            elif "div" in instruction:
                if (
                    "call $GCLLongInt_Div_256" in content
                    or "call $GCLULongInt_Div_256" in content
                ):
                    return True
            elif "rem" in instruction:
                if (
                    "call $GCLLongInt_Mod_256" in content
                    or "call $GCLULongInt_Mod_256" in content
                ):
                    return True
            elif "eq" in instruction:
                if (
                    "call $GCLLongInt_Compare_256" in content
                    or "call $GCLULongInt_Compare_256" in content
                ):
                    return True
        elif "i512" in instruction:
            if "add" in instruction:
                if (
                    "call $GCLLongInt_Add_512" in content
                    or "call $GCLULongInt_Add_512" in content
                ):
                    return True
            elif "sub" in instruction:
                if (
                    "call $GCLLongInt_Sub_512" in content
                    or "call $GCLULongInt_Sub_512" in content
                ):
                    return True
            elif "mul" in instruction:
                if (
                    "call $GCLLongInt_Mul_512" in content
                    or "call $GCLULongInt_Mul_512" in content
                ):
                    return True
            elif "div" in instruction:
                if (
                    "call $GCLLongInt_Div_512" in content
                    or "call $GCLULongInt_Div_512" in content
                ):
                    return True
            elif "rem" in instruction:
                if (
                    "call $GCLLongInt_Mod_512" in content
                    or "call $GCLULongInt_Mod_512" in content
                ):
                    return True
            elif "eq" in instruction:
                if (
                    "call $GCLLongInt_Compare_512" in content
                    or "call $GCLULongInt_Compare_512" in content
                ):
                    return True

        # 处理浮点类型指令
        if "f256" in instruction:
            if "add" in instruction:
                if "call $GCLFloat_Add_256" in content:
                    return True
            elif "sub" in instruction:
                if "call $GCLFloat_Sub_256" in content:
                    return True
            elif "mul" in instruction:
                if "call $GCLFloat_Mul_256" in content:
                    return True
            elif "div" in instruction:
                if "call $GCLFloat_Div_256" in content:
                    return True
            elif "eq" in instruction:
                if "call $GCLFloat_Compare_256" in content:
                    return True
        elif "f512" in instruction:
            if "add" in instruction:
                if "call $GCLFloat_Add_512" in content:
                    return True
            elif "sub" in instruction:
                if "call $GCLFloat_Sub_512" in content:
                    return True
            elif "mul" in instruction:
                if "call $GCLFloat_Mul_512" in content:
                    return True
            elif "div" in instruction:
                if "call $GCLFloat_Div_512" in content:
                    return True
            elif "eq" in instruction:
                if "call $GCLFloat_Compare_512" in content:
                    return True
        elif "f1024" in instruction:
            if "add" in instruction:
                if "call $GCLFloat_Add_1024" in content:
                    return True
            elif "sub" in instruction:
                if "call $GCLFloat_Sub_1024" in content:
                    return True
            elif "mul" in instruction:
                if "call $GCLFloat_Mul_1024" in content:
                    return True
            elif "div" in instruction:
                if "call $GCLFloat_Div_1024" in content:
                    return True
            elif "eq" in instruction:
                if "call $GCLFloat_Compare_1024" in content:
                    return True

        # 处理密码学指令
        if instruction == "sm1.enc":
            if "call $GCLUtil_SM1Enc" in content:
                return True
        elif instruction == "sm1.dec":
            if "call $GCLUtil_SM1Dec" in content:
                return True
        elif instruction == "sm2.sign":
            if "call $GCLUtil_SM2Sign" in content:
                return True
        elif instruction == "sm2.verify":
            if "call $GCLUtil_SM2Verify" in content:
                return True
        elif instruction == "sm3.hash":
            if "call $GCLUtil_SM3" in content:
                return True
        elif instruction == "sm4.enc":
            if "call $GCLUtil_SM4Enc" in content:
                return True
        elif instruction == "sm4.dec":
            if "call $GCLUtil_SM4Dec" in content:
                return True
        # 其他密码学函数
        elif instruction == "call $env.GCLUtil_SHA3":
            if "call $GCLUtil_SHA3" in content:
                return True
        elif instruction == "call $env.GCLUtil_MD5":
            if "call $GCLUtil_MD5" in content:
                return True
        elif instruction == "call $env.GCLUtil_Keccak256":
            if "call $GCLUtil_Keccak256" in content:
                return True
        elif instruction == "call $env.GCLUtil_Base64Decode":
            if "call $GCLUtil_Base64Decode" in content:
                return True
        elif instruction == "call $env.GCLUtil_HexEncode":
            if "call $GCLUtil_HexEncode" in content:
                return True

        return False

    def find_actual_instruction_in_wat(self, instruction: str) -> str:
        """在WAT文件中查找指定的指令并返回实际找到的指令名"""
        if not self.wat_file or not os.path.exists(self.wat_file):
            return ""

        with open(self.wat_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 直接查找指令
        if instruction in content:
            return instruction

        # 根据指令类型查找对应的GCL函数调用
        if "i128" in instruction:
            # 检查是UInt128还是Int128类型
            wat_filename = os.path.basename(self.wat_file) if self.wat_file else ""

            if "UInt128" in wat_filename:
                # UInt128使用GCLULongInt_*_128函数实现
                if "add" in instruction:
                    if "call $GCLULongInt_Add_128" in content:
                        return "GCLULongInt_Add_128"
                elif "sub" in instruction:
                    if "call $GCLULongInt_Sub_128" in content:
                        return "GCLULongInt_Sub_128"
                elif "mul" in instruction:
                    if "call $GCLULongInt_Mul_128" in content:
                        return "GCLULongInt_Mul_128"
                elif "div" in instruction:
                    if "call $GCLULongInt_Div_128" in content:
                        return "GCLULongInt_Div_128"
                elif "rem" in instruction:
                    if "call $GCLULongInt_Mod_128" in content:
                        return "GCLULongInt_Mod_128"
                elif "eq" in instruction:
                    if "call $GCLULongInt_Compare_128" in content:
                        return "GCLULongInt_Compare_128"
            else:
                # Int128使用GCLLongInt_*_128函数实现
                if "add" in instruction:
                    if "call $GCLLongInt_Add_128" in content:
                        return "GCLLongInt_Add_128"
                elif "sub" in instruction:
                    if "call $GCLLongInt_Sub_128" in content:
                        return "GCLLongInt_Sub_128"
                elif "mul" in instruction:
                    if "call $GCLLongInt_Mul_128" in content:
                        return "GCLLongInt_Mul_128"
                elif "div" in instruction:
                    if "call $GCLLongInt_Div_128" in content:
                        return "GCLLongInt_Div_128"
                elif "rem" in instruction:
                    if "call $GCLLongInt_Mod_128" in content:
                        return "GCLLongInt_Mod_128"
                elif "eq" in instruction:
                    if "call $GCLLongInt_Compare_128" in content:
                        return "GCLLongInt_Compare_128"
        elif "i256" in instruction:
            # 检查是UInt256还是Int256类型
            wat_filename = os.path.basename(self.wat_file) if self.wat_file else ""

            if "UInt256" in wat_filename:
                # UInt256使用GCLULongInt_*_256函数实现
                if "add" in instruction:
                    if "call $GCLULongInt_Add_256" in content:
                        return "GCLULongInt_Add_256"
                elif "sub" in instruction:
                    if "call $GCLULongInt_Sub_256" in content:
                        return "GCLULongInt_Sub_256"
                elif "mul" in instruction:
                    if "call $GCLULongInt_Mul_256" in content:
                        return "GCLULongInt_Mul_256"
                elif "div" in instruction:
                    if "call $GCLULongInt_Div_256" in content:
                        return "GCLULongInt_Div_256"
                elif "rem" in instruction:
                    if "call $GCLULongInt_Mod_256" in content:
                        return "GCLULongInt_Mod_256"
                elif "eq" in instruction:
                    if "call $GCLULongInt_Compare_256" in content:
                        return "GCLULongInt_Compare_256"
            else:
                # Int256使用GCLLongInt_*_256函数实现
                if "add" in instruction:
                    if "call $GCLLongInt_Add_256" in content:
                        return "GCLLongInt_Add_256"
                elif "sub" in instruction:
                    if "call $GCLLongInt_Sub_256" in content:
                        return "GCLLongInt_Sub_256"
                elif "mul" in instruction:
                    if "call $GCLLongInt_Mul_256" in content:
                        return "GCLLongInt_Mul_256"
                elif "div" in instruction:
                    if "call $GCLLongInt_Div_256" in content:
                        return "GCLLongInt_Div_256"
                elif "rem" in instruction:
                    if "call $GCLLongInt_Mod_256" in content:
                        return "GCLLongInt_Mod_256"
                elif "eq" in instruction:
                    if "call $GCLLongInt_Compare_256" in content:
                        return "GCLLongInt_Compare_256"
        elif "i512" in instruction:
            # 检查是UInt512还是Int512类型
            wat_filename = os.path.basename(self.wat_file) if self.wat_file else ""

            if "UInt512" in wat_filename:
                # UInt512使用GCLULongInt_*_512函数实现
                if "add" in instruction:
                    if "call $GCLULongInt_Add_512" in content:
                        return "GCLULongInt_Add_512"
                elif "sub" in instruction:
                    if "call $GCLULongInt_Sub_512" in content:
                        return "GCLULongInt_Sub_512"
                elif "mul" in instruction:
                    if "call $GCLULongInt_Mul_512" in content:
                        return "GCLULongInt_Mul_512"
                elif "div" in instruction:
                    if "call $GCLULongInt_Div_512" in content:
                        return "GCLULongInt_Div_512"
                elif "rem" in instruction:
                    if "call $GCLULongInt_Mod_512" in content:
                        return "GCLULongInt_Mod_512"
                elif "eq" in instruction:
                    if "call $GCLULongInt_Compare_512" in content:
                        return "GCLULongInt_Compare_512"
            else:
                # Int512使用GCLLongInt_*_512函数实现
                if "add" in instruction:
                    if "call $GCLLongInt_Add_512" in content:
                        return "GCLLongInt_Add_512"
                elif "sub" in instruction:
                    if "call $GCLLongInt_Sub_512" in content:
                        return "GCLLongInt_Sub_512"
                elif "mul" in instruction:
                    if "call $GCLLongInt_Mul_512" in content:
                        return "GCLLongInt_Mul_512"
                elif "div" in instruction:
                    if "call $GCLLongInt_Div_512" in content:
                        return "GCLLongInt_Div_512"
                elif "rem" in instruction:
                    if "call $GCLLongInt_Mod_512" in content:
                        return "GCLLongInt_Mod_512"
                elif "eq" in instruction:
                    if "call $GCLLongInt_Compare_512" in content:
                        return "GCLLongInt_Compare_512"

        # 处理浮点类型指令
        if "f256" in instruction:
            wat_filename = os.path.basename(self.wat_file) if self.wat_file else ""
            if "Float256" in wat_filename:
                # Float256使用GCLFloat_*_256函数实现
                if "add" in instruction:
                    if "call $GCLFloat_Add_256" in content:
                        return "GCLFloat_Add_256"
                elif "sub" in instruction:
                    if "call $GCLFloat_Sub_256" in content:
                        return "GCLFloat_Sub_256"
                elif "mul" in instruction:
                    if "call $GCLFloat_Mul_256" in content:
                        return "GCLFloat_Mul_256"
                elif "div" in instruction:
                    if "call $GCLFloat_Div_256" in content:
                        return "GCLFloat_Div_256"
                elif "eq" in instruction:
                    if "call $GCLFloat_Compare_256" in content:
                        return "GCLFloat_Compare_256"
        elif "f512" in instruction:
            wat_filename = os.path.basename(self.wat_file) if self.wat_file else ""
            if "Float512" in wat_filename:
                # Float512使用GCLFloat_*_512函数实现
                if "add" in instruction:
                    if "call $GCLFloat_Add_512" in content:
                        return "GCLFloat_Add_512"
                elif "sub" in instruction:
                    if "call $GCLFloat_Sub_512" in content:
                        return "GCLFloat_Sub_512"
                elif "mul" in instruction:
                    if "call $GCLFloat_Mul_512" in content:
                        return "GCLFloat_Mul_512"
                elif "div" in instruction:
                    if "call $GCLFloat_Div_512" in content:
                        return "GCLFloat_Div_512"
                elif "eq" in instruction:
                    if "call $GCLFloat_Compare_512" in content:
                        return "GCLFloat_Compare_512"
        elif "f1024" in instruction:
            wat_filename = os.path.basename(self.wat_file) if self.wat_file else ""
            if "Float1024" in wat_filename:
                # Float1024使用GCLFloat_*_1024函数实现
                if "add" in instruction:
                    if "call $GCLFloat_Add_1024" in content:
                        return "GCLFloat_Add_1024"
                elif "sub" in instruction:
                    if "call $GCLFloat_Sub_1024" in content:
                        return "GCLFloat_Sub_1024"
                elif "mul" in instruction:
                    if "call $GCLFloat_Mul_1024" in content:
                        return "GCLFloat_Mul_1024"
                elif "div" in instruction:
                    if "call $GCLFloat_Div_1024" in content:
                        return "GCLFloat_Div_1024"
                elif "eq" in instruction:
                    if "call $GCLFloat_Compare_1024" in content:
                        return "GCLFloat_Compare_1024"

        # 处理密码学指令
        if instruction == "sm1.enc":
            if "call $GCLUtil_SM1Enc" in content:
                return "GCLUtil_SM1Enc"
        elif instruction == "sm1.dec":
            if "call $GCLUtil_SM1Dec" in content:
                return "GCLUtil_SM1Dec"
        elif instruction == "sm2.sign":
            if "call $GCLUtil_SM2Sign" in content:
                return "GCLUtil_SM2Sign"
        elif instruction == "sm2.verify":
            if "call $GCLUtil_SM2Verify" in content:
                return "GCLUtil_SM2Verify"
        elif instruction == "sm3.hash":
            if "call $GCLUtil_SM3" in content:
                return "GCLUtil_SM3"
        elif instruction == "sm4.enc":
            if "call $GCLUtil_SM4Enc" in content:
                return "GCLUtil_SM4Enc"
        elif instruction == "sm4.dec":
            if "call $GCLUtil_SM4Dec" in content:
                return "GCLUtil_SM4Dec"
        # 其他密码学函数
        elif instruction == "call $env.GCLUtil_SHA3":
            if "call $GCLUtil_SHA3" in content:
                return "GCLUtil_SHA3"
        elif instruction == "call $env.GCLUtil_MD5":
            if "call $GCLUtil_MD5" in content:
                return "GCLUtil_MD5"
        elif instruction == "call $env.GCLUtil_Keccak256":
            if "call $GCLUtil_Keccak256" in content:
                return "GCLUtil_Keccak256"
        elif instruction == "call $env.GCLUtil_Base64Decode":
            if "call $GCLUtil_Base64Decode" in content:
                return "GCLUtil_Base64Decode"
        elif instruction == "call $env.GCLUtil_HexEncode":
            if "call $GCLUtil_HexEncode" in content:
                return "GCLUtil_HexEncode"

        # 处理bigint类型指令
        if "bigint" in instruction:
            wat_filename = os.path.basename(self.wat_file) if self.wat_file else ""
            if "Bigint" in wat_filename or "bigint" in wat_filename.lower():
                # Bigint使用GCLBigint*函数实现
                if "add" in instruction:
                    if "call $GCLBigintAdd" in content:
                        return "GCLBigintAdd"
                elif "sub" in instruction:
                    if "call $GCLBigintSub" in content:
                        return "GCLBigintSub"
                elif "mul" in instruction:
                    if "call $GCLBigintMul" in content:
                        return "GCLBigintMul"
                elif "div" in instruction:
                    if "call $GCLBigintDiv" in content:
                        return "GCLBigintDiv"
                elif "rem" in instruction:
                    if "call $GCLBigintMod" in content:
                        return "GCLBigintMod"
                elif "eq" in instruction:
                    if "call $GCLBigintCompare" in content:
                        return "GCLBigintCompare"

        return ""

    def parse_gcl_data_structures(self):
        """解析GCL文件中的数据结构"""
        with open(self.gcl_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 匹配结构体定义
        struct_pattern = r'struct\s+(\w+)\s*{([^}]+)}'
        for match in re.finditer(struct_pattern, content, re.DOTALL):
            struct_name = match.group(1)
            members_content = match.group(2).strip()

            # 解析成员
            members = []
            member_lines = members_content.split('\n')
            for line in member_lines:
                line = line.strip()
                if line and not line.startswith('//'):
                    # 匹配成员定义: type name;
                    member_match = re.match(r'(\w+)\s+(\w+)\s*;', line)
                    if member_match:
                        member_type = member_match.group(1)
                        member_name = member_match.group(2)
                        members.append(f"{member_type} {member_name}")

            self.gcl_data_structures.append(DataStructureInfo(
                type_name="struct",
                struct_name=struct_name,
                members=members,
                line_number=content[:match.start()].count('\n') + 1,
                gcl_content=match.group(0)
            ))

        # 匹配枚举定义
        enum_pattern = r'enum\s+(\w+)\s*{([^}]+)}'
        for match in re.finditer(enum_pattern, content, re.DOTALL):
            enum_name = match.group(1)
            values_content = match.group(2).strip()

            # 解析枚举值
            values = []
            value_lines = values_content.split('\n')
            for line in value_lines:
                line = line.strip()
                if line and not line.startswith('//'):
                    # 匹配枚举值: value,
                    value_match = re.match(r'(\w+)\s*,?', line)
                    if value_match:
                        values.append(value_match.group(1))

            self.gcl_data_structures.append(DataStructureInfo(
                type_name="enum",
                enum_name=enum_name,
                members=values,
                line_number=content[:match.start()].count('\n') + 1,
                gcl_content=match.group(0)
            ))


    def check_type_mapping(self) -> Dict[str, tuple]:
        """检查类型映射"""
        type_mapping_results = {}

        # 检查GCL类型是否在WAT中有对应的表示
        for data_struct in self.gcl_data_structures:
            struct_key = f"{data_struct.line_number}:{data_struct.gcl_content[:50]}..."

            if data_struct.type_name == "struct":
                # 检查结构体是否在WAT中有对应的类型定义
                found_in_wat = self.find_type_in_wat(data_struct.struct_name)
                if found_in_wat:
                    type_mapping_results[struct_key] = (True, f"找到类型定义: {data_struct.struct_name}")
                else:
                    type_mapping_results[struct_key] = (False, f"未找到类型定义: {data_struct.struct_name}")

            elif data_struct.type_name == "enum":
                # 检查枚举是否在WAT中有对应的常量定义
                found_in_wat = self.find_enum_in_wat(data_struct.enum_name)
                if found_in_wat:
                    type_mapping_results[struct_key] = (True, f"找到枚举定义: {data_struct.enum_name}")
                else:
                    type_mapping_results[struct_key] = (False, f"未找到枚举定义: {data_struct.enum_name}")

        return type_mapping_results

    def find_type_in_wat(self, type_name: str) -> bool:
        """在WAT文件中查找类型定义"""
        if not self.wat_file or not os.path.exists(self.wat_file):
            return False

        with open(self.wat_file, 'r', encoding='utf-8') as f:
            content = f.read()
            # 查找类型定义，如 (type $TypeName ...)
            type_pattern = rf'\(type\s+\${type_name}'
            return bool(re.search(type_pattern, content))

    def find_enum_in_wat(self, enum_name: str) -> bool:
        """在WAT文件中查找枚举定义"""
        if not self.wat_file or not os.path.exists(self.wat_file):
            return False

        with open(self.wat_file, 'r', encoding='utf-8') as f:
            content = f.read()
            # 查找常量定义，如 (global $EnumName ...)
            const_pattern = rf'\(global\s+\${enum_name}'
            return bool(re.search(const_pattern, content))

    def generate_report(self) -> str:
        """生成检查报告"""
        report_lines = []
        report_lines.append("# GCL to eWASM 指令映射检查报告")
        report_lines.append("")
        report_lines.append(f"**GCL文件:** `{self.gcl_file}`")
        report_lines.append(
            f"**extend.wat文件:** `{self.extend_wat_file if self.extend_wat_file else '未找到'}`"
        )
        report_lines.append(
            f"**wat文件:** `{self.wat_file if self.wat_file else '未找到'}`"
        )
        report_lines.append(f"**检查时间:** {self.get_current_time()}")
        report_lines.append("")
        report_lines.append("---")
        report_lines.append("")

        # 函数映射检查
        report_lines.append("## 1. 函数映射检查")
        report_lines.append("")
        if self.gcl_functions:
            report_lines.append("| 函数名 | 返回类型 | 导出状态 | 映射状态 |")
            report_lines.append("|--------|----------|----------|----------|")
            for func_name, gcl_func in self.gcl_functions.items():
                if func_name in self.wat_functions:
                    status = "✅ 成功"
                else:
                    status = "❌ 失败"
                export_status = "是" if gcl_func.export else "否"
                report_lines.append(
                    f"| {func_name} | {gcl_func.return_type} | {export_status} | {status} |"
                )
        else:
            report_lines.append("*未发现函数定义*")
        report_lines.append("")

        # 操作指令映射检查 - 对于 other 目录跳过
        if "/other/" not in self.gcl_file:
            report_lines.append("## 2. 操作指令映射检查")
            report_lines.append("")
            mapping_results = self.check_instruction_mapping()
            success_count = 0
            total_count = len(mapping_results)

            if mapping_results:
                report_lines.append("| 行号 | GCL操作 | 映射状态 | 详细信息 |")
                report_lines.append("|------|----------|----------|----------|")
                for op_key, (success, message) in mapping_results.items():
                    line_num, gcl_content = op_key.split(":", 1)
                    if success:
                        status = "✅ 成功"
                        success_count += 1
                    else:
                        status = "❌ 失败"
                    # 截断过长的GCL内容
                    gcl_display = (
                        gcl_content[:50] + "..." if len(gcl_content) > 50 else gcl_content
                    )
                    report_lines.append(
                        f"| {line_num} | `{gcl_display}` | {status} | {message} |"
                    )
            else:
                report_lines.append("*未发现操作指令*")

            if total_count > 0:
                success_rate = success_count / total_count * 100
                report_lines.append("")
                report_lines.append(
                    f"**指令映射成功率:** {success_count}/{total_count} ({success_rate:.1f}%)"
                )
            report_lines.append("")

        # 类型映射检查
        report_lines.append("## 3. 类型映射检查")
        report_lines.append("")
        type_results = self.check_type_mapping()
        type_success_count = 0
        type_total_count = len(type_results)

        if type_results:
            report_lines.append("| 行号 | 类型定义 | 映射状态 | 详细信息 |")
            report_lines.append("|------|----------|----------|----------|")
            for type_key, (success, message) in type_results.items():
                line_num, type_content = type_key.split(":", 1)
                if success:
                    status = "✅ 成功"
                    type_success_count += 1
                else:
                    status = "❌ 失败"
                # 截断过长的类型内容
                type_display = (
                    type_content[:50] + "..."
                    if len(type_content) > 50
                    else type_content
                )
                report_lines.append(
                    f"| {line_num} | `{type_display}` | {status} | {message} |"
                )
        else:
            report_lines.append("*未发现类型定义*")

        if type_total_count > 0:
            type_success_rate = type_success_count / type_total_count * 100
            report_lines.append("")
            report_lines.append(
                f"**类型映射成功率:** {type_success_count}/{type_total_count} ({type_success_rate:.1f}%)"
            )
        report_lines.append("")

        # 特殊指令检查
        report_lines.append("## 4. 特殊指令映射检查")
        report_lines.append("")

        # 过滤出已找到的特殊指令
        found_special_ops = [op for op in self.special_operations if op.found_in_wat]
        
        if found_special_ops:
            report_lines.append("| WAT实现 | 状态 |")
            report_lines.append("|---------|------|")
            
            for special_op in found_special_ops:
                status = "✅ 成功" if special_op.found_in_wat else "❌ 失败"
                wat_display = special_op.wat_instruction if special_op.wat_instruction else "未找到"
                report_lines.append(f"| `{wat_display}` | {status} |")
        else:
            report_lines.append("*未找到特殊指令*")

        report_lines.append("")

        # 总体统计
        report_lines.append("## 5. 总体统计")
        report_lines.append("")
        # 为 other 目录设置默认值
        if "/other/" in self.gcl_file:
            success_count = 0
            total_count = 0
        total_success = success_count + type_success_count
        total_checks = total_count + type_total_count

        if total_checks > 0:
            overall_success_rate = total_success / total_checks * 100

            # 创建统计表格
            report_lines.append("| 检查项目 | 成功数量 | 总数量 | 成功率 |")
            report_lines.append("|----------|----------|--------|--------|")
            report_lines.append(
                f"| 操作指令 | {success_count} | {total_count} | {success_count / total_count * 100:.1f}% |"
                if total_count > 0
                else f"| 操作指令 | {success_count} | {total_count} | N/A |"
            )
            report_lines.append(
                f"| 类型定义 | {type_success_count} | {type_total_count} | {type_success_count / type_total_count * 100:.1f}% |"
                if type_total_count > 0
                else f"| 类型定义 | {type_success_count} | {type_total_count} | N/A |"
            )
            report_lines.append(
                f"| **总计** | **{total_success}** | **{total_checks}** | **{overall_success_rate:.1f}%** |"
            )
            report_lines.append("")

            # 质量评估
            if overall_success_rate >= 90:
                quality = "🎉 **优秀**"
            elif overall_success_rate >= 80:
                quality = "👍 **良好**"
            elif overall_success_rate >= 70:
                quality = "⚠️ **一般**"
            else:
                quality = "❌ **需要改进**"

            report_lines.append(f"**映射质量评估:** {quality}")
        else:
            report_lines.append("*没有可检查的项目*")

        report_lines.append("")
        report_lines.append("---")
        report_lines.append("*报告生成时间: " + self.get_current_time() + "*")

        return "\n".join(report_lines)

    def get_current_time(self) -> str:
        """获取当前时间字符串"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def run_check(self) -> bool:
        """运行完整的检查流程"""
        print(f"开始检查GCL文件: {self.gcl_file}")

        # 1. 生成WAT文件
        if not self.generate_wat_file():
            print("❌ 无法生成extend.wat或wat文件，检查终止")
            return False

        # 2. 解析GCL文件
        print("解析GCL文件...")
        self.parse_gcl_functions()
        self.parse_gcl_operations()
        self.parse_gcl_data_structures()

        # 3. 解析extend.wat文件
        print("解析extend.wat文件...")
        self.parse_wat_functions()
        self.parse_wat_operations()

        # 4. 检查特殊指令
        print("检查特殊指令...")
        self.check_special_operations()

        # 5. 解析wat文件（如果存在）
        if self.wat_file and os.path.exists(self.wat_file):
            print("解析wat文件...")
            # 这里可以添加解析wat文件的逻辑
            # 目前先使用extend.wat文件的结果
        else:
            print("⚠️ wat文件不存在，仅使用extend.wat文件")

        # 5. 保存报告
        print("生成检查报告...")
        report_file = self.save_report()

        print(f"详细报告已保存到: {report_file}")

        return True

    def save_report(self):
        """保存报告到文件"""
        # 获取GCL文件名（不包含路径和扩展名）
        gcl_path = Path(self.gcl_file)
        gcl_name = gcl_path.name.replace(".gcl", "")  # 直接使用文件名，不包含扩展名

        # 获取GCL文件的相对路径，用于创建对应的报告目录结构
        # 例如：data/chain_simulator/ewasm/int/Int128.gcl -> int
        gcl_relative_path = gcl_path.parent
        # 提取最后一个目录名作为报告子目录
        report_subdir = gcl_relative_path.name

        # 获取脚本所在目录的reports文件夹
        script_dir = Path(__file__).parent

        # 创建 reports/ewasm_map/{report_subdir}/ 目录
        report_dir = script_dir / "reports" / "ewasm_map" / report_subdir
        os.makedirs(report_dir, exist_ok=True)

        # 保存到对应的目录下
        report_file = report_dir / f"{gcl_name}_mapping_report.md"

        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(f"# GCL to eWASM 指令映射检查报告\n\n")
            f.write(f"**GCL文件:** `{self.gcl_file}`\n")
            f.write(
                f"**extend.wat文件:** `{self.extend_wat_file if self.extend_wat_file else '未找到'}`\n"
            )
            f.write(f"**wat文件:** `{self.wat_file if self.wat_file else '未找到'}`\n")
            f.write(f"**检查时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("---\n\n")

            # 操作指令映射检查 - 对于 other 目录跳过
            if "/other/" not in self.gcl_file:
                f.write("## 操作指令映射检查\n\n")
                f.write("| 行号 | 操作符 | 映射指令 | 映射状态 |\n")
                f.write("|------|---------|-----------|----------|\n")

                success_count = 0
                total_count = len(self.gcl_operations)

                for op in self.gcl_operations:
                    expected_instruction = self.get_expected_instruction(op)
                    if expected_instruction:
                        # 使用find_actual_instruction_in_wat方法获取实际找到的指令名
                        actual_instruction = self.find_actual_instruction_in_wat(expected_instruction)
                        if actual_instruction:
                            display_instruction = actual_instruction
                            status = "✅ 成功"
                            success_count += 1
                        else:
                            display_instruction = expected_instruction
                            status = "❌ 失败"
                    else:
                        display_instruction = "无法确定"
                        status = "❌ 失败"

                    # 提取操作符
                    operation_symbol = self.get_operation_symbol(op.operation)

                    f.write(
                        f"| {op.line_number} | {operation_symbol} | {display_instruction} | {status} |\n"
                    )

                success_rate = (
                    f"{success_count / total_count * 100:.1f}%"
                    if total_count > 0
                    else "0.0%"
                )
                f.write(
                    f"\n**指令映射成功率:** {success_count}/{total_count} ({success_rate})\n\n"
                )

            # 特殊指令映射检查
            f.write("## 特殊指令映射检查\n\n")

            # 过滤出已找到的特殊指令
            found_special_ops = [op for op in self.special_operations if op.found_in_wat]
            
            if found_special_ops:
                f.write("| WAT实现 | 状态 |\n")
                f.write("|---------|------|\n")
                
                for special_op in found_special_ops:
                    status = "✅ 成功" if special_op.found_in_wat else "❌ 失败"
                    wat_display = special_op.wat_instruction if special_op.wat_instruction else "未找到"
                    f.write(f"| `{wat_display}` | {status} |\n")
            else:
                f.write("*未找到特殊指令*\n")
            f.write("\n")

            # 总体统计
            f.write("## 总体统计\n\n")
            f.write("| 检查项目 | 成功数量 | 总数量 | 成功率 |\n")
            f.write("|----------|----------|--------|--------|\n")
            # 为 other 目录设置默认值
            if "/other/" in self.gcl_file:
                success_count = 0
                total_count = 0
            success_rate_display = (
                f"{success_count / total_count * 100:.1f}%"
                if total_count > 0
                else "N/A"
            )
            f.write(
                f"| 操作指令 | {success_count} | {total_count} | {success_rate_display} |\n"
            )

            if total_count == 0:
                quality = "✅ **跳过操作指令检查**"
            elif success_count == total_count:
                quality = "🎉 **优秀**"
            elif success_count >= total_count * 0.8:
                quality = "✅ **良好**"
            elif success_count >= total_count * 0.6:
                quality = "⚠️ **一般**"
            else:
                quality = "❌ **需要改进**"

            f.write(f"\n**映射质量评估:** {quality}\n\n")
            f.write("---\n")
            f.write(f"*报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*\n")

        print(f"详细报告已保存到: {report_file}")
        return report_file


def find_gcl_files(base_dir: str) -> List[str]:
    """查找指定目录下的所有GCL文件，忽略_err.gcl结尾的文件"""
    gcl_files = []
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith('.gcl') and not file.endswith('_err.gcl'):
                gcl_files.append(os.path.join(root, file))
    return sorted(gcl_files)


def check_gcl_files(gcl_files: List[str], output_dir: str = "yanshou/reports"):
    """批量检查GCL文件列表"""
    if not gcl_files:
        print("错误: 未找到有效的GCL文件")
        return

    print(f"开始批量检查 {len(gcl_files)} 个GCL文件...")

    # 计算所有文件的公共父目录
    common_dir = os.path.commonpath([os.path.dirname(f) for f in gcl_files])

    # 打印找到的GCL文件列表
    print(f"\n{common_dir}/目录下有 {len(gcl_files)} 个 GCL合约文件。")
    for gcl_file in gcl_files:
        print(f"  - {os.path.basename(gcl_file)}")
    print()

    # 创建汇总报告
    summary_lines = []
    summary_lines.append("# GCL to eWASM 批量检查汇总报告")
    summary_lines.append("")
    summary_lines.append(
        f"**检查时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    summary_lines.append(f"**文件总数:** {len(gcl_files)}")
    summary_lines.append("")
    summary_lines.append("---")
    summary_lines.append("")

    success_count = 0
    failed_count = 0
    file_results = []

    for i, gcl_file in enumerate(gcl_files, 1):
        print(f"\n[{i}/{len(gcl_files)}] 检查文件: {gcl_file}")

        try:
            checker = GCLEWASMMappingChecker(gcl_file)
            if checker.run_check():
                success_count += 1
                status = "✅ 成功"
                file_results.append((gcl_file, status, ""))
            else:
                failed_count += 1
                status = "❌ 失败"
                file_results.append((gcl_file, status, ""))
        except Exception as e:
            failed_count += 1
            status = "❌ 出错"
            file_results.append((gcl_file, status, str(e)))
            print(f"检查文件 {gcl_file} 时出错: {e}")

    # 生成汇总报告
    summary_lines.append("## 检查结果汇总")
    summary_lines.append("")

    # 创建文件检查结果表格
    summary_lines.append("| 序号 | 文件路径 | 检查状态 | 错误信息 |")
    summary_lines.append("|------|----------|----------|----------|")
    for i, (file_path, status, error_msg) in enumerate(file_results, 1):
        # 截断过长的文件路径
        display_path = file_path[:60] + "..." if len(file_path) > 60 else file_path
        error_display = (
            error_msg[:50] + "..."
            if len(error_msg) > 50
            else error_msg
            if error_msg
            else "-"
        )
        summary_lines.append(f"| {i} | `{display_path}` | {status} | {error_display} |")

    summary_lines.append("")
    summary_lines.append("## 统计信息")
    summary_lines.append("")
    summary_lines.append("| 项目 | 数量 |")
    summary_lines.append("|------|------|")
    summary_lines.append(f"| 成功 | {success_count} |")
    summary_lines.append(f"| 失败 | {failed_count} |")
    summary_lines.append(f"| 总计 | {success_count + failed_count} |")

    if success_count + failed_count > 0:
        success_rate = success_count / (success_count + failed_count) * 100
        summary_lines.append("")
        summary_lines.append(
            f"**总体成功率:** {success_count}/{success_count + failed_count} ({success_rate:.1f}%)"
        )

        # 质量评估
        if success_rate >= 90:
            quality = "🎉 **优秀**"
        elif success_rate >= 80:
            quality = "👍 **良好**"
        elif success_rate >= 70:
            quality = "⚠️ **一般**"
        else:
            quality = "❌ **需要改进**"

        summary_lines.append(f"**检查质量评估:** {quality}")

    summary_lines.append("")
    summary_lines.append("---")
    summary_lines.append(
        "*报告生成时间: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "*"
    )

    summary_report = "\n".join(summary_lines)
    print("\n" + summary_report)

    # 保存汇总报告
    summary_file = Path("yanshou/reports") / "ewasm_map" / "batch_check_summary.md"
    os.makedirs(summary_file.parent, exist_ok=True)
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write(summary_report)

    print(f"\n汇总报告已保存到: {summary_file}")

    # 打印生成的文件总结
    print("\n" + "=" * 60)
    print("📁 生成文件总结")
    print("=" * 60)

        # 查找生成的 .wat 文件和报告文件
    wat_files = []
    report_files = []

    # 根据实际检查的GCL文件，只统计对应的目录下的文件
    script_dir = Path(__file__).parent
    wat_dir = script_dir / "wat_files"

    # 获取所有检查过的GCL文件对应的目录名
    checked_dirs = set()
    for gcl_file in gcl_files:
        gcl_path = Path(gcl_file)
        # 获取相对于ewasm目录的路径
        if "ewasm" in str(gcl_path):
            # 从ewasm开始截取路径
            ewasm_index = str(gcl_path).find("ewasm")
            relative_path = str(gcl_path)[ewasm_index + 6:]  # 跳过"ewasm/"
            dir_name = Path(relative_path).parent.name
            if dir_name:
                checked_dirs.add(dir_name)

    # 只检查对应目录下的 .wat 文件
    if wat_dir.exists():
        for root, dirs, files in os.walk(wat_dir):
            # 检查当前目录是否在检查过的目录列表中
            current_dir = Path(root).name
            if current_dir in checked_dirs or current_dir == "wat_files":
                for file in files:
                    if file.endswith('.wat'):
                        wat_files.append(os.path.join(root, file))

    # 只检查 ewasm_map 目录下对应子目录的报告文件
    ewasm_map_dir = script_dir / "reports" / "ewasm_map"
    if ewasm_map_dir.exists():
        for root, dirs, files in os.walk(ewasm_map_dir):
            # 检查当前目录是否在检查过的目录列表中
            current_dir = Path(root).name
            if current_dir in checked_dirs or current_dir == "ewasm_map":
                for file in files:
                    if file.endswith('.md'):
                        report_files.append(os.path.join(root, file))

    # 打印 .wat 文件
    if wat_files:
        print(f"\n🔧 生成的 .wat 文件 ({len(wat_files)}个):")
        for wat_file in sorted(wat_files):
            # 只显示文件名，不显示完整路径
            file_name = os.path.basename(wat_file)
            print(f"   📁 {file_name}")
    else:
        print("\n🔧 生成的 .wat 文件: 无")

    # 打印报告文件
    if report_files:
        print(f"\n📄 生成的报告文件 ({len(report_files)}个):")
        for report_file in sorted(report_files):
            # 只显示文件名，不显示完整路径
            file_name = os.path.basename(report_file)
            print(f"   📋 {file_name}")
    else:
        print("\n📄 生成的报告文件: 无")

    print("\n" + "=" * 60)


def show_help():
    """显示帮助信息"""
    print("GCL to eWASM 映射检查器")
    print("=" * 40)
    print("用法:")
    print("  python3 gcl_ewasm_mapping_checker.py <参数...>")
    print()
    print("程序会自动判断参数类型:")
    print("  • 单个文件: 检查指定的 .gcl 文件")
    print("  • 目录: 批量检查目录下所有 .gcl 文件")
    print("  • 多个文件/目录: 批量检查所有指定的文件和目录")
    print()
    print("示例:")
    print("  python3 gcl_ewasm_mapping_checker.py test.gcl                    # 单个文件")
    print("  python3 gcl_ewasm_mapping_checker.py test1.gcl test2.gcl         # 多个文件")
    print("  python3 gcl_ewasm_mapping_checker.py data_types/                 # 目录")
    print("  python3 gcl_ewasm_mapping_checker.py test.gcl data_types/        # 文件+目录")


def batch_check_gcl_files(ewasm_dir: str = "data/chain_simulator/ewasm"):
    """批量检查ewasm目录下的所有GCL文件"""
    if not os.path.exists(ewasm_dir):
        print(f"错误: 目录不存在: {ewasm_dir}")
        return

    # 查找所有GCL文件
    gcl_files = glob.glob(os.path.join(ewasm_dir, "**/*.gcl"), recursive=True)

    if not gcl_files:
        print(f"在目录 {ewasm_dir} 中未找到GCL文件")
        return



    # 创建汇总报告
    summary_lines = []
    summary_lines.append("# GCL to eWASM 批量检查汇总报告")
    summary_lines.append("")
    summary_lines.append(
        f"**检查时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    summary_lines.append(f"**检查目录:** `{ewasm_dir}`")
    summary_lines.append(f"**文件总数:** {len(gcl_files)}")
    summary_lines.append("")
    summary_lines.append("---")
    summary_lines.append("")

    success_count = 0
    failed_count = 0
    file_results = []

    for i, gcl_file in enumerate(gcl_files, 1):
        print(f"\n[{i}/{len(gcl_files)}] 检查文件: {gcl_file}")

        try:
            checker = GCLEWASMMappingChecker(gcl_file)
            if checker.run_check():
                success_count += 1
                status = "✅ 成功"
                file_results.append((gcl_file, status, ""))
            else:
                failed_count += 1
                status = "❌ 失败"
                file_results.append((gcl_file, status, ""))
        except Exception as e:
            failed_count += 1
            status = "❌ 出错"
            file_results.append((gcl_file, status, str(e)))
            print(f"检查文件 {gcl_file} 时出错: {e}")

    # 生成汇总报告
    summary_lines.append("## 检查结果汇总")
    summary_lines.append("")

    # 创建文件检查结果表格
    summary_lines.append("| 序号 | 文件路径 | 检查状态 | 错误信息 |")
    summary_lines.append("|------|----------|----------|----------|")
    for i, (file_path, status, error_msg) in enumerate(file_results, 1):
        # 截断过长的文件路径
        display_path = file_path[:60] + "..." if len(file_path) > 60 else file_path
        error_display = (
            error_msg[:50] + "..."
            if len(error_msg) > 50
            else error_msg
            if error_msg
            else "-"
        )
        summary_lines.append(f"| {i} | `{display_path}` | {status} | {error_display} |")

    summary_lines.append("")
    summary_lines.append("## 统计信息")
    summary_lines.append("")
    summary_lines.append("| 项目 | 数量 |")
    summary_lines.append("|------|------|")
    summary_lines.append(f"| 成功 | {success_count} |")
    summary_lines.append(f"| 失败 | {failed_count} |")
    summary_lines.append(f"| 总计 | {success_count + failed_count} |")

    if success_count + failed_count > 0:
        success_rate = success_count / (success_count + failed_count) * 100
        summary_lines.append("")
        summary_lines.append(
            f"**总体成功率:** {success_count}/{success_count + failed_count} ({success_rate:.1f}%)"
        )

        # 质量评估
        if success_rate >= 90:
            quality = "🎉 **优秀**"
        elif success_rate >= 80:
            quality = "👍 **良好**"
        elif success_rate >= 70:
            quality = "⚠️ **一般**"
        else:
            quality = "❌ **需要改进**"

        summary_lines.append(f"**检查质量评估:** {quality}")

    summary_lines.append("")
    summary_lines.append("---")
    summary_lines.append(
        "*报告生成时间: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "*"
    )

    summary_report = "\n".join(summary_lines)
    print("\n" + summary_report)

    # 保存汇总报告
    summary_file = Path("yanshou/reports") / "ewasm_map" / "batch_check_summary.md"
    os.makedirs(summary_file.parent, exist_ok=True)
    with open(summary_file, 'w', encoding='utf-8') as f:
        f.write(summary_report)

    print(f"\n汇总报告已保存到: {summary_file}")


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



    check_gcl_files(gcl_files)


if __name__ == "__main__":
    main()
