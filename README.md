# GCL-CPP 映射检查器

## 概述

GCL-CPP 映射检查器是一个用于验证 GCL 文件中的函数定义、数据结构和操作与生成的 CPP 中间表示代码是否一一对应的工具。

## 功能特性

### 1. 函数映射检查
- 检查 GCL 文件中的 `export` 函数是否在 CPP 文件中有对应的 `__prli_` 前缀函数
- 支持带作用域的函数（如 `@address function`、`@shard function`、`@global function`）
- 支持有返回类型和无返回类型的函数

### 2. 数据结构检查
- 解析和检查 `struct` 结构体定义
- 解析和检查 `enum` 枚举定义
- 验证数据结构成员的正确性

### 3. 操作映射检查
- 变量声明和赋值操作
- 数组操作（`push`、`pop`、`length`）
- 映射操作（`has`、`erase`）
- 函数调用（`__debug.print`、`__debug.assert`）
- 控制流语句（`if`、`while`、`for`）

### 4. 批量检查
- 自动发现 `data/chain_simulator` 目录下的所有 GCL 文件
- 自动调用 transpiler 生成对应的 CPP 文件
- 生成详细的检查报告和汇总报告

## 使用方法

### 1. 单个文件检查

```bash
python3 yanshou/gcl_cpp_mapping_checker.py <gcl_file>
```

示例：
```bash
python3 yanshou/gcl_cpp_mapping_checker.py data/chain_simulator/data_types/test_int.gcl
```

### 2. 批量检查

```bash
python3 yanshou/gcl_cpp_mapping_checker.py
```

这将自动检查 `data/chain_simulator` 目录下的所有 GCL 文件。

## 输出文件

### 单个文件检查
- `yanshou/mapping_report.md` - 单个文件的检查报告（Markdown格式）

### 批量检查
- `yanshou/reports/` - 包含所有文件的检查报告
- `yanshou/reports/batch_check_summary.md` - 批量检查汇总报告（Markdown格式）

## 报告内容

### 数据结构检查
- 结构体定义和成员
- 枚举定义和成员

### 函数映射检查
- GCL 函数列表
- 对应的 CPP 函数映射状态
- 映射成功率统计

### 操作映射检查
- 各种操作的映射状态
- 操作成功率统计

### 详细对比
- GCL 和 CPP 文件中的函数数量
- 数据结构数量
- 函数列表对比

## 依赖要求

1. **Python 3.6+**
2. **GCL Transpiler**: `/opt/GCL/bin/transpiler_cmd`
3. **GCL 测试文件**: `data/chain_simulator/` 目录

## 测试

运行测试脚本验证检查器功能：

```bash
python3 yanshou/test_mapping_checker.py
```

## 支持的 GCL 语法

### 数据类型
- 基本类型：`int8`, `int16`, `int32`, `int64`, `int128`, `int256`, `int512`
- 无符号类型：`uint8`, `uint16`, `uint32`, `uint64`, `uint128`, `uint256`, `uint512`
- 浮点类型：`float256`, `float512`, `float1024`
- 其他类型：`bool`, `string`, `address`, `hash`, `bigint`

### 复合数据结构
- 数组：`array<type>`
- 映射：`map<key_type, value_type>`
- 结构体：`struct StructName { ... }`
- 枚举：`enum EnumName { ... }`

### 函数定义
```gcl
function return_type function_name(parameters) export {
    // 函数体
}

@address function function_name(parameters) export {
    // 地址作用域函数
}
```

### 操作语法
```gcl
// 变量赋值
int8 var = 1i8;

// 数组操作
array.push(value);
array.pop();
uint32 len = array.length();

// 映射操作
map[key] = value;
bool has_key = map.has(key);
map.erase(key);

// 调试和断言
__debug.print("message: ", variable);
__debug.assert(condition, "error message");
```

## 错误处理

检查器会处理以下错误情况：
- transpiler 不存在或不可用
- GCL 文件不存在
- CPP 文件生成失败
- 文件解析错误
- 超时错误

## 注意事项

1. 确保 transpiler 路径正确：`/opt/GCL/bin/transpiler_cmd`
2. 批量检查可能需要较长时间，建议在空闲时运行
3. 检查报告会保存在 `yanshou/reports/` 目录下
4. 如果某个文件检查失败，会记录在失败文件列表中

## 扩展功能

可以通过修改脚本添加更多检查功能：
- 类型转换检查
- 作用域变量检查
- 事件定义检查
- 接口实现检查
- 更复杂的表达式检查

---

# Transpiler文件清理工具

## 概述

`clean_transpiler_files.py` 是一个用于递归清理 `transpiler_cmd` 生成的中间文件的Python脚本。它可以安全地删除指定目录及其子目录下的所有transpiler生成的文件。

