#!/usr/bin/env python3
"""Persist unsuccessful OCR metadata without publishing uncompiled draft books.

Only diagnostics go into reports/. Raw draft Markdown and incomplete TeX stay
in the short-lived Actions artifact and are never represented as completed books.
"""
import hashlib
import json
from pathlib import Path
from merge_staged import eligible

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "stage/books"
CATALOG = {book["id"]: book for book in
           json.loads((ROOT / "docs/book-catalog.json").read_text("utf-8"))["books"]}


def _digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def promotion_state(source, state):
    """Check the actual promotion gate AND the committed destination.

    A clean-looking PDF audit alone cannot establish that the staged package
    passed chapter/source checks or was copied into books/. Never silently
    discard a failed promotion's diagnostics.
    """
    accepted, reason = eligible(source)
    if not accepted:
        return False, "publication gate rejected: " + reason
    rel = source.resolve().relative_to(STAGE.resolve())
    target = ROOT / "books" / rel
    target_qa = target / "qa.json"
    target_pdf = target / "main.pdf"
    if not target_qa.is_file() or not target_pdf.is_file():
        return False, "eligible staged package not present in books/ (possibly protected)"
    try:
        published = json.loads(target_qa.read_text("utf-8"))
        expected = state.get("compiled_pdf_sha256")
        if (not isinstance(expected, str) or len(expected) != 64
                or published.get("compiled_pdf_sha256") != expected
                or _digest(target_pdf) != expected):
            return False, "books/ contains a different or stale compiled PDF"
    except (OSError, ValueError, TypeError) as exc:
        return False, "could not validate promoted destination: " + str(exc)[:200]
    return True, "compiled OCR package promoted; mathematical review still pending"


def main():
    if not STAGE.is_dir():
        print("No staged OCR artifacts to diagnose")
        return
    count = 0
    for path in sorted(STAGE.rglob("qa.json")):
        try:
            state = json.loads(path.read_text("utf-8"))
        except (OSError, ValueError) as exc:
            print("Unparseable OCR QA:", path, exc)
            continue
        book_id = state.get("id")
        if book_id not in CATALOG:
            print("Unknown OCR package ID:", book_id)
            continue
        promoted, promotion_reason = promotion_state(path.parent, state)
        if promoted:
            continue
        audit = state.get("postcompile_qa")
        audit_flags = audit.get("flags", []) if isinstance(audit, dict) else []
        book = CATALOG[book_id]
        data = {
            "id": book_id, "source": book["source"],
            "status": state.get("status", "unknown"),
            "draft_complete": state.get("draft_complete") is True,
            "compiled": state.get("compiled") is True,
            "promotion": {"published": False, "reason": promotion_reason},
            "engine": state.get("engine"),
            "source_sha256": state.get("source_sha256"),
            "original_pages": state.get("pages"),
            "detected_chapters": state.get("detected_chapters"),
            "successful_tex_chapters": state.get("successful_tex_chapters"),
            "failed_tex_chapters": state.get("failed_tex_chapters"),
            "missing_figures": state.get("missing_figures"),
            "prepublication_pdf_audit": {
                "method": audit.get("method"),
                "original_pages": audit.get("original_pages"),
                "compiled_pages": audit.get("compiled_pages"),
                "flags": audit_flags,
                "source_sha256": audit.get("source_sha256"),
                "compiled_pdf_sha256": audit.get("compiled_pdf_sha256"),
            } if isinstance(audit, dict) else None,
            "notes": [str(x)[:1200] for x in state.get("notes", [])[:25]],
            "human_verified": False,
            "warning": "Diagnostic only; may have compiled, but not published or human-verified. Inspect the promotion gate separately."
        }
        dest = ROOT / "reports/ocr-diagnostics" / (book_id + ".json")
        dest.parent.mkdir(parents=True, exist_ok=True)
        content = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
        if not dest.exists() or dest.read_text("utf-8") != content:
            dest.write_text(content, "utf-8")
        count += 1
    print("OCR incomplete/failed package diagnostics:", count)


if __name__ == "__main__":
    main()
