#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
递归清理transpiler_cmd生成的中间文件
支持清理指定目录及其子目录下的所有transpiler生成的文件
"""

import os
import sys
import argparse
from pathlib import Path
from typing import List, Set
import shutil


class TranspilerFileCleaner:
    """Transpiler文件清理器"""

    def __init__(self, dry_run: bool = False, verbose: bool = False):
        self.dry_run = dry_run
        self.verbose = verbose

        # 定义transpiler生成的中间文件扩展名
        self.transpiler_extensions = {
            '.cpp',      # C++中间代码文件
            '.wat',      # WebAssembly文本格式文件
            '.wasm',     # WebAssembly二进制文件
            '.abi.json', # 应用二进制接口文件
            '.extend.wat' # 扩展的WebAssembly文本文件
        }

        # 定义transpiler生成的特殊文件名
        self.transpiler_special_files = {
            'transpiledCode.cpp'  # 转译代码文件
        }

    def is_transpiler_file(self, file_path: Path) -> bool:
        """判断文件是否为transpiler生成的中间文件"""
        file_name = file_path.name

        # 检查文件扩展名
        for ext in self.transpiler_extensions:
            if file_name.endswith(ext):
                return True

        # 检查特殊文件名
        if file_name in self.transpiler_special_files:
            return True

        return False

    def find_transpiler_files(self, directory: Path) -> List[Path]:
        """递归查找目录下的所有transpiler生成的文件"""
        transpiler_files = []

        try:
            for root, dirs, files in os.walk(directory):
                root_path = Path(root)

                for file_name in files:
                    file_path = root_path / file_name

                    if self.is_transpiler_file(file_path):
                        transpiler_files.append(file_path)

                        if self.verbose:
                            print(f"发现transpiler文件: {file_path}")

        except Exception as e:
            print(f"❌ 扫描目录时出错: {e}")
            return []

        return transpiler_files

    def get_file_size(self, file_path: Path) -> int:
        """获取文件大小（字节）"""
        try:
            return file_path.stat().st_size
        except:
            return 0

    def format_file_size(self, size_bytes: int) -> str:
        """格式化文件大小显示"""
        if size_bytes < 1024:
            return f"{size_bytes}B"
        elif size_bytes < 1024 * 1024:
            return f"{size_bytes / 1024:.1f}KB"
        elif size_bytes < 1024 * 1024 * 1024:
            return f"{size_bytes / (1024 * 1024):.1f}MB"
        else:
            return f"{size_bytes / (1024 * 1024 * 1024):.1f}GB"

    def clean_directory(self, directory: str) -> dict:
        """清理指定目录下的transpiler文件"""
        directory_path = Path(directory)

        if not directory_path.exists():
            return {
                'success': False,
                'error': f"目录不存在: {directory}",
                'files_found': 0,
                'files_deleted': 0,
                'total_size': 0,
                'failed_files': []
            }

        if not directory_path.is_dir():
            return {
                'success': False,
                'error': f"不是目录: {directory}",
                'files_found': 0,
                'files_deleted': 0,
                'total_size': 0,
                'failed_files': []
            }

        print(f"🔍 正在扫描目录: {directory}")

        # 查找所有transpiler文件
        transpiler_files = self.find_transpiler_files(directory_path)

        if not transpiler_files:
            print("✅ 未发现transpiler生成的中间文件")
            return {
                'success': True,
                'error': None,
                'files_found': 0,
                'files_deleted': 0,
                'total_size': 0,
                'failed_files': []
            }

        print(f"📁 发现 {len(transpiler_files)} 个transpiler文件")

        # 统计文件信息
        total_size = 0
        deleted_count = 0
        failed_files = []

        for file_path in transpiler_files:
            file_size = self.get_file_size(file_path)
            total_size += file_size

            if self.verbose:
                size_str = self.format_file_size(file_size)
                print(f"  - {file_path} ({size_str})")

            # 删除文件
            try:
                if not self.dry_run:
                    file_path.unlink()
                    deleted_count += 1
                    if self.verbose:
                        print(f"    ✅ 已删除")
                else:
                    print(f"    🔍 模拟删除: {file_path}")
                    deleted_count += 1
            except Exception as e:
                error_msg = f"删除文件失败: {file_path} - {e}"
                print(f"    ❌ {error_msg}")
                failed_files.append((file_path, str(e)))

        # 返回结果
        result = {
            'success': len(failed_files) == 0,
            'error': None if len(failed_files) == 0 else f"有 {len(failed_files)} 个文件删除失败",
            'files_found': len(transpiler_files),
            'files_deleted': deleted_count,
            'total_size': total_size,
            'failed_files': failed_files
        }

        return result

    def clean_multiple_directories(self, directories: List[str]) -> dict:
        """清理多个目录"""
        all_results = []
        total_files_found = 0
        total_files_deleted = 0
        total_size = 0
        all_failed_files = []

        for directory in directories:
            print(f"\n{'='*60}")
            result = self.clean_directory(directory)
            all_results.append((directory, result))

            total_files_found += result['files_found']
            total_files_deleted += result['files_deleted']
            total_size += result['total_size']
            all_failed_files.extend(result['failed_files'])

        # 汇总结果
        summary = {
            'success': len(all_failed_files) == 0,
            'error': None if len(all_failed_files) == 0 else f"总计有 {len(all_failed_files)} 个文件删除失败",
            'directories_processed': len(directories),
            'total_files_found': total_files_found,
            'total_files_deleted': total_files_deleted,
            'total_size': total_size,
            'all_failed_files': all_failed_files,
            'detailed_results': all_results
        }

        return summary


def print_summary(summary: dict):
    """打印清理结果汇总"""
    print(f"\n{'='*60}")
    print("📊 清理结果汇总")
    print(f"{'='*60}")

    if summary['success']:
        print("✅ 所有文件清理成功！")
    else:
        print(f"⚠️  清理完成，但有部分文件删除失败")

    print(f"📁 处理目录数: {summary['directories_processed']}")
    print(f"📄 发现文件数: {summary['total_files_found']}")
    print(f"🗑️  删除文件数: {summary['total_files_deleted']}")
    print(f"💾 释放空间: {format_file_size(summary['total_size'])}")

    if summary['all_failed_files']:
        print(f"\n❌ 删除失败的文件:")
        for file_path, error in summary['all_failed_files']:
            print(f"  - {file_path}: {error}")


def format_file_size(size_bytes: int) -> str:
    """格式化文件大小显示"""
    if size_bytes < 1024:
        return f"{size_bytes}B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f}KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f}MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.1f}GB"


def main():
    """主函数"""
    parser = argparse.ArgumentParser(
        description="递归清理transpiler_cmd生成的中间文件",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例用法:
  python3 clean_transpiler_files.py data/chain_simulator/
  python3 clean_transpiler_files.py data/chain_simulator/ data/other_dir/
  python3 clean_transpiler_files.py --dry-run data/chain_simulator/
  python3 clean_transpiler_files.py --verbose data/chain_simulator/
        """
    )

    parser.add_argument(
        'directories',
        nargs='+',
        help='要清理的目录列表'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='模拟运行，不实际删除文件'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='显示详细信息'
    )

    parser.add_argument(
        '--confirm',
        action='store_true',
        help='跳过确认提示，直接执行清理'
    )

    args = parser.parse_args()

    # 检查目录是否存在
    valid_directories = []
    for directory in args.directories:
        if os.path.exists(directory):
            valid_directories.append(directory)
        else:
            print(f"❌ 目录不存在: {directory}")

    if not valid_directories:
        print("❌ 没有有效的目录可以清理")
        sys.exit(1)

    # 创建清理器
    cleaner = TranspilerFileCleaner(
        dry_run=args.dry_run,
        verbose=args.verbose
    )

    # 显示将要处理的目录
    print("🎯 将要清理的目录:")
    for directory in valid_directories:
        print(f"  - {directory}")

    if args.dry_run:
        print("\n🔍 模拟运行模式 - 不会实际删除文件")

    # 确认操作
    if not args.confirm and not args.dry_run:
        print(f"\n⚠️  这将删除所有transpiler生成的中间文件！")
        response = input("确认继续吗？(y/N): ")
        if response.lower() not in ['y', 'yes']:
            print("❌ 操作已取消")
            sys.exit(0)

    # 执行清理
    summary = cleaner.clean_multiple_directories(valid_directories)

    # 显示结果
    print_summary(summary)

    # 退出码
    if summary['success']:
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()