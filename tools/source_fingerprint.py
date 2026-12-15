#!/usr/bin/env python3
"""Deterministic digest of the LaTeX source inputs used for a compiled book.

This is a provenance check, not a claim of PDF equivalence or mathematical review.
Exclude generated main.pdf, QA metadata and transient LaTeX build files.
Include all TeX/style/bibliography and graphic assets, including PDFs used as
figures. Changes after compilation must invalidate promotion.
"""
import hashlib
from pathlib import Path

SOURCE_SUFFIXES = {
    ".tex", ".sty", ".cls", ".bib", ".bst",
    ".png", ".jpg", ".jpeg", ".pdf", ".eps", ".svg", ".webp",
}


def fingerprint_source(folder):
    root = Path(folder).resolve()
    if not (root / "main.tex").is_file():
        raise ValueError("missing main.tex")
    paths = []
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if relative.as_posix() == "main.pdf":
            continue
        if path.suffix.lower() not in SOURCE_SUFFIXES and "figures" not in relative.parts:
            continue
        if not path.resolve().is_relative_to(root):
            raise ValueError("source asset escapes package: " + relative.as_posix())
        paths.append(path)
    digest = hashlib.sha256()
    for path in sorted(paths, key=lambda p: p.relative_to(root).as_posix()):
        relative = path.relative_to(root).as_posix().encode("utf-8")
        digest.update(len(relative).to_bytes(4, "big"))
        digest.update(relative)
        digest.update(path.stat().st_size.to_bytes(8, "big"))
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
    return digest.hexdigest()
