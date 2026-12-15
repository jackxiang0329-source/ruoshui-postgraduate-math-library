#!/usr/bin/env python3
"""Give every numerical chapter TeX file a descriptive name from its real heading.

Only renames files and rewrites references; original TeX body is never modified.
Idempotent: names already containing a descriptive suffix are left unchanged.
"""
from __future__ import annotations
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOKS = ROOT / "books"

def title_for(path: Path) -> str:
    data = path.read_text(encoding="utf-8-sig")
    found = re.search(r"\\(?:section|chapter)(?:\[[^\]]*\])?\{([^}\n]+)\}", data)
    if found:
        return found.group(1)
    source = re.search(r"(?:SOURCE|来源旧路径)[^\n]*[/\\]([^/\\\n]+)\.tex", data)
    if source:
        return source.group(1)
    # Source is unidentified; do not invent a subject.
    return "章节主题待核验"

def filename_title(title: str) -> str:
    title = re.sub(r"\\(?:quad|qquad|hspace\{[^}]+\})", " ", title)
    title = re.sub(r"\\[A-Za-z]+", "", title)
    title = re.sub(r"[{}$%#&^~<>:\"|?*]", "", title)
    title = re.sub(r"[:：/\\,，。·—–（）()【】\[\]\s]+", "-", title)
    title = re.sub(r"-+", "-", title).strip("-")
    return (title[:56].rstrip("-") or "章节主题待核验")

def main() -> None:
    changes: list[tuple[Path,Path]] = []
    for chapter in sorted(BOOKS.glob("*/chapters/[0-9][0-9][0-9].tex")):
        n = chapter.stem
        name = f"{n}-{filename_title(title_for(chapter))}.tex"
        target = chapter.with_name(name)
        if target.exists():
            if target.read_bytes() == chapter.read_bytes():
                # Duplicate chapter re-added by an import; keep the named copy.
                chapter.unlink()
            else:
                # Different contents with identical headings must not overwrite.
                version = 2
                while target.exists():
                    target = chapter.with_name(f"{n}-{filename_title(title_for(chapter))}-补录{version}.tex")
                    version += 1
        changes.append((chapter, target))

    for old, new in changes:
        if old.exists():
            old.rename(new)

    # Replace exact references wherever repository text includes them.
    by_book: dict[Path,list[tuple[Path,Path]]] = {}
    for old, new in changes:
        by_book.setdefault(old.parents[1], []).append((old,new))
    for book, items in by_book.items():
        for doc in list(book.rglob("*.tex")) + list(book.rglob("*.md")):
            if doc.parent.name == "chapters":
                continue
            original = doc.read_text(encoding="utf-8-sig")
            updated = original
            for old,new in items:
                updated = updated.replace(f"chapters/{old.name}", f"chapters/{new.name}")
                updated = updated.replace(f"chapters\\{old.name}", f"chapters\\{new.name}")
                updated = updated.replace(f"chapters/{old.stem}}}", f"chapters/{new.stem}}}")
            if updated != original:
                doc.write_text(updated,encoding="utf-8")
    # Also preserve easy browsing of chapter names by topic.
    lines=["# 章节文件内容索引", "", "文件名格式：`三位序号-实际章节标题.tex`。章节文件正文未作改动。", ""]
    for book in sorted(BOOKS.iterdir()):
        if not book.is_dir() or not (book / "chapters").is_dir():
            continue
        lines.extend((f"## {book.name}", ""))
        for item in sorted((book / "chapters").glob("*.tex")):
            lines.append(f"- [`{item.name}`](../books/{book.name}/chapters/{item.name})")
        lines.append("")
    (ROOT/"docs"/"chapter-index.md").write_text("\n".join(lines),encoding="utf-8")
    print(f"Renamed {len(changes)} chapter files")
    for old,new in changes:
        print(f"{old.relative_to(ROOT)} -> {new.name}")

if __name__ == "__main__":
    main()
