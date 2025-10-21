#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
动态路径配置模块
用于根据操作系统和项目结构动态设置chsimu_path和transpiler_path
"""

import os
import platform
# from pathlib import Path


def get_platform():
    """获取当前操作系统平台标识"""
    computer = platform.platform().lower()
    if "linux" in computer:
        return "linux"
    elif "mac" in computer:
        return "mac"
    elif "windows" in computer:
        return "win"
    else:
        return "linux"  # 默认返回linux


def get_project_root():
    """获取项目根目录路径"""
    # 获取当前文件所在目录的上级目录（yanshou的上级目录）
    current_dir = os.path.dirname(os.path.realpath(__file__))
    project_root = os.path.dirname(current_dir)
    return project_root


def get_gcl_bin_path():
    """获取GCL二进制文件路径"""
    platform_type = get_platform()

    # 根据操作系统设置不同的默认路径
    if platform_type == "win":
        # Windows系统 - 优先使用用户指定的路径
        windows_paths = [
            r"C:\Users\IDEA\AppData\Local\GCL\GCL_Dev_Environment\bin",
            os.path.join(get_project_root(), "GCL", "bin"),
            os.path.join(
                os.path.expanduser("~"),
                "AppData",
                "Local",
                "GCL",
                "GCL_Dev_Environment",
                "bin",
            ),
        ]

        # 检查哪个路径存在
        for path in windows_paths:
            if os.path.exists(path):
                gcl_bin_path = path
                break
        else:
            # 如果都不存在，使用默认路径
            gcl_bin_path = os.path.join(get_project_root(), "GCL", "bin")
    elif platform_type == "mac":
        # macOS系统（参考原仓库设置）
        gcl_bin_path = "/Applications/GCL/bin"
    else:
        # Linux系统（默认）
        gcl_bin_path = "/opt/GCL/bin"

    return gcl_bin_path


def get_chsimu_path():
    """获取chsimu可执行文件路径"""
    platform_type = get_platform()
    gcl_bin_path = get_gcl_bin_path()

    # 根据操作系统确定可执行文件名
    if platform_type == "win":
        chsimu_name = "chsimu.exe"
    else:
        chsimu_name = "chsimu"

    chsimu_path = os.path.join(gcl_bin_path, chsimu_name)

    # 检查文件是否存在，如果不存在则尝试其他可能的路径
    if not os.path.exists(chsimu_path):
        # 尝试项目内的相对路径
        project_chsimu = os.path.join(get_project_root(), "bin", chsimu_name)
        if os.path.exists(project_chsimu):
            chsimu_path = project_chsimu
        else:
            # 尝试当前工作目录
            cwd_chsimu = os.path.join(os.getcwd(), chsimu_name)
            if os.path.exists(cwd_chsimu):
                chsimu_path = cwd_chsimu

    return chsimu_path


def get_transpiler_path():
    """获取transpiler可执行文件路径"""
    platform_type = get_platform()
    gcl_bin_path = get_gcl_bin_path()

    # 根据操作系统确定可执行文件名
    if platform_type == "win":
        transpiler_name = "transpiler_cmd.exe"
    else:
        transpiler_name = "transpiler_cmd"

    transpiler_path = os.path.join(gcl_bin_path, transpiler_name)

    # 检查文件是否存在，如果不存在则尝试其他可能的路径
    if not os.path.exists(transpiler_path):
        # 尝试项目内的相对路径
        project_transpiler = os.path.join(get_project_root(), "bin", transpiler_name)
        if os.path.exists(project_transpiler):
            transpiler_path = project_transpiler
        else:
            # 尝试当前工作目录
            cwd_transpiler = os.path.join(os.getcwd(), transpiler_name)
            if os.path.exists(cwd_transpiler):
                transpiler_path = cwd_transpiler

    return transpiler_path


def get_working_dir():
    """获取工作目录（chsimu所在的目录）"""
    chsimu_path = get_chsimu_path()
    return os.path.dirname(chsimu_path)


# 预定义的路径配置
class PathConfig:
    """路径配置类"""

    def __init__(self):
        self.platform = get_platform()
        self.project_root = get_project_root()
        self.gcl_bin_path = get_gcl_bin_path()
        self.chsimu_path = get_chsimu_path()
        self.transpiler_path = get_transpiler_path()
        self.working_dir = get_working_dir()

    def __str__(self):
        return f"""PathConfig:
  平台: {self.platform}
  项目根目录: {self.project_root}
  GCL二进制目录: {self.gcl_bin_path}
  chsimu路径: {self.chsimu_path}
  transpiler路径: {self.transpiler_path}
  工作目录: {self.working_dir}"""

    def validate_paths(self):
        """验证所有路径是否存在"""
        results = {}

        # 验证chsimu路径
        results['chsimu'] = {
            'path': self.chsimu_path,
            'exists': os.path.exists(self.chsimu_path),
            'executable': os.access(self.chsimu_path, os.X_OK) if os.path.exists(self.chsimu_path) else False
        }

        # 验证transpiler路径
        results['transpiler'] = {
            'path': self.transpiler_path,
            'exists': os.path.exists(self.transpiler_path),
            'executable': os.access(self.transpiler_path, os.X_OK) if os.path.exists(self.transpiler_path) else False
        }

        # 验证工作目录
        results['working_dir'] = {
            'path': self.working_dir,
            'exists': os.path.exists(self.working_dir),
            'writable': os.access(self.working_dir, os.W_OK) if os.path.exists(self.working_dir) else False
        }

        return results


# 创建全局配置实例
path_config = PathConfig()


if __name__ == "__main__":
    # 测试路径配置
    print("=== 路径配置测试 ===")
    print(path_config)
    print("\n=== 路径验证 ===")
    validation_results = path_config.validate_paths()
    for tool, result in validation_results.items():
        status = "✅" if result['exists'] else "❌"
        print(f"{status} {tool}: {result['path']}")
        if result['exists']:
            if 'executable' in result:
                exec_status = "✅" if result['executable'] else "⚠️"
                print(f"  {exec_status} 可执行: {result['executable']}")
            if 'writable' in result:
                write_status = "✅" if result['writable'] else "⚠️"
                print(f"  {write_status} 可写: {result['writable']}")



