"""
核心分析模块 —— 提供文本文件的读取与统计分析功能。

支持的统计指标：
    - 行数 (lines)
    - 单词数 (words)
    - 字符数 (characters)
    - 词频统计 (word frequency)
"""

import os
import re
from collections import Counter
from typing import Optional

from src.stopwords import get_stop_words


class TextAnalyzer:
    """简易文本文件分析器。"""

    # 正则：匹配纯字母单词（至少一个字母，允许内部连字符）
    WORD_PATTERN = re.compile(r"[A-Za-z]+(?:[-'][A-Za-z]+)*")

    def __init__(self, filepath: str, encoding: str = "utf-8"):
        """
        参数:
            filepath: 文本文件路径
            encoding: 文件编码（默认 utf-8）
        """
        self.filepath = filepath
        self.encoding = encoding
        self._content: Optional[str] = None

    # ── 文件读取 ──────────────────────────────────────────────

    def read_file(self) -> str:
        """读取文件内容并缓存。"""
        if self._content is not None:
            return self._content

        if not os.path.exists(self.filepath):
            raise FileNotFoundError(f"文件未找到: {self.filepath}")

        try:
            with open(self.filepath, "r", encoding=self.encoding) as f:
                self._content = f.read()
        except UnicodeDecodeError:
            # 如果 utf-8 失败，尝试常见中文编码
            try:
                with open(self.filepath, "r", encoding="gbk") as f:
                    self._content = f.read()
                self.encoding = "gbk"
            except UnicodeDecodeError:
                with open(self.filepath, "r", encoding="latin-1") as f:
                    self._content = f.read()
                self.encoding = "latin-1"

        return self._content

    # ── 统计方法 ──────────────────────────────────────────────

    def count_lines(self) -> int:
        """统计文件总行数（包括空行）。"""
        content = self.read_file()
        if not content:
            return 0
        lines = content.splitlines()
        return len(lines)

    def count_non_empty_lines(self) -> int:
        """统计非空行数。"""
        content = self.read_file()
        return sum(1 for line in content.splitlines() if line.strip())

    def count_words(self, ignore_stop_words: bool = False) -> int:
        """统计单词总数（可选排除停用词）。

        参数:
            ignore_stop_words: 为 True 时排除停用词
        """
        content = self.read_file()
        words = self.WORD_PATTERN.findall(content.lower())
        if ignore_stop_words:
            stop = get_stop_words()
            words = [w for w in words if w not in stop]
        return len(words)

    def count_unique_words(self, ignore_stop_words: bool = False) -> int:
        """统计不重复单词数。"""
        content = self.read_file()
        words = self.WORD_PATTERN.findall(content.lower())
        if ignore_stop_words:
            stop = get_stop_words()
            words = [w for w in words if w not in stop]
        return len(set(words))

    def count_chars(self, include_spaces: bool = True) -> int:
        """统计字符数。

        参数:
            include_spaces: 是否计入空白字符（空格、换行、制表符等）
        """
        content = self.read_file()
        if include_spaces:
            return len(content)
        return sum(1 for ch in content if not ch.isspace())

    def word_frequency(
        self,
        top_n: Optional[int] = 10,
        ignore_stop_words: bool = True,
        min_length: int = 1,
    ) -> list[tuple[str, int]]:
        """统计词频并返回前 top_n 高频词。

        参数:
            top_n:            返回前 N 个高频词；None 表示返回全部
            ignore_stop_words: 是否排除停用词
            min_length:        最小单词长度（过滤过短的词）

        返回:
            [(单词, 出现次数), ...] 按频次降序排列
        """
        content = self.read_file()
        words = self.WORD_PATTERN.findall(content.lower())

        # 过滤停用词
        if ignore_stop_words:
            stop = get_stop_words()
            words = [w for w in words if w not in stop]

        # 过滤短词
        words = [w for w in words if len(w) >= min_length]

        counter = Counter(words)
        return counter.most_common(top_n)

    def full_report(self, top_n: int = 10) -> dict:
        """生成完整的统计报告（字典格式）。"""
        content = self.read_file()
        total_words = self.count_words(ignore_stop_words=False)
        total_words_ns = self.count_words(ignore_stop_words=True)
        freq = self.word_frequency(top_n=top_n, ignore_stop_words=True)

        return {
            "文件名": os.path.basename(self.filepath),
            "文件路径": os.path.abspath(self.filepath),
            "文件编码": self.encoding,
            "总行数": self.count_lines(),
            "非空行数": self.count_non_empty_lines(),
            "总字符数（含空格）": self.count_chars(include_spaces=True),
            "总字符数（不含空格）": self.count_chars(include_spaces=False),
            "总单词数": total_words,
            "排除停用词后的单词数": total_words_ns,
            "不重复单词数": self.count_unique_words(ignore_stop_words=False),
            "高频词（前 {}）".format(top_n): dict(freq),
        }

    # ── 报告生成 ──────────────────────────────────────────────

    def generate_report(
        self,
        output_path: str,
        top_n: int = 10,
        ignore_stop_words: bool = True,
    ) -> str:
        """生成词频统计报告并写入文件。

        参数:
            output_path:      输出文件路径
            top_n:            报告展示的高频词数量
            ignore_stop_words: 是否排除停用词

        返回:
            写入的文件路径
        """
        report = self.full_report(top_n=top_n)

        lines = [
            "=" * 56,
            "  简易文本文件分析工具 —— 统计报告",
            "=" * 56,
            "",
            f"📄 文件:         {report['文件名']}",
            f"📂 路径:         {report['文件路径']}",
            f"🔤 编码:         {report['文件编码']}",
            "",
            "─" * 56,
            "📊 基本统计",
            "─" * 56,
            f"  总行数:            {report['总行数']}",
            f"  非空行数:          {report['非空行数']}",
            f"  总字符数（含空格）: {report['总字符数（含空格）']}",
            f"  总字符数（不含空格）: {report['总字符数（不含空格）']}",
            f"  总单词数:          {report['总单词数']}",
            f"  排除停用词后单词数: {report['排除停用词后的单词数']}",
            f"  不重复单词数:      {report['不重复单词数']}",
            "",
            "─" * 56,
            f"🏆 高频词 Top {top_n}{'（已排除停用词）' if ignore_stop_words else ''}",
            "─" * 56,
        ]

        for rank, (word, count) in enumerate(
            self.word_frequency(top_n=top_n, ignore_stop_words=ignore_stop_words),
            start=1,
        ):
            # 条形图：用 █ 块可视化相对频率
            max_count = max(c for _, c in self.word_frequency(top_n=1, ignore_stop_words=ignore_stop_words))
            bar_length = int((count / max_count) * 30) if max_count > 0 else 0
            bar = "█" * bar_length
            lines.append(f"  {rank:>3}. {word:<20} {count:>6}  {bar}")

        lines.extend([
            "",
            "─" * 56,
            "  报告生成时间: 2025-01-01 00:00:00",
            "=" * 56,
        ])

        # 写入时间戳（使用实际当前时间）
        from datetime import datetime
        lines[-2] = f"  报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"

        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return output_path
