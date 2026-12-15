#!/usr/bin/env python3
"""Promote only compiled OCR packages; never publish raw, uncompiled drafts.

Run after `python tools/build_books.py --root stage/books`.
An absent/failed artifact is not a reason to destroy or modify existing books.
"""
import hashlib
import json
import shutil
from pathlib import Path
from source_fingerprint import fingerprint_source
from tex_native_gate import inspect_package
from ocr_policy import is_publishable_tier

STAGED = Path("stage/books")
DEST = Path("books")


def active_tex_inputs(master):
    r"""Extract active \input and \include paths, ignoring comments and escaped %.

    Conservative publication check, not a full TeX interpreter.
    """
    import re
    uncommented = []
    for line in master.splitlines():
        kept = []
        for char in line:
            if char == "%":
                backslashes = 0
                for prev in reversed(kept):
                    if prev != "\\":
                        break
                    backslashes += 1
                if backslashes % 2 == 0:
                    break
            kept.append(char)
        uncommented.append("".join(kept))
    pattern = re.compile(r"(?<!\\)\\(?:input|include)\s*\{\s*([^{}]+?)\s*\}")
    names = []
    for match in pattern.finditer("\n".join(uncommented)):
        name = match.group(1).strip()
        names.append(name if name.endswith(".tex") else name + ".tex")
    return names


def eligible(source):
    try:
        qa = json.loads((source / "qa.json").read_text("utf-8"))
        # A compiled PDF is not publishable if it was generated from a
        # different catalog entry or an older version of the original PDF.
        catalog = json.loads(Path("docs/book-catalog.json").read_text("utf-8"))
        matches = [b for b in catalog.get("books", [])
                   if b.get("id") == qa.get("id")]
        if len(matches) != 1:
            return False, "unknown or duplicated catalog book ID"
        book = matches[0]
        expected = Path(book.get("folder", "books/"+book["title"]+"/"+book["year"]+"/"+book["exam"])).relative_to("books")
        if source.resolve().relative_to(STAGED.resolve()) != expected:
            return False, "staged package directory differs from catalog"
        for key, field in (("title", "title"), ("year", "year"),
                           ("exam", "exam"), ("source", "original")):
            if qa.get(field) != book[key]:
                return False, "staged package metadata mismatch: " + field
        original = (Path.cwd() / book["source"]).resolve()
        if not original.is_relative_to(Path.cwd().resolve()) or not original.is_file():
            return False, "missing or unsafe catalog source PDF"
        source_hash = qa.get("source_sha256")
        if not isinstance(source_hash, str) or len(source_hash) != 64 or any(
                c not in "0123456789abcdef" for c in source_hash):
            return False, "missing or invalid original PDF SHA-256"
        original_digest = hashlib.sha256()
        with original.open("rb") as stream:
            for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
                original_digest.update(block)
        if original_digest.hexdigest() != source_hash:
            return False, "original PDF changed since OCR; refusing stale draft"
        native_issues = inspect_package(source)
        if native_issues:
            return False, "OCR pages embedded as image instead of editable TeX: " + "; ".join(native_issues[:4])
        pdf = source / "main.pdf"
        if qa.get("draft_complete") is not True:
            return False, "OCR draft not complete; refusing partial volume"
        if qa.get("chapter_structure_detected") is not True:
            return False, "unrecognized chapter structure; keep as draft"
        if qa.get("missing_figures", 0):
            return False, "OCR figure(s) unresolved"
        engine = qa.get("engine")
        if not isinstance(engine, str) or not engine.startswith("mineru-") or not is_publishable_tier(engine[len("mineru-"):]):
            return False, "only Basic/Standard model-backed OCR can pass publication gate"
        chapters = qa.get("chapters")
        if not isinstance(chapters, list) or not chapters:
            return False, "no complete chapter manifest"
        master = (source / "main.tex").read_text("utf-8") if (source / "main.tex").is_file() else ""
        expected_inputs = []
        for chapter in chapters:
            name = chapter.get("tex") if isinstance(chapter, dict) else None
            if not isinstance(name, str) or not name.endswith(".tex"):
                return False, "chapter conversion missing"
            target = (source / name).resolve()
            if not target.is_relative_to(source.resolve()) or not target.is_file():
                return False, "missing or unsafe chapter TeX: " + name[:100]
            expected_inputs.append(name)
        actual_inputs = active_tex_inputs(master)
        if len(expected_inputs) != len(set(expected_inputs)):
            return False, "duplicate chapter in QA manifest"
        if len(actual_inputs) != len(set(actual_inputs)):
            return False, "duplicate chapter input in master"
        if sorted(actual_inputs) != sorted(expected_inputs):
            return False, "active master inputs differ from chapter manifest"
        if qa.get("compiled") is not True or not (source / "main.tex").is_file():
            return False, "not compiled"
        # A PDF header and checksum do not prove that the book has pages.
        # The staged PyMuPDF audit must run BEFORE publication, and any
        # severe completeness flag keeps the draft out of books/.
        audit = qa.get("postcompile_qa")
        if not isinstance(audit, dict) or audit.get("method") != "sparse PDF text-layer sampling":
            return False, "missing pre-promotion PDF audit"
        if not isinstance(audit.get("flags"), list) or audit["flags"]:
            return False, "pre-promotion PDF audit has unresolved flags"
        if (not isinstance(audit.get("original_pages"), int)
                or audit["original_pages"] < 1
                or not isinstance(audit.get("compiled_pages"), int)
                or audit["compiled_pages"] < 1):
            return False, "pre-promotion PDF page counts unavailable"
        # A passing audit is only valid for the two PDF byte streams that
        # were actually inspected. Missing hashes are fail-closed.
        if audit.get("source_sha256") != source_hash:
            return False, "PDF audit original source fingerprint mismatch"
        if audit.get("compiled_pdf_sha256") != qa.get("compiled_pdf_sha256"):
            return False, "PDF audit compiled output fingerprint mismatch"
        compiled_source_hash = qa.get("compiled_source_sha256")
        if (not isinstance(compiled_source_hash, str) or len(compiled_source_hash) != 64
                or any(c not in "0123456789abcdef" for c in compiled_source_hash)):
            return False, "missing or invalid compiled source fingerprint"
        if fingerprint_source(source) != compiled_source_hash:
            return False, "LaTeX source or figures changed since compilation"
        if not pdf.is_file() or pdf.stat().st_size <= 1024:
            return False, "compiled PDF missing/too small"
        with pdf.open("rb") as stream:
            if stream.read(5) != b"%PDF-":
                return False, "invalid PDF header"
        if not qa.get("compiled_pdf_sha256"):
            return False, "missing compiled PDF fingerprint"
        digest = hashlib.sha256()
        with pdf.open("rb") as stream:
            for block in iter(lambda: stream.read(4 * 1024 * 1024), b""):
                digest.update(block)
        if digest.hexdigest() != qa["compiled_pdf_sha256"]:
            return False, "compiled PDF fingerprint mismatch"
        return True, ""
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return False, "invalid QA: " + str(exc)[:200]


