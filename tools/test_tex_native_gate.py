"""Reject screenshot-as-LaTeX while allowing source text and editable TikZ."""
import tempfile
import unittest
from pathlib import Path
from tex_native_gate import active_tex, embedded_graphics, inspect_package, inspect_root


class TexNativeGateTests(unittest.TestCase):
    def test_chinese_math_passes(self):
        self.assertEqual(embedded_graphics(
            r"\section{数学二真题} $\lim_{x\to0}\frac{\sin x}{x}=1$"), [])

    def test_editable_tikz_passes(self):
        self.assertEqual(embedded_graphics(
            r"\begin{tikzpicture}\draw (0,0)--(1,1);\end{tikzpicture}"
            r"\begin{axis}\addplot{x^2};\end{axis}"), [])

    def test_png_embedding_fails(self):
        self.assertIn(r"\includegraphics", embedded_graphics(
            r"\includegraphics[width=\textwidth]{page001.png}"))

    def test_pdf_page_inclusion_fails(self):
        self.assertIn(r"\includepdf", embedded_graphics(
            r"\includepdf[pages=-]{original.pdf}"))

    def test_external_vector_picture_inclusion_fails(self):
        self.assertIn(r"\pgfimage", embedded_graphics(
            r"\pgfimage{original-page.svg}"))

    def test_commented_out_images_allowed(self):
        self.assertEqual(embedded_graphics(
            "% \\includegraphics{scan.jpg}\n\\section{真题}"), [])

    def test_escaped_percent_does_not_hide_image(self):
        self.assertEqual(len(embedded_graphics(
            r"\textbf{100\%} \includegraphics{page.jpg}")), 1)

    def test_double_backslash_before_percent_is_not_escaped(self):
        self.assertEqual(active_tex("\\\\%comment\n中文"), "\\\\\n中文")

    def test_markdown_image_rejected(self):
        self.assertIn("Markdown image", embedded_graphics(
            "![原卷图片](figures/page-1.png)"))

    def test_unused_raster_asset_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder/"main.tex").write_text(r"\section{中文原题}", encoding="utf-8")
            (folder/"scan.png").write_bytes(b"not-a-real-image")
            self.assertTrue(inspect_package(folder))

    def test_compiled_main_pdf_not_flagged(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder/"main.tex").write_text(r"\section{中文原题}", encoding="utf-8")
            (folder/"main.pdf").write_bytes(b"%PDF-")
            self.assertEqual(inspect_package(folder), [])

    def test_orphan_stage_image_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/"stage").mkdir()
            (root/"stage"/"scan.png").write_bytes(b"img")
            self.assertTrue(inspect_root(root))


if __name__ == "__main__":
    unittest.main()
