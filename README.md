# Test Generator Agent

[![CI](https://github.com/example/test-generator-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/example/test-generator-agent/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

AI 测试代码生成工具，使用 Claude API 自动生成 Python 单元测试和集成测试。

## 功能特性

- **智能代码分析**: 自动解析 Python 源代码，提取函数、类和方法信息
- **单元测试生成**: 为函数和方法生成全面的单元测试
- **集成测试生成**: 生成模块级别的集成测试
- **CLI 命令行工具**: 提供简洁的命令行接口
- **批量处理**: 支持对整个目录进行测试生成

## 架构图

```
┌─────────────────────────────────────────────────┐
│                   CLI (cli.py)                  │
│             generate / analyze                  │
└──────────────────────┬──────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────┐
│              TestGeneratorAgent                 │
│         编排分析 + 测试生成流程                   │
└───────┬───────────────────────┬─────────────────┘
        │                       │
┌───────▼──────────┐  ┌────────▼────────────────┐
│   CodeAnalyzer   │  │    TestGenerator        │
│   (AST 解析)      │  │   (Claude API 调用)      │
│                  │  │                          │
│ - 提取函数/类     │  │ - 生成单元测试           │
│ - 提取方法/参数   │  │ - 生成集成测试           │
│ - 提取导入/文档   │  │ - 代码格式化             │
└──────────────────┘  └─────────────────────────┘
```

## 安装

```bash
# 克隆项目
git clone <repository-url>
cd test-generator-agent

# 安装依赖
pip install -r requirements.txt

# 或使用 pip 安装
pip install -e .
```

## 配置

设置 Anthropic API 密钥:

```bash
export ANTHROPIC_API_KEY=your-api-key-here
```

## 使用方法

### 生成测试

```bash
# 为单个文件生成所有类型的测试
test-generator generate src/main.py

# 只生成单元测试
test-generator generate src/main.py --mode unit

# 只生成集成测试
test-generator generate src/main.py --mode integration

# 指定输出目录
test-generator generate src/main.py --output generated_tests/

# 处理整个目录
test-generator generate src/ --output tests/

# 包含私有方法测试
test-generator generate src/main.py --include-private

# 指定模型
test-generator generate src/main.py --model claude-opus-4-7-20250514
```

### 分析代码

```bash
# 分析单个文件（不生成测试）
test-generator analyze src/main.py

# 详细分析
test-generator analyze src/main.py --verbose
```

### 命令行选项

```
usage: test-generator [-h] {generate,analyze} ...

AI-powered test generation agent using Claude API

commands:
  {generate,analyze}
    generate          Generate tests for source files
    analyze           Analyze source files without generating tests

generate options:
  source              Source file or directory to generate tests for
  --mode {unit,integration,both}
                      Type of tests to generate (default: both)
  --output, -o DIR    Output directory (default: tests)
  --api-key KEY       Anthropic API key
  --model MODEL       Claude model to use
  --include-private   Include tests for private methods
  --verbose, -v       Enable verbose output
```

## 项目结构

```
test_generator_agent/
├── __init__.py      # 包初始化
├── agent.py         # 核心 Agent 逻辑
├── analyzer.py      # 代码分析器
├── generator.py     # 测试生成器
├── cli.py          # 命令行接口
└── utils.py        # 工具函数
```

## 示例

假设有以下源代码 `src/calculator.py`:

```python
class Calculator:
    """Simple calculator class"""

    def add(self, a: int, b: int) -> int:
        """Add two numbers"""
        return a + b

    def divide(self, a: float, b: float) -> float:
        """Divide two numbers"""
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
```

运行:

```bash
test-generator generate src/calculator.py --output tests/
```

生成的测试将保存在 `tests/test_calculator.py`。

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 格式化代码
black test_generator_agent/

# 类型检查
mypy test_generator_agent/

# 运行测试
pytest tests/
```

## 许可证

MIT License