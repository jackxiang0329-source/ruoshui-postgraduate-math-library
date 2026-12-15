"""No-PDF regression tests for Chinese text quality guard."""
import unittest
from pdf_quality import assess_extracted_text, normalize_text


class ChinesePdfTextGateTests(unittest.TestCase):
    def test_normalize_ignores_spacing_in_phrases(self):
        self.assertEqual(normalize_text("原 题\n1"), "原题1")

    def test_chinese_exercise_pages_pass(self):
        result = assess_extracted_text([
            "张宇数学二 原题1。说明与解答，中文排版必须可以被选取和搜索。",
            "原题2 独立解析：注意定义域与极限的计算，逐题核对中文。",
        ], True, ("原题", "独立解析"))
        self.assertTrue(result["passed"], result)

    def test_math_only_pages_do_not_pass_as_chinese_book(self):
        result = assess_extracted_text(["x^2+y^2=1", "lim f(x)=0"], True)
        self.assertFalse(result["passed"])
        self.assertIn("Chinese missing", " ".join(result["errors"]))

    def test_missing_chinese_page_fails_even_if_first_has_chinese(self):
        result = assess_extracted_text(["中文题目及详细解析解答中文测试说明。", "x+y=2"], True)
        self.assertFalse(result["passed"])

    def test_bad_unicode_replacement_fails(self):
        result = assess_extracted_text(["这是一道考研数学原题，提供完整解析 \ufffd 字符。"], True)
        self.assertFalse(result["passed"])

    def test_required_extraction_terms(self):
        result = assess_extracted_text(
            ["这是完整的一页中文数学练习文字，并包含一些说明。"], True, ("原题",))
        self.assertFalse(result["passed"])

    def test_no_han_required_for_english_math_pdf(self):
        self.assertTrue(assess_extracted_text(["Algebra and calculus"], False)["passed"])

    def test_empty_document_always_fails(self):
        self.assertFalse(assess_extracted_text([], False)["passed"])


if __name__ == "__main__":
    unittest.main()
