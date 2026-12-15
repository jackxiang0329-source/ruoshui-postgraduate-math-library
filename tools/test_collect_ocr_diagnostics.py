#!/usr/bin/env python3
"""Exercise failed-OCR reporting in an isolated temporary repository."""
import importlib.util
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("collect_ocr_diagnostics.py")
SPEC = importlib.util.spec_from_file_location("ocr_diagnostics", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class DiagnosticScriptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.old = (MODULE.ROOT, MODULE.STAGE, MODULE.CATALOG)
        self.addCleanup(self.restore)
        MODULE.ROOT = self.root
        MODULE.STAGE = self.root / "stage/books"
        MODULE.CATALOG = {"example": {"source": "pdf/example.pdf"}}
        self.qa = MODULE.STAGE / "example/2025/数学二/qa.json"
        self.qa.parent.mkdir(parents=True)

    def restore(self):
        MODULE.ROOT, MODULE.STAGE, MODULE.CATALOG = self.old

    def stage(self, compiled=False, complete=False, book_id="example",
              audit_flags=None):
        self.qa.write_text(json.dumps({
            "id": book_id, "status": "pandoc_partial_failed",
            "draft_complete": complete, "compiled": compiled,
            "source_sha256": "a" * 64,
            "compiled_pdf_sha256": "b" * 64 if compiled else None,
            "engine": "mineru-basic", "pages": 5,
            "detected_chapters": 3, "successful_tex_chapters": 2,
            "failed_tex_chapters": 1, "missing_figures": 0,
            "postcompile_qa": {
                "method": "sparse PDF text-layer sampling",
                "original_pages": 5, "compiled_pages": 6,
                "source_sha256": "a" * 64,
                "compiled_pdf_sha256": "b" * 64,
                "flags": audit_flags or []
            } if compiled else None,
            "notes": ["chapter 3 conversion failed"]
        }), "utf-8")

    def test_failed_conversion_reported_without_claiming_verification(self):
        self.stage()
        MODULE.main()
        dest = self.root / "reports/ocr-diagnostics/example.json"
        self.assertTrue(dest.is_file())
        result = json.loads(dest.read_text("utf-8"))
        self.assertFalse(result["human_verified"])
        self.assertFalse(result["draft_complete"])
        self.assertEqual(result["failed_tex_chapters"], 1)
        self.assertEqual(result["source"], "pdf/example.pdf")

    def test_clean_audit_but_no_promotion_is_still_reported(self):
        self.stage(compiled=True, complete=True)
        MODULE.main()
        dest = self.root / "reports/ocr-diagnostics/example.json"
        self.assertTrue(dest.is_file())
        result = json.loads(dest.read_text("utf-8"))
        self.assertFalse(result["promotion"]["published"])
        self.assertIn("publication gate rejected", result["promotion"]["reason"])

    def test_successfully_promoted_compiled_package_is_not_a_failure(self):
        self.stage(compiled=True, complete=True)
        content = b"%PDF-1.7\\nCompiled test fixture\\n"
        digest = hashlib.sha256(content).hexdigest()
        state = json.loads(self.qa.read_text("utf-8"))
        state["compiled_pdf_sha256"] = digest
        state["postcompile_qa"]["compiled_pdf_sha256"] = digest
        self.qa.write_text(json.dumps(state), "utf-8")
        target = self.root / "books/example/2025/数学二"
        target.mkdir(parents=True)
        (target / "qa.json").write_text(json.dumps(state), "utf-8")
        (target / "main.pdf").write_bytes(content)
        previous = MODULE.eligible
        MODULE.eligible = lambda source: (True, "")
        self.addCleanup(lambda: setattr(MODULE, "eligible", previous))
        MODULE.main()
        self.assertFalse((self.root / "reports/ocr-diagnostics/example.json").exists())

    def test_rejected_promotion_reason_is_retained_even_with_clean_audit(self):
        self.stage(compiled=True, complete=True)
        previous = MODULE.eligible
        MODULE.eligible = lambda source: (False, "chapter missing from master")
        self.addCleanup(lambda: setattr(MODULE, "eligible", previous))
        MODULE.main()
        result = json.loads((self.root / "reports/ocr-diagnostics/example.json").read_text("utf-8"))
        self.assertIn("chapter missing from master", result["promotion"]["reason"])

    def test_compiled_package_with_pdf_flags_is_reported(self):
        self.stage(compiled=True, complete=True,
                   audit_flags=["原件与成品页数比例异常"])
        MODULE.main()
        dest = self.root / "reports/ocr-diagnostics/example.json"
        self.assertTrue(dest.is_file())
        result = json.loads(dest.read_text("utf-8"))
        self.assertFalse(result["human_verified"])
        self.assertEqual(len(result["prepublication_pdf_audit"]["flags"]), 1)

    def test_compiled_complete_with_stale_audit_is_diagnosed(self):
        self.stage(compiled=True, complete=True)
        state = json.loads(self.qa.read_text("utf-8"))
        state["postcompile_qa"]["compiled_pdf_sha256"] = "0" * 64
        self.qa.write_text(json.dumps(state), "utf-8")
        MODULE.main()
        dest = self.root / "reports/ocr-diagnostics/example.json"
        self.assertTrue(dest.is_file())
        result = json.loads(dest.read_text("utf-8"))
        self.assertTrue(result["compiled"])
        self.assertFalse(result["human_verified"])

    def test_compiled_complete_without_audit_fingerprints_is_diagnosed(self):
        self.stage(compiled=True, complete=True)
        state = json.loads(self.qa.read_text("utf-8"))
        state["postcompile_qa"].pop("source_sha256")
        state["postcompile_qa"].pop("compiled_pdf_sha256")
        self.qa.write_text(json.dumps(state), "utf-8")
        MODULE.main()
        self.assertTrue((self.root / "reports/ocr-diagnostics/example.json").is_file())

    def test_unknown_id_is_not_written(self):
        self.stage(book_id="unlisted")
        MODULE.main()
        self.assertFalse((self.root / "reports/ocr-diagnostics/unlisted.json").exists())


if __name__ == "__main__":
    unittest.main()
