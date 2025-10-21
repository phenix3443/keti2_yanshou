#!/bin/bash

# 显示指定目录下指定后缀的文件
# 用法: ./show_gcl_files.sh <文件后缀> <目录路径>
# 示例: ./show_gcl_files.sh "*.gcl" "data/chain_simulator/data_types/"

# 检查参数数量
if [ $# -ne 2 ]; then
    echo "用法: $0 <文件后缀> <目录路径>"
    echo "示例: $0 \"*.gcl\" \"data/chain_simulator/data_types/\""
    exit 1
fi

# 获取参数
file_pattern="$1"
directory="$2"

# 检查目录是否存在
if [ ! -d "$directory" ]; then
    echo "错误: 目录 '$directory' 不存在"
    exit 1
fi

# 使用tree命令显示文件
echo "显示目录 '$directory' 下的 '$file_pattern' 文件:"
echo "=================================================="
tree -P "$file_pattern" --dirsfirst "$directory"
