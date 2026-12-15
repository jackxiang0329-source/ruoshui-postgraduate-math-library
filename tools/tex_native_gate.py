#!/usr/bin/env python3
"""Enforce native, editable LaTeX; screenshots must not substitute for questions.

This checks source format, not mathematical correctness or PDF fidelity.
Schematics must be coded in TikZ/PGFPlots, not embedded page images.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXTERNAL_COMMAND = re.compile(
    r"(?<!\\)\\(?:includegraphics|includepdf|pgfimage|epsfig|psfig|"
    r"epsfbox|includestandalone|pdfximage)\*?(?=\s|\[|\{|\b)"
)
MARKDOWN_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
PICTURE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp",
                      ".tif", ".tiff", ".gif", ".svg", ".eps"}


def active_tex(source: str) -> str:
    """Remove comments, respecting escaped percent signs."""
    lines = []
    for line in source.splitlines():
        current = []
        for char in line:
            if char == "%":
                count = 0
                for previous in reversed(current):
                    if previous != "\\":
                        break
                    count += 1
                if count % 2 == 0:
                    break
            current.append(char)
        lines.append("".join(current))
    return "\n".join(lines)


def embedded_graphics(source: str) -> list[str]:
    content = active_tex(source)
    result = [m.group() for m in EXTERNAL_COMMAND.finditer(content)]
    if MARKDOWN_IMAGE.search(content):
        result.append("Markdown image")
    return result


def inspect_package(folder: Path) -> list[str]:
    """Report editable-source violations; never modify any user files."""
    errors = []
    if not folder.is_dir():
        return errors
    for file in sorted(folder.rglob("*")):
        if not file.is_file():
            continue
        rel = file.relative_to(folder).as_posix()
        if file.suffix.lower() == ".tex":
            try:
                calls = embedded_graphics(file.read_text(encoding="utf-8"))
            except UnicodeError:
                errors.append(rel + ": invalid UTF-8 TeX")
                continue
            if calls:
                errors.append(rel + ": external page/image embedding: " +
                              ", ".join(calls[:8]))
        elif file.suffix.lower() in PICTURE_EXTENSIONS:
            errors.append(rel + ": external image asset instead of editable TikZ/PGFPlots")
        elif file.suffix.lower() == ".pdf" and rel != "main.pdf":
            errors.append(rel + ": external PDF page asset instead of editable TeX")
    return errors


def inspect_root(root: Path) -> dict[str, list[str]]:
    if not root.is_dir():
        return {}
    packages = [p.parent for p in sorted(root.rglob("main.tex"))]
    errors = {}
    for folder in packages:
        issues = inspect_package(folder)
        if issues:
            errors[folder.relative_to(root).as_posix()] = issues
    # OCR may have produced only page images without an entrypoint.
    for file in sorted(root.rglob("*")):
        if not file.is_file() or file.suffix.lower() not in PICTURE_EXTENSIONS:
            continue
        if not any(parent == file.parent or parent in file.parents for parent in packages):
            key = file.parent.relative_to(root).as_posix()
            errors.setdefault(key, []).append(file.name + ": orphan image-only OCR output")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="books", help="books or stage/books")
    args = parser.parse_args()
    source = (ROOT / args.root).resolve()
    if not source.is_relative_to(ROOT.resolve()):
        parser.error("--root must be inside the repository")
    violations = inspect_root(source)
    print(json.dumps({"root": args.root, "violations": violations},
                     ensure_ascii=False, indent=2))
    return int(bool(violations))


if __name__ == "__main__":
    raise SystemExit(main())
