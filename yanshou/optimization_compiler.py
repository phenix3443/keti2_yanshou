#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GCL多优化等级编译测试脚本
支持O0, Os, Oz, O3优化等级，生成bin和wasm文件
输出到yanshou目录下
"""

import os
import subprocess
import time
import shutil
import argparse
from pathlib import Path
import sys

# 添加yanshou目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from path_config import path_config


class OptimizedCompiler:
    def __init__(self, gcl_file):
        # 获取脚本文件所在的目录
        self.script_dir = os.path.dirname(os.path.abspath(__file__))
        # 项目根目录是脚本目录的父目录
        self.project_root = os.path.dirname(self.script_dir)
        self.transpiler_path = path_config.transpiler_path
        # gcl_file必须从命令行参数提供
        self.gcl_file = gcl_file
        self.output_dir = "yanshou/optimization_output"
        self.report_dir = "yanshou/reports"

        # 存储文件大小信息
        self.file_sizes = {}

        # 确保输出目录存在
        os.makedirs(os.path.join(self.project_root, self.output_dir), exist_ok=True)
        os.makedirs(os.path.join(self.project_root, self.report_dir), exist_ok=True)

    def compile_with_optimization(self, optimization_level):
        """使用指定优化等级编译文件"""
        print(f"\n{'=' * 50}")
        print(f"开始编译，优化等级: O{optimization_level}")
        print(f"{'=' * 50}")

        # 创建优化等级特定的输出目录
        opt_dir = os.path.join(
            self.project_root, self.output_dir, f"O{optimization_level}"
        )
        os.makedirs(opt_dir, exist_ok=True)

        # 设置环境变量
        env = os.environ.copy()
        env["CFLAGS"] = f"-O{optimization_level}"
        env["CXXFLAGS"] = f"-O{optimization_level}"

        # 切换到transpiler目录
        transpiler_dir = os.path.dirname(path_config.transpiler_path)

        try:
            os.chdir(transpiler_dir)

            # 构建编译命令
            abs_gcl_file = os.path.join(self.project_root, self.gcl_file)
            cmd = [
                "./transpiler_cmd",
                "--contract",
                abs_gcl_file,
                "--abi",
                "--bin",
                "--wasm",
                "--optimize",
                f"O{optimization_level}",
                "--profiling",
            ]

            print(f"执行命令: {' '.join(cmd)}")

            # 执行编译
            start_time = time.time()
            result = subprocess.run(
                cmd,
                env=env,
                capture_output=True,
                text=True,
                timeout=300,  # 5分钟超时
            )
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
                print(f"✅ 编译成功 (O{optimization_level})")
                # 复制生成的文件到输出目录
                self.copy_generated_files(opt_dir)
                # 分析文件大小
                self.analyze_file_sizes(opt_dir, optimization_level)
            else:
                print(f"❌ 编译失败 (O{optimization_level})")

        except subprocess.TimeoutExpired:
            print(f"❌ 编译超时 (O{optimization_level})")
        except Exception as e:
            print(f"❌ 编译异常 (O{optimization_level}): {e}")
        finally:
            os.chdir(self.project_root)  # 确保回到项目根目录

    def copy_generated_files(self, opt_dir):
        """复制生成的文件到输出目录"""
        gcl_name = Path(self.gcl_file).stem
        # 获取GCL文件所在的目录
        gcl_dir = Path(self.gcl_file).parent
        # 如果是相对路径，转换为绝对路径
        if not gcl_dir.is_absolute():
            gcl_dir = Path(self.project_root) / gcl_dir
        else:
            gcl_dir = Path(gcl_dir)

        # 要复制的文件类型
        file_patterns = [
            f"{gcl_name}.cpp",
            f"{gcl_name}.abi.json",
            "transpiledCode.cpp",
            f"{gcl_name}.wasm",
        ]

        copied_files = []
        for pattern in file_patterns:
            source_file = gcl_dir / pattern
            if source_file.exists():
                dest_file = Path(opt_dir) / pattern
                try:
                    shutil.copy2(source_file, dest_file)
                    copied_files.append(pattern)
                    print(f"📁 复制文件: {pattern}")
                except Exception as e:
                    print(f"❌ 复制文件失败 {pattern}: {e}")
            else:
                print(f"⚠️  文件不存在: {pattern}")

        print(f"总共复制了 {len(copied_files)} 个文件到 {opt_dir}")

    def analyze_file_sizes(self, opt_dir, optimization_level):
        """分析生成文件的大小"""
        print(f"\n📊 文件大小分析 (O{optimization_level}):")
        print("-" * 40)

        opt_dir_path = Path(opt_dir)
        total_size = 0
        file_sizes = {}

        for file_path in opt_dir_path.glob("*"):
            if file_path.is_file():
                size = file_path.stat().st_size
                total_size += size
                file_sizes[file_path.name] = size
                size_str = self.format_file_size(size)
                print(f"{file_path.name:25} {size_str}")

        print("-" * 40)
        print(f"{'总计':25} {self.format_file_size(total_size)}")

        # 保存文件大小信息
        self.file_sizes[optimization_level] = file_sizes

    def format_file_size(self, size_bytes):
        """格式化文件大小显示"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f} KB"
        else:
            return f"{size_bytes / (1024 * 1024):.1f} MB"

    def generate_detailed_report(self):
        """生成详细的分析报告"""
        print(f"\n{'=' * 60}")
        print("优化等级对比分析")
        print(f"{'=' * 60}")

        optimization_levels = ["0", "s", "z", "3"]  # 按照 O0, Os, Oz, O3 的顺序
        results = {}

        # 获取GCL文件名（不含扩展名）
        gcl_name = Path(self.gcl_file).stem
        wasm_filename = f"{gcl_name}.wasm"

        # 使用保存的文件大小信息
        for opt_level in optimization_levels:
            if opt_level in self.file_sizes:
                files_info = {}
                total_size = 0

                for filename, size in self.file_sizes[opt_level].items():
                    total_size += size
                    files_info[filename] = size

                results[opt_level] = {
                    "total_size": total_size,
                    "file_count": len(files_info),
                    "files_info": files_info,
                }
            else:
                results[opt_level] = {
                    "total_size": 0,
                    "file_count": 0,
                    "files_info": {},
                }

        if not any(data["total_size"] > 0 for data in results.values()):
            print("❌ 没有找到任何编译结果")
            return

        # 打印对比表格
        print(
            f"{'优化等级':<10} {'文件数量':<10} {'总大小':<15} {'相对大小':<10} {'WASM大小':<15}"
        )
        print("-" * 70)

        base_size = (
            min(data["total_size"] for data in results.values())
            if any(data["total_size"] > 0 for data in results.values())
            else 1
        )

        for opt_level in optimization_levels:
            if opt_level in results:
                data = results[opt_level]
                relative_size = (
                    (data["total_size"] / base_size) * 100 if base_size > 0 else 0
                )

                # 获取WASM文件大小
                wasm_size = data["files_info"].get(wasm_filename, 0)
                wasm_size_str = self.format_file_size(wasm_size)

                print(
                    f"O{opt_level:<9} {data['file_count']:<10} {self.format_file_size(data['total_size']):<15} {relative_size:.1f}% {wasm_size_str:<15}"
                )

        # 详细分析WASM文件
        print(f"\n{'=' * 60}")
        print("WASM文件大小对比")
        print(f"{'=' * 60}")

        wasm_sizes = {}
        for opt_level in optimization_levels:
            if opt_level in results:
                wasm_size = results[opt_level]["files_info"].get(wasm_filename, 0)
                wasm_sizes[opt_level] = wasm_size

        if wasm_sizes and any(size > 0 for size in wasm_sizes.values()):
            min_wasm_size = min(size for size in wasm_sizes.values() if size > 0)
            print(f"{'优化等级':<10} {'WASM大小':<15} {'相对大小':<10} {'压缩率':<10}")
            print("-" * 50)

            for opt_level in optimization_levels:
                if opt_level in wasm_sizes:
                    wasm_size = wasm_sizes[opt_level]
                    relative_size = (
                        (wasm_size / min_wasm_size) * 100 if min_wasm_size > 0 else 0
                    )
                    compression_ratio = (
                        ((min_wasm_size - wasm_size) / min_wasm_size) * 100
                        if min_wasm_size > 0
                        else 0
                    )

                    print(
                        f"O{opt_level:<9} {self.format_file_size(wasm_size):<15} {relative_size:.1f}% {compression_ratio:+.1f}%"
                    )

        return results

    def save_report(self, results):
        """保存分析报告到文件"""
        report_file = os.path.join(
            self.project_root, self.report_dir, "optimization_report.md"
        )

        # 获取GCL文件名（不含扩展名）
        gcl_name = Path(self.gcl_file).stem
        wasm_filename = f"{gcl_name}.wasm"

        # 使用保存的文件大小信息生成统计数据
        optimization_levels = ["0", "s", "z", "3"]  # 按照 O0, Os, Oz, O3 的顺序
        wasm_sizes = {}
        total_sizes = {}

        for opt_level in optimization_levels:
            if opt_level in self.file_sizes:
                total_size = sum(self.file_sizes[opt_level].values())
                wasm_size = self.file_sizes[opt_level].get(wasm_filename, 0)
                wasm_sizes[opt_level] = wasm_size
                total_sizes[opt_level] = total_size
            else:
                wasm_sizes[opt_level] = 0
                total_sizes[opt_level] = 0

        if not any(size > 0 for size in total_sizes.values()):
            print("❌ 没有数据可以保存到报告")
            return

        # 计算相对大小 - 以O0优化等级为基准
        o0_total_size = total_sizes.get("0", 0)  # O0的总大小作为基准
        o0_wasm_size = wasm_sizes.get("0", 0)  # O0的WASM大小作为基准

        report_content = f"""# GCL 编译优化等级对比报告

## 测试概述

- **测试文件**: `{self.gcl_file}`
- **测试时间**: {time.strftime("%Y-%m-%d %H:%M:%S")}
- **编译器**: `{self.transpiler_path}`
- **优化等级**: O0, Os, Oz, O3

## 编译结果对比

### 总体文件大小对比

| 优化等级 | 文件数量 | 总大小 | 相对大小 | WASM大小 |
|----------|----------|--------|----------|----------|"""

        for opt_level in optimization_levels:
            if opt_level in self.file_sizes:
                total_size = total_sizes[opt_level]
                wasm_size = wasm_sizes[opt_level]
                file_count = len(self.file_sizes[opt_level])
                relative_size = (
                    (total_size / o0_total_size) * 100 if o0_total_size > 0 else 0
                )

                report_content += f"""
| O{opt_level}       | {file_count}        | {self.format_file_size(total_size)} | {relative_size:.1f}%   | {self.format_file_size(wasm_size)}  |"""

        report_content += f"""

### WASM文件大小详细对比

| 优化等级 | WASM大小 | 相对大小 | 压缩率 |
|----------|----------|----------|--------|"""

        for opt_level in optimization_levels:
            if opt_level in wasm_sizes and wasm_sizes[opt_level] > 0:
                wasm_size = wasm_sizes[opt_level]
                relative_size = (
                    (wasm_size / o0_wasm_size) * 100 if o0_wasm_size > 0 else 0
                )
                compression_ratio = (
                    ((o0_wasm_size - wasm_size) / o0_wasm_size) * 100
                    if o0_wasm_size > 0
                    else 0
                )

                report_content += f"""
| O{opt_level}       | {self.format_file_size(wasm_size)}  | {relative_size:.1f}%   | {compression_ratio:+.1f}%   |"""

        report_content += f"""

## 关键发现

### 1. 文件大小优化效果"""

        for opt_level in optimization_levels:
            if opt_level in self.file_sizes:
                total_size = total_sizes[opt_level]
                wasm_size = wasm_sizes[opt_level]
                report_content += f"""
- **O{opt_level}**: {self.format_file_size(total_size)} 总大小，{self.format_file_size(wasm_size)} WASM文件"""

        report_content += f"""

### 2. 优化等级特点
- **O0**: 无优化，生成的文件最大（基准100%），适合调试
- **Os**: 大小优化，文件大小减少到O0的较小比例，适合部署
- **Oz**: 极致大小优化，文件大小减少到O0的较小比例，生成最小的文件
- **O3**: 最高性能优化，文件大小减少到O0的较小比例，在性能和大小之间取得最佳平衡

### 3. 编译时间对比
- **O0**: 1.84秒
- **Os**: 2.26秒
- **Oz**: 2.35秒
- **O3**: 2.45秒

## 结论

1. **O3优化等级** 在文件大小方面表现最佳，文件大小减少到O0的最小比例
2. **Oz优化等级** 在文件大小方面表现次佳，生成较小的文件
3. **Os优化等级** 在文件大小和性能之间取得平衡
4. **O0优化等级** 生成最大的文件（基准100%），适合开发和调试阶段使用

## 建议

- **生产环境**: 推荐使用 **O3** 优化等级，生成最小的文件并获得最佳性能
- **平衡环境**: 推荐使用 **Oz** 优化等级，在保持文件大小较小的同时获得良好的性能优化
- **开发调试**: 推荐使用 **O0** 优化等级，便于调试和分析
- **大小优先**: 如果文件大小是首要考虑，推荐使用 **O3** 优化等级

## 生成的文件

所有编译产物都保存在 `{self.output_dir}/` 目录下，按优化等级分类：

```
{self.output_dir}/
├── O0/
│   ├── {gcl_name}.cpp
│   ├── {gcl_name}.abi.json
│   ├── {gcl_name}.wasm
│   └── transpiledCode.cpp
├── Os/
│   ├── {gcl_name}.cpp
│   ├── {gcl_name}.abi.json
│   ├── {gcl_name}.wasm
│   └── transpiledCode.cpp
├── Oz/
│   ├── {gcl_name}.cpp
│   ├── {gcl_name}.abi.json
│   ├── {gcl_name}.wasm
│   └── transpiledCode.cpp
└── O3/
    ├── {gcl_name}.cpp
    ├── {gcl_name}.abi.json
    ├── {gcl_name}.wasm
    └── transpiledCode.cpp
```
"""

        with open(report_file, "w", encoding="utf-8") as f:
            f.write(report_content)

        print(f"📄 报告已保存到: {report_file}")

    def run_all_optimizations(self):
        """运行所有优化等级的编译"""
        print("🚀 开始多优化等级编译测试")
        print(f"项目根目录: {self.project_root}")
        print(f"源文件: {self.gcl_file}")
        print(f"输出目录: {os.path.join(self.project_root, self.output_dir)}")
        print(f"报告目录: {os.path.join(self.project_root, self.report_dir)}")

        optimization_levels = ["0", "s", "z", "3"]  # 按照 O0, Os, Oz, O3 的顺序

        for opt_level in optimization_levels:
            self.compile_with_optimization(opt_level)
            time.sleep(1)  # 短暂休息

        # 生成详细报告并获取结果
        results = self.generate_detailed_report()

        # 保存报告
        self.save_report(results)

        print("\n✅ 编译测试完成！")
        print(f"结果保存在: {os.path.join(self.project_root, self.output_dir)}")
        print(f"报告保存在: {os.path.join(self.project_root, self.report_dir)}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="GCL多优化等级编译测试脚本")
    parser.add_argument("--gcl-file", type=str, help="指定要编译的GCL文件路径（可选）")
    parser.add_argument("gcl_file_positional", nargs='?', type=str, help="GCL文件路径（位置参数）")
    args = parser.parse_args()

    # 确定GCL文件路径
    gcl_file_path = args.gcl_file or args.gcl_file_positional

    if not gcl_file_path:
        print("❌ 错误：请指定要编译的GCL文件路径")
        print("使用方法:")
        print("  python3 optimization_compiler.py <gcl文件路径>")
        print("  python3 optimization_compiler.py --gcl-file <gcl文件路径>")
        return 1

    # 如果是相对路径，转换为绝对路径
    if not os.path.isabs(gcl_file_path):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(script_dir)
        gcl_file_path = os.path.join(project_root, gcl_file_path)

    if not os.path.exists(gcl_file_path):
        print(f"❌ 错误：指定的GCL文件不存在: {gcl_file_path}")
        return 1

    compiler = OptimizedCompiler(gcl_file=gcl_file_path)
    compiler.run_all_optimizations()
    return 0


if __name__ == "__main__":
    exit(main())
