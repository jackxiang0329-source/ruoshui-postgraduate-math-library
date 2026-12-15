#!/usr/bin/env python3
"""Regression tests for the staged OCR publication gate (no external packages)."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from source_fingerprint import fingerprint_source

SCRIPT = Path(__file__).with_name("merge_staged.py")


class StagedPromotionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "stage/books/example"
        self.target = self.root / "books/example"
        self.source.mkdir(parents=True)
        (self.root / "docs").mkdir()
        (self.root / "pdf").mkdir()
        self.original = self.root / "pdf/example.pdf"
        self.original.write_bytes(b"%PDF-1.7\nOriginal PDF test fixture\n")
        (self.root / "docs/book-catalog.json").write_text(
            json.dumps({"books": [{"id": "example", "title": "example",
                                   "year": "2025", "exam": "数学二",
                                   "source": "pdf/example.pdf", "folder": "books/example"}]}, ensure_ascii=False),
            "utf-8")
        chapter = self.source / "chapters" / "高等数学" / "001.tex"
        chapter.parent.mkdir(parents=True)
        chapter.write_text("A sample chapter", "utf-8")
        (self.source / "main.tex").write_text(
            r"\documentclass{article}\begin{document}\input{chapters/001.tex}\end{document}", "utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def stage(self, compiled):
        pdf = b"%PDF-" + b"0" * 2048
        if compiled:
            (self.source / "main.pdf").write_bytes(pdf)
        qa = {"id": "example", "compiled": compiled, "verified": False,
              "title": "example", "year": "2025", "exam": "数学二",
              "original": "pdf/example.pdf",
              "source_sha256": hashlib.sha256(self.original.read_bytes()).hexdigest(),
              "draft_complete": True, "chapter_structure_detected": True,
              "missing_figures": 0, "engine": "mineru-basic",
              "chapters": [{"tex": "chapters/001.tex"}],
              "compiled_pdf_sha256": hashlib.sha256(pdf).hexdigest() if compiled else None,
              "compiled_source_sha256": fingerprint_source(self.source) if compiled else None,
              "postcompile_qa": {"method": "sparse PDF text-layer sampling",
                                 "original_pages": 2, "compiled_pages": 2,
                                 "source_sha256": hashlib.sha256(self.original.read_bytes()).hexdigest(),
                                 "compiled_pdf_sha256": hashlib.sha256(pdf).hexdigest(),
                                 "flags": [], "is_human_verified": False} if compiled else None}
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")

    def restamp_source(self):
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["compiled_source_sha256"] = fingerprint_source(self.source)
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")

    def run_merge(self):
        result = subprocess.run([sys.executable, str(SCRIPT)], cwd=self.root,
                                capture_output=True, text=True, check=True)
        return result.stdout

    def test_uncompiled_draft_never_published(self):
        self.stage(False)
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_compiled_package_published(self):
        self.stage(True)
        self.run_merge()
        self.assertTrue((self.target / "main.pdf").exists())
        self.assertTrue((self.target / "main.tex").exists())

    def test_existing_manual_edit_preserved_as_whole_package(self):
        self.stage(True)
        self.target.mkdir(parents=True)
        (self.target / "main.tex").write_text("manual revision", "utf-8")
        self.run_merge()
        self.assertEqual((self.target / "main.tex").read_text("utf-8"), "manual revision")
        self.assertFalse((self.target / "main.pdf").exists())

    def test_untracked_manual_note_protects_entire_existing_package(self):
        self.stage(True)
        self.target.mkdir(parents=True)
        (self.target / "handwritten-notes.md").write_text(
            "Do not overwrite or merge this package", "utf-8")
        self.run_merge()
        self.assertTrue((self.target / "handwritten-notes.md").exists())
        self.assertFalse((self.target / "main.pdf").exists())
        self.assertFalse((self.target / "main.tex").exists())

    def test_empty_target_directory_can_receive_compiled_package(self):
        self.stage(True)
        self.target.mkdir(parents=True)
        self.run_merge()
        self.assertTrue((self.target / "main.pdf").is_file())

    def test_pdf_fingerprint_mismatch_is_blocked(self):
        self.stage(True)
        (self.source / "main.pdf").write_bytes(b"%PDF-" + b"X" * 2048)
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_missing_prepublication_pdf_audit_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa.pop("postcompile_qa")
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_flagged_page_count_or_missing_content_blocks_publication(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["postcompile_qa"]["flags"].append("原件与成品页数比例异常")
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_stale_original_pdf_audit_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["postcompile_qa"]["source_sha256"] = "0" * 64
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_stale_compiled_pdf_audit_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["postcompile_qa"]["compiled_pdf_sha256"] = "0" * 64
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_audit_without_pdf_fingerprints_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["postcompile_qa"].pop("source_sha256")
        qa["postcompile_qa"].pop("compiled_pdf_sha256")
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_audit_without_page_counts_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["postcompile_qa"].pop("compiled_pages")
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_missing_chapter_tex_is_blocked(self):
        self.stage(True)
        (self.source / "chapters/001.tex").unlink()
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_missing_figure_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["missing_figures"] = 1
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_no_completeness_evidence_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        del qa["draft_complete"]
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_master_omitting_chapter_is_blocked(self):
        self.stage(True)
        (self.source / "main.tex").write_text("No input", "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_double_backslash_is_not_a_real_tex_input(self):
        self.stage(True)
        (self.source / "main.tex").write_text(
            r"\\input{chapters/001.tex}", "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_commented_chapter_input_is_blocked(self):
        self.stage(True)
        (self.source / "main.tex").write_text(
            "% " + r"\input{chapters/001.tex}" + "\n"
            + r"\documentclass{article}\begin{document}No chapter\end{document}",
            "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_duplicate_active_chapter_input_is_blocked(self):
        self.stage(True)
        command = r"\input{chapters/001.tex}"
        (self.source / "main.tex").write_text(command + "\n" + command, "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_unlisted_active_chapter_input_is_blocked(self):
        self.stage(True)
        (self.source / "main.tex").write_text(
            r"\input{chapters/001.tex}"
            + "\n" + r"\input{chapters/高等数学/002.tex}", "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_escaped_percent_does_not_comment_out_input(self):
        self.stage(True)
        (self.source / "main.tex").write_text(
            r"\% percent sign \input{chapters/001.tex}", "utf-8")
        self.restamp_source()  # Simulate compiling the changed TeX before promotion.
        self.run_merge()
        self.assertTrue((self.target / "main.pdf").exists())

    def test_input_without_tex_suffix_is_supported(self):
        self.stage(True)
        (self.source / "main.tex").write_text(
            r"\input{chapters/高等数学/001}", "utf-8")
        self.restamp_source()  # Simulate compiling the changed TeX before promotion.
        self.run_merge()
        self.assertTrue((self.target / "main.pdf").exists())

    def test_duplicate_chapter_in_manifest_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["chapters"].append(dict(qa["chapters"][0]))
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_missing_source_fingerprint_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa.pop("source_sha256")
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_source_pdf_changed_after_ocr_is_blocked(self):
        self.stage(True)
        self.original.write_bytes(b"%PDF-1.7\nReplaced source PDF\n")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_catalog_metadata_mismatch_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["exam"] = "数学一"
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_unrecognized_chapter_structure_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["chapter_structure_detected"] = False
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_missing_chapter_structure_evidence_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa.pop("chapter_structure_detected")
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_flash_text_layer_fallback_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["engine"] = "mineru-flash-txt"
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_flash_ocr_cannot_masquerade_as_full_math_ocr(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["engine"] = "mineru-flash"
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_unrecognized_model_tier_cannot_pass_promotion(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa["engine"] = "mineru-unknown"
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_tex_modified_after_compile_is_blocked(self):
        self.stage(True)
        (self.source / "chapters/001.tex").write_text(
            "Changed after compilation", "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_figure_modified_after_compile_is_blocked(self):
        figure = self.source / "figures" / "diagram.png"
        figure.parent.mkdir(parents=True)
        figure.write_bytes(b"initial image")
        self.stage(True)
        figure.write_bytes(b"changed image")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_missing_compiled_source_fingerprint_is_blocked(self):
        self.stage(True)
        qa = json.loads((self.source / "qa.json").read_text("utf-8"))
        qa.pop("compiled_source_sha256")
        (self.source / "qa.json").write_text(json.dumps(qa), "utf-8")
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_unchanged_external_figure_is_blocked(self):
        # Native-TeX publication gate forbids external raster images even
        # when their source fingerprint has not changed.
        figure = self.source / "figures" / "diagram.png"
        figure.parent.mkdir(parents=True)
        figure.write_bytes(b"initial image")
        self.stage(True)
        self.run_merge()
        self.assertFalse(self.target.exists())

    def test_absent_staging_is_noop(self):
        shutil = __import__("shutil")
        shutil.rmtree(self.root / "stage")
        self.assertIn("NO STAGED", self.run_merge())


if __name__ == "__main__":
    unittest.main()
