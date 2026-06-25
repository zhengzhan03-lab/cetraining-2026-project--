#!/usr/bin/env python3
"""
简易文本文件分析工具 —— 命令行入口。

用法:
    python -m src.main -f <文件路径> [选项]

示例:
    python -m src.main -f examples/sample.txt
    python -m src.main -f examples/sample.txt -o report.txt -n 15 --no-stopwords
    python -m src.main -f examples/sample.txt --no-report
"""

import argparse
import sys
import os

# 将项目根目录加入 sys.path，确保可以直接运行
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.analyzer import TextAnalyzer


# ── 终端编码兼容 ──────────────────────────────────────────
# Windows 终端（GBK）无法打印 emoji，自动降级为 ASCII 字符
_STDOUT_ENCODING = sys.stdout.encoding.lower() if sys.stdout.encoding else ""


def _emoji(emoji: str, fallback: str) -> str:
    """如果终端不支持 UTF-8，返回 fallback 替代字符。"""
    return emoji if "utf" in _STDOUT_ENCODING else fallback


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """解析命令行参数。"""
    parser = argparse.ArgumentParser(
        prog="text-analyzer",
        description="简易文本文件分析工具 —— 统计行数、单词数、字符数及词频",
        epilog="示例: python -m src.main -f examples/sample.txt -o report.txt",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "-f", "--file",
        dest="filepath",
        required=True,
        metavar="PATH",
        help="指定要分析的文本文件路径（必需参数）",
    )

    parser.add_argument(
        "-o", "--output",
        dest="output",
        default=None,
        metavar="FILE",
        help="词频统计报告输出路径（默认自动生成在输入文件同目录下）",
    )

    parser.add_argument(
        "-n", "--top",
        dest="top_n",
        type=int,
        default=10,
        metavar="N",
        help="展示前 N 个高频词（默认: 10）",
    )

    parser.add_argument(
        "--encoding",
        dest="encoding",
        default="utf-8",
        metavar="ENCODING",
        help="文件编码（默认: utf-8，失败时自动尝试 gbk / latin-1）",
    )

    parser.add_argument(
        "--no-stopwords",
        dest="ignore_stop_words",
        action="store_false",
        help="不排除停用词（默认排除）",
    )

    parser.add_argument(
        "--no-report",
        dest="generate_report",
        action="store_false",
        help="不生成词频统计报告文件",
    )

    parser.add_argument(
        "--min-length",
        dest="min_length",
        type=int,
        default=1,
        metavar="N",
        help="最小单词长度（过滤过短单词，默认: 1）",
    )

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """主入口函数。

    返回:
        0 表示成功，1 表示出错
    """
    args = parse_args(argv)

    # ── 文件存在性检查 ────────────────────────────────────
    if not os.path.isfile(args.filepath):
        print(f"[错误] 文件不存在: {args.filepath}", file=sys.stderr)
        return 1

    # ── 初始化分析器 ──────────────────────────────────────
    try:
        analyzer = TextAnalyzer(args.filepath, encoding=args.encoding)
    except Exception as e:
        print(f"[错误] 无法打开文件: {e}", file=sys.stderr)
        return 1

    # ── 执行分析并输出 ────────────────────────────────────
    try:
        content = analyzer.read_file()
    except Exception as e:
        print(f"[错误] 读取文件失败: {e}", file=sys.stderr)
        return 1

    print("=" * 56)
    print("  简易文本文件分析工具")
    print("=" * 56)
    print(f"\n{_emoji('📄', '[FILE]')} 文件: {os.path.abspath(args.filepath)}")
    print(f"{_emoji('🔤', '[ENC]')} 编码: {analyzer.encoding}")
    print()

    # 行数
    total_lines = analyzer.count_lines()
    non_empty_lines = analyzer.count_non_empty_lines()
    print(f"{_emoji('📊', ' *')}  总行数:     {total_lines}")
    print(f"{_emoji('📊', ' *')}  非空行数:   {non_empty_lines}")

    # 字符数
    chars_with = analyzer.count_chars(include_spaces=True)
    chars_without = analyzer.count_chars(include_spaces=False)
    print(f"{_emoji('📊', ' *')}  字符数(含空格): {chars_with}")
    print(f"{_emoji('📊', ' *')}  字符数(不含空格): {chars_without}")

    # 单词数
    total_words = analyzer.count_words(ignore_stop_words=False)
    words_no_stop = analyzer.count_words(ignore_stop_words=True)
    unique_words = analyzer.count_unique_words(ignore_stop_words=False)
    print(f"{_emoji('📊', ' *')}  总单词数:     {total_words}")
    print(f"{_emoji('📊', ' *')}  排除停用词后: {words_no_stop}")
    print(f"{_emoji('📊', ' *')}  不重复单词数: {unique_words}")
    print()

    # 词频
    stop_label = "（已排除停用词）" if args.ignore_stop_words else ""
    print(f"{_emoji('🏆', '[TOP]')} 高频词 Top {args.top_n} {stop_label}")
    print("-" * 40)

    freq_list = analyzer.word_frequency(
        top_n=args.top_n,
        ignore_stop_words=args.ignore_stop_words,
        min_length=args.min_length,
    )

    if not freq_list:
        print("  （无结果）")
    else:
        # 计算最大频次用于可视化条长度
        max_count = freq_list[0][1]
        for rank, (word, count) in enumerate(freq_list, start=1):
            bar_len = int((count / max_count) * 30) if max_count > 0 else 0
            bar = "█" * bar_len
            print(f"  {rank:>3}. {word:<20} {count:>6}  {bar}")

    print()

    # ── 生成报告文件 ──────────────────────────────────────
    if args.generate_report:
        output_path = args.output or _default_output_path(args.filepath)
        try:
            result = analyzer.generate_report(
                output_path=output_path,
                top_n=args.top_n,
                ignore_stop_words=args.ignore_stop_words,
            )
            print(f"{_emoji('✅', '[OK]')} 统计报告已保存至: {os.path.abspath(result)}")
        except Exception as e:
            print(f"[错误] 生成报告文件失败: {e}", file=sys.stderr)
            return 1

    return 0


def _default_output_path(filepath: str) -> str:
    """生成默认输出文件路径。"""
    base, _ = os.path.splitext(filepath)
    return f"{base}_report.txt"


if __name__ == "__main__":
    sys.exit(main())
