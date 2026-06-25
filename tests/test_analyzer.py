"""单元测试 —— TextAnalyzer 核心功能。"""

import os
import tempfile
import unittest

from src.analyzer import TextAnalyzer


class TestTextAnalyzer(unittest.TestCase):
    """测试 TextAnalyzer 的各个统计方法。"""

    def setUp(self):
        """在每个测试前创建临时测试文件。"""
        self.tmpdir = tempfile.mkdtemp()
        self.simple_file = os.path.join(self.tmpdir, "simple.txt")
        self.empty_file = os.path.join(self.tmpdir, "empty.txt")

        # 简单测试内容（3行）
        self.simple_text = "Hello world! Hello Python.\nThis is a test.\n"
        with open(self.simple_file, "w", encoding="utf-8") as f:
            f.write(self.simple_text)

        # 空文件
        with open(self.empty_file, "w", encoding="utf-8") as f:
            f.write("")

    def tearDown(self):
        """清理临时目录及其中所有文件。"""
        for root, dirs, files in os.walk(self.tmpdir, topdown=False):
            for name in files:
                os.remove(os.path.join(root, name))
            for name in dirs:
                os.rmdir(os.path.join(root, name))
        os.rmdir(self.tmpdir)

    # ── 读取 ────────────────────────────────────────────

    def test_read_file(self):
        """测试文件读取。"""
        analyzer = TextAnalyzer(self.simple_file)
        content = analyzer.read_file()
        self.assertEqual(content, self.simple_text)

    def test_read_file_with_cache(self):
        """测试缓存：多次读取返回相同结果。"""
        analyzer = TextAnalyzer(self.simple_file)
        content1 = analyzer.read_file()
        content2 = analyzer.read_file()
        self.assertIs(content1, content2)

    def test_file_not_found(self):
        """测试文件不存在时抛出异常。"""
        analyzer = TextAnalyzer("/path/to/nonexistent/file.txt")
        with self.assertRaises(FileNotFoundError):
            analyzer.read_file()

    # ── 行数 ────────────────────────────────────────────

    def test_count_lines(self):
        """统计行数（包括空行）。"""
        analyzer = TextAnalyzer(self.simple_file)
        self.assertEqual(analyzer.count_lines(), 2)  # 2 行（末尾无空行）

    def test_count_lines_empty(self):
        """空文件行数为 0。"""
        analyzer = TextAnalyzer(self.empty_file)
        self.assertEqual(analyzer.count_lines(), 0)

    # ── 字符数 ──────────────────────────────────────────

    def test_count_chars_with_spaces(self):
        """字符数（含空格/换行）。"""
        analyzer = TextAnalyzer(self.simple_file)
        # "Hello world! Hello Python.\nThis is a test.\n" = 38 字符
        self.assertEqual(analyzer.count_chars(include_spaces=True), len(self.simple_text))

    def test_count_chars_without_spaces(self):
        """字符数（不含空格/换行）。"""
        analyzer = TextAnalyzer(self.simple_file)
        chars = analyzer.count_chars(include_spaces=False)
        # 不含空白
        expected = sum(1 for ch in self.simple_text if not ch.isspace())
        self.assertEqual(chars, expected)

    # ── 单词数 ──────────────────────────────────────────

    def test_count_words(self):
        """单词总数。"""
        analyzer = TextAnalyzer(self.simple_file)
        # Hello(1) world(2) Hello(3) Python(4) This(5) is(6) a(7) test(8)
        self.assertEqual(analyzer.count_words(ignore_stop_words=False), 8)

    def test_count_words_ignore_stopwords(self):
        """排除停用词后单词数。"""
        analyzer = TextAnalyzer(self.simple_file)
        # Hello world Hello Python test = 5（去掉 is / a / this）
        self.assertEqual(analyzer.count_words(ignore_stop_words=True), 5)

    # ── 不重复单词数 ────────────────────────────────────

    def test_count_unique_words(self):
        """不重复单词数。"""
        analyzer = TextAnalyzer(self.simple_file)
        # 不重复: Hello, world, Python, This, is, a, test = 7
        self.assertEqual(analyzer.count_unique_words(ignore_stop_words=False), 7)

    # ── 词频 ────────────────────────────────────────────

    def test_word_frequency_top(self):
        """高频词统计。"""
        # 用一段专门的文本：重复词
        freq_file = os.path.join(self.tmpdir, "freq.txt")
        text = "apple banana apple cherry apple banana date "
        with open(freq_file, "w") as f:
            f.write(text)

        analyzer = TextAnalyzer(freq_file)
        result = analyzer.word_frequency(top_n=2, ignore_stop_words=False)
        self.assertEqual(result, [("apple", 3), ("banana", 2)])

        os.remove(freq_file)

    def test_word_frequency_all(self):
        """top_n=None 返回全部。"""
        freq_file = os.path.join(self.tmpdir, "freq2.txt")
        text = "x y z x y x"
        with open(freq_file, "w") as f:
            f.write(text)

        analyzer = TextAnalyzer(freq_file)
        result = analyzer.word_frequency(top_n=None, ignore_stop_words=False)
        self.assertEqual(result, [("x", 3), ("y", 2), ("z", 1)])

        os.remove(freq_file)

    # ── 报告生成 ────────────────────────────────────────

    def test_generate_report(self):
        """生成报告文件并验证内容。"""
        output_file = os.path.join(self.tmpdir, "report.txt")
        analyzer = TextAnalyzer(self.simple_file)
        result = analyzer.generate_report(output_file)

        self.assertTrue(os.path.exists(result))
        with open(result, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("统计报告", content)
        self.assertIn("hello", content)

    # ── 编码回退 ────────────────────────────────────────

    def test_fallback_encoding(self):
        """测试编码回退机制（latin-1 可读任意字节）。"""
        odd_file = os.path.join(self.tmpdir, "odd.txt")
        # 写入 latin-1 无法识别的字节（但 utf-8 可能失败）
        with open(odd_file, "wb") as f:
            f.write(b"Hello\xffworld\n")

        analyzer = TextAnalyzer(odd_file, encoding="utf-8")
        content = analyzer.read_file()
        self.assertIn("Hello", content)
        os.remove(odd_file)


if __name__ == "__main__":
    unittest.main(verbosity=2)
