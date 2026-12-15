#!/usr/bin/env python3
"""OCR解析策略及覆盖率筛查回归测试（原九项测试保留）。"""
import unittest
from ocr_policy import coverage_stats, attempts, is_publishable_tier

class OCRCoverageTests(unittest.TestCase):
    def test_tiny_output_for_large_book_is_rejected(self):
        result = coverage_stats("第一章 极限\n" + "x" * 400, 500)
        self.assertFalse(result["passes_minimum_density_screen"])
        self.assertEqual(result["minimum_candidate_characters"], 15000)

    def test_reasonable_density_only_passes_screen_not_review(self):
        result = coverage_stats("数学公式" * 200, 20)
        self.assertTrue(result["passes_minimum_density_screen"])
        self.assertIn("does not prove", result["warning"])

    def test_image_links_alone_cannot_pass(self):
        links = "![diagram](" + "a" * 2000 + ".png)"
        result = coverage_stats(links, 1)
        self.assertFalse(result["passes_minimum_density_screen"])
        self.assertEqual(result["nonwhitespace_characters_excluding_image_links"], 0)

    def test_zero_page_document_is_invalid(self):
        with self.assertRaises(ValueError):
            coverage_stats("text", 0)


class MinerUPlanTests(unittest.TestCase):
    def test_cpu_default_tries_basic_before_flash(self):
        self.assertEqual([tier for tier, _, _ in attempts(False)],
                         ["basic", "flash"])

    def test_scanned_pages_use_ocr_not_native_text_fallback(self):
        self.assertTrue(all(mode == "ocr" for _, mode, _ in attempts(True)))

    def test_native_flash_text_is_never_publishable(self):
        self.assertEqual(attempts(False)[-1][:2], ("flash", "txt"))
        self.assertFalse(is_publishable_tier("flash"))
        self.assertFalse(is_publishable_tier("flash-txt"))

    def test_standard_requires_explicit_opt_in(self):
        self.assertEqual(attempts(True, enable_standard=True)[0][0], "standard")
        self.assertTrue(is_publishable_tier("standard"))

    def test_timeouts_fit_within_job_after_model_setup(self):
        self.assertLessEqual(sum(seconds for _, _, seconds in attempts(False)), 4500)
        self.assertLessEqual(sum(seconds for _, _, seconds in attempts(True, True)), 5700)
        self.assertTrue(is_publishable_tier("basic"))


if __name__ == "__main__":
    unittest.main()
