# 📊 简易文本文件分析工具

项目名称:简易文本文件分析工具
小组成员:姜天宇
项目简介:一个轻量级的命令行文本分析工具，使用 Python 标准库实现，无需第三方依赖。
---
## 📋 功能特性

### ✅ 核心功能
- **读取指定文本文件** — 支持 UTF-8、GBK、Latin-1 等多种编码自动检测
- **统计行数** — 总行数 + 非空行数
- **统计单词数** — 总单词数、排除停用词后的单词数、不重复单词数
- **统计字符数** — 含空格/不含空格分别统计
- **词频统计** — 输出前 N 个高频词（默认前 10），附带可视化条形图
- **命令行参数** — 通过 `-f` 指定文件路径

### 🚀 扩展功能
- **排除停用词** — 内置 150+ 常见英文停用词表，可自定义扩展
- **生成报告文件** — 自动生成格式化的词频统计报告（.txt）
- **灵活输出** — 支持控制台实时查看 + 文件保存两种模式

---

## 🛠 快速开始

### 环境要求
- Python 3.8 或更高版本
- 无需安装第三方包（纯标准库实现）

### 下载项目
```bash
git clone <repo-url>
cd cetraining-2026-project--
```

### 基本用法

```bash
# 分析示例文件
python -m src.main -f examples/sample.txt

# 分析自定义文件，显示前 15 个高频词
python -m src.main -f examples/sample.txt -n 15

# 指定输出报告路径（默认在输入文件同目录下）
python -m src.main -f examples/sample.txt -o my_report.txt

# 不排除停用词（即统计所有词）
python -m src.main -f examples/sample.txt --no-stopwords

# 过滤掉长度小于 3 的短词
python -m src.main -f examples/sample.txt --min-length 3

# 不生成报告文件（仅控制台输出）
python -m src.main -f examples/sample.txt --no-report
```

### 运行效果示例

```
========================================================
  简易文本文件分析工具
========================================================

📄 文件: D:\code\...\examples\sample.txt
🔤 编码: utf-8

📊  总行数:     26
📊  非空行数:   22
📊  字符数(含空格): 1177
📊  字符数(不含空格): 974
📊  总单词数:     224
📊  排除停用词后: 113
📊  不重复单词数: 114

🏆  高频词 Top 10 （已排除停用词）
────────────────────────────────────────
   1. Python               17  ██████████████████████████████
   2. developers            3  █████
   3. amazing               2  ███
   4. simple                2  ███
   5. language              2  ███
   6. knowledge             2  ███
   7. readability           2  ███
   8. coding                2  ███
   9. data                  2  ███
  10. discover              2  ███

✅ 统计报告已保存至: D:\code\...\examples\sample_report.txt
```

---

## 📁 项目结构

```
cetraining-2026-project--/
├── README.md                  # 项目说明文档（中文）
├── requirements.txt           # 依赖清单（本项目无需第三方依赖）
├── src/
│   ├── __init__.py            # 包初始化
│   ├── main.py                # 命令行入口（argparse 参数解析）
│   ├── analyzer.py            # 核心分析模块（TextAnalyzer 类）
│   └── stopwords.py           # 停用词模块（150+ 英文停用词）
├── tests/
│   ├── __init__.py
│   └── test_analyzer.py       # 单元测试（14 个测试用例）
└── examples/
    └── sample.txt             # 示例文本文件
```

---

## 📚 模块说明

### `src/analyzer.py` — 核心分析模块
`TextAnalyzer` 类提供了完整的文本分析功能：

| 方法 | 说明 |
|------|------|
| `read_file()` | 读取文件内容（自动编码检测 + 缓存） |
| `count_lines()` | 统计总行数 |
| `count_non_empty_lines()` | 统计非空行数 |
| `count_words(ignore_stop_words)` | 统计单词数 |
| `count_unique_words(ignore_stop_words)` | 统计不重复单词数 |
| `count_chars(include_spaces)` | 统计字符数 |
| `word_frequency(top_n, ...)` | 词频统计，返回 `[(word, count), ...]` |
| `full_report(top_n)` | 生成完整统计报告（字典格式） |
| `generate_report(output_path, ...)` | 生成格式化报告文件 |

### `src/stopwords.py` — 停用词模块
- 内置 150+ 常见英文停用词（冠词、代词、介词、连词、常见动词等）
- 支持运行时动态添加自定义停用词：`add_stop_words(["word1", "word2"])`
- 停用词过滤默认**开启**，可通过 `--no-stopwords` 关闭

### `src/main.py` — 命令行入口
基于 `argparse` 的命令行界面：

| 参数 | 说明 |
|------|------|
| `-f, --file PATH` | **必需** 指定要分析的文本文件 |
| `-o, --output FILE` | 报告输出路径（可选） |
| `-n, --top N` | 展示前 N 个高频词，默认 10 |
| `--encoding ENC` | 指定文件编码，默认 utf-8 |
| `--no-stopwords` | 不排除停用词 |
| `--no-report` | 不生成报告文件 |
| `--min-length N` | 最小单词长度，默认 1 |

---

## 🧪 运行测试

```bash
# 运行所有测试
python -m unittest discover tests -v

# 单独运行测试文件
python -m unittest tests.test_analyzer -v
```

---

## 🧠 涉及知识点

本项目适合 Python 初学者练习以下核心概念：

| 知识点 | 对应实现 |
|--------|----------|
| **字符串处理** | 正则提取单词、大小写转换、空白字符过滤 |
| **字典 / 哈希表** | `Counter` 词频统计、停用词 `set` 查找 |
| **文件读写** | `open()` 读取文件、写入报告、编码处理 |
| **排序** | `Counter.most_common()` 按频次降序排列 |
| **命令行参数** | `argparse` 解析用户输入 |
| **异常处理** | 文件不存在、编码错误等异常捕获 |
| **单元测试** | `unittest` 框架、临时文件测试 |
| **模块化设计** | 按职责分模块、面向对象设计 |

---

## 📄 License

MIT