## 功能特点

- ✅ **递归清理**: 自动扫描指定目录及其所有子目录
- ✅ **安全确认**: 默认需要用户确认才会删除文件
- ✅ **模拟运行**: 支持 `--dry-run` 模式预览将要删除的文件
- ✅ **详细输出**: 支持 `--verbose` 模式显示详细信息
- ✅ **批量处理**: 支持同时清理多个目录
- ✅ **统计报告**: 显示清理结果和释放的空间大小

## 支持清理的文件类型

脚本会自动识别并清理以下类型的文件：

- **`.cpp`** - C++中间代码文件
- **`.wat`** - WebAssembly文本格式文件
- **`.wasm`** - WebAssembly二进制文件
- **`.abi.json`** - 应用二进制接口文件
- **`.extend.wat`** - 扩展的WebAssembly文本文件
- **`transpiledCode.cpp`** - 转译代码文件

## 使用方法

### 基本用法

```bash
# 清理单个目录
python3 clean_transpiler_files.py data/chain_simulator/

# 清理多个目录
python3 clean_transpiler_files.py data/chain_simulator/ data/other_dir/

# 查看帮助信息
python3 clean_transpiler_files.py --help
```

### 高级选项

```bash
# 模拟运行（不实际删除文件）
python3 clean_transpiler_files.py --dry-run data/chain_simulator/

# 显示详细信息
python3 clean_transpiler_files.py --verbose data/chain_simulator/

# 跳过确认提示，直接执行清理
python3 clean_transpiler_files.py --confirm data/chain_simulator/

# 组合使用
python3 clean_transpiler_files.py --dry-run --verbose data/chain_simulator/
```

## 参数说明

| 参数 | 说明 |
|------|------|
| `directories` | 要清理的目录列表（必需） |
| `--dry-run` | 模拟运行，不实际删除文件 |
| `--verbose` | 显示详细信息 |
| `--confirm` | 跳过确认提示，直接执行清理 |
| `--help` | 显示帮助信息 |

## 使用示例

### 示例1: 查看将要删除的文件

```bash
python3 clean_transpiler_files.py --dry-run --verbose data/chain_simulator/
```

输出示例：
```
🎯 将要清理的目录:
  - data/chain_simulator/

🔍 模拟运行模式 - 不会实际删除文件

============================================================
🔍 正在扫描目录: data/chain_simulator/
📁 发现 6 个transpiler文件
  - data/chain_simulator/data_types/test_int.cpp (82KB)
    🔍 模拟删除: data/chain_simulator/data_types/test_int.cpp
  - data/chain_simulator/data_types/test_int.wat (1.5MB)
    🔍 模拟删除: data/chain_simulator/data_types/test_int.wat
  ...
```

### 示例2: 实际清理文件

```bash
python3 clean_transpiler_files.py data/chain_simulator/
```

输出示例：
```
🎯 将要清理的目录:
  - data/chain_simulator/

⚠️  这将删除所有transpiler生成的中间文件！
确认继续吗？(y/N): y

============================================================
🔍 正在扫描目录: data/chain_simulator/
📁 发现 6 个transpiler文件
  - data/chain_simulator/data_types/test_int.cpp (82KB)
    ✅ 已删除
  - data/chain_simulator/data_types/test_int.wat (1.5MB)
    ✅ 已删除
  ...

============================================================
📊 清理结果汇总
============================================================
✅ 所有文件清理成功！
📁 处理目录数: 1
📄 发现文件数: 6
🗑️  删除文件数: 6
💾 释放空间: 3.2MB
```

## 安全特性

1. **确认机制**: 默认情况下，脚本会要求用户确认才会删除文件
2. **模拟运行**: 使用 `--dry-run` 可以预览将要删除的文件而不实际删除
3. **错误处理**: 如果删除某个文件失败，会继续处理其他文件并报告错误
4. **详细日志**: 使用 `--verbose` 可以看到每个文件的处理过程

## 注意事项

- ⚠️ **备份重要文件**: 在清理之前，请确保重要的源文件已经备份
- ⚠️ **确认目录**: 请仔细确认要清理的目录路径，避免误删其他文件
- ⚠️ **权限问题**: 确保脚本有足够的权限删除目标文件

## 故障排除

### 常见问题

1. **权限错误**: 确保脚本有删除文件的权限
2. **目录不存在**: 检查指定的目录路径是否正确
3. **文件被占用**: 确保要删除的文件没有被其他程序使用

### 错误处理

脚本会显示详细的错误信息，包括：
- 哪些文件删除失败
- 失败的具体原因
- 成功删除的文件数量和释放的空间

## 相关文件

- `clean_transpiler_files.py` - 主清理脚本
- `clean_example.sh` - 使用示例脚本