def main():
    if not STAGED.is_dir():
        print("NO STAGED PACKAGES: keep existing books unchanged")
        return
    for source_qa in sorted(STAGED.rglob("qa.json")):
        source = source_qa.parent
        rel = source.relative_to(STAGED)
        ok, reason = eligible(source)
        if not ok:
            print("SKIP uncompiled/invalid package", rel, reason)
            continue
        target = DEST / rel
        if (target / ".source-lock").exists() or (target / ".reviewed-lock").exists():
            print("SKIP protected source package", rel)
            continue
        if (target / "qa.json").exists():
            try:
                old = json.loads((target / "qa.json").read_text("utf-8"))
                if old.get("verified") is True or str(old.get("status", "")).startswith("source_recovered"):
                    print("SKIP reviewed/recovered source", rel)
                    continue
            except (OSError, ValueError):
                print("SKIP invalid existing QA; preserve manual edits", rel)
                continue
        paths = [p for p in sorted(source.rglob("*")) if p.is_file()]
        # Treat ANY pre-existing file (including an untracked manual note,
        # symlink, or unrelated asset) as a protected package. A partial merge
        # would mix source versions even if no staged filename conflicts.
        # Empty directories are harmless and can receive a new package.
        if target.is_symlink() or (target.exists() and not target.is_dir()):
            print("SKIP non-directory or linked target package", rel)
            continue
        if target.is_dir() and any(target.rglob("*")):
            print("SKIP existing nonempty package; preserve all manual content", rel)
            continue
        copied = 0
        for path in paths:
            destination = target / path.relative_to(source)
            if destination.exists():
                continue
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, destination)
            copied += 1
        print("PROMOTED compiled package", rel, "new files", copied)


if __name__ == "__main__":
    main()
