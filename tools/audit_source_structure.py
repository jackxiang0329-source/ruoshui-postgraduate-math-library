#!/usr/bin/env python3
"""Read-only catalog and recovered-source structural audit; NOT PDF verification.

Run: python3 tools/audit_source_structure.py
Optional: python3 tools/audit_source_structure.py --output reports/audit.json
Only --output writes a report. No QA verification flags are ever upgraded.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")
CHAPTER = re.compile(r"\\chapter(?:\[[^\]]*\])?\{")
BEGIN = re.compile(r"\\begin\{([^{}]+)\}")
END = re.compile(r"\\end\{([^{}]+)\}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", help="Optional JSON report path (relative to repository)")
    args = parser.parse_args()
    errors, warnings, packages = [], [], []
    catalog = json.loads((ROOT / "docs/book-catalog.json").read_text(encoding="utf-8"))
    books = catalog["books"]
    by_id = {book["id"]: book for book in books}
    authored = {item["folder"]: item for item in catalog.get("original_collections", [])}
    if len(by_id) != len(books):
        errors.append("Duplicate catalog IDs")
    for book in books:
        source = ROOT / book["source"]
        if not source.is_file():
            errors.append("Missing original PDF: " + book["source"])
    for qa_file in sorted((ROOT / "books").rglob("qa.json")):
        folder = qa_file.parent
        relative = folder.relative_to(ROOT).as_posix()
        try:
            qa = json.loads(qa_file.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            errors.append(relative + ": invalid QA: " + str(exc))
            continue
        book = by_id.get(qa.get("id"))
        if book is None:
            collection = authored.get(relative)
            if not collection or qa.get("id") != collection["id"] or not str(qa.get("book_type", "")).startswith("self_authored"):
                errors.append(relative + ": unknown book ID " + str(qa.get("id")))
                continue
        else:
            if relative != book.get("folder"):
                errors.append(relative + ": folder not canonical for " + book["id"])
            if book["source"] != qa.get("original", qa.get("source")):
                errors.append(relative + ": metadata mismatch source PDF")
            for key in ("year", "exam", "title"):
                if book[key] != qa.get(key):
                    errors.append(relative + ": metadata mismatch " + key)
        main_tex = folder / "main.tex"
        pdf = folder / "main.pdf"
        if qa.get("compiled") is True and not pdf.is_file():
            errors.append(relative + ": compiled=true without main.pdf")
        if qa.get("verified") is True and not pdf.is_file():
            warnings.append(relative + ": verified=true without compiled main.pdf")
        if pdf.is_file() and not main_tex.is_file():
            warnings.append(relative + ": main.pdf without main.tex")
        if not main_tex.is_file():
            packages.append({"id": qa["id"], "path": relative,
                             "status": qa.get("status"), "has_main_tex": False})
            continue
        content = main_tex.read_text(encoding="utf-8")
        referenced = set()
        for match in INPUT.finditer(content):
            name = match.group(1)
            target = (folder / (name if name.endswith(".tex") else name + ".tex")).resolve()
            if not target.is_relative_to(folder.resolve()) or not target.is_file():
                errors.append(relative + ": missing or unsafe input " + name)
            else:
                referenced.add(target.relative_to(folder).as_posix())
        indexed = qa.get("chapter_index", {})
        index_path = folder / indexed.get("path", "chapters/index.json")
        record = {"id": qa["id"], "path": relative, "status": qa.get("status"),
                  "has_main_tex": True, "compiled_pdf_present": pdf.is_file(),
                  "verified": qa.get("verified") is True, "main_input_files": sorted(referenced)}
        if index_path.is_file():
            try:
                chapters = json.loads(index_path.read_text(encoding="utf-8"))["chapters"]
                if indexed.get("count") is not None and indexed["count"] != len(chapters):
                    errors.append(relative + ": chapter_index.count mismatch")
                cache = {}
                prev_by_file = {}
                for number, chapter in enumerate(chapters, 1):
                    name = chapter.get("file", "")
                    path = (folder / name).resolve()
                    if not path.is_relative_to(folder.resolve()) or not path.is_file():
                        errors.append(relative + ": missing index file " + name)
                        continue
                    if path not in cache:
                        cache[path] = path.read_text(encoding="utf-8").split("\n")
                    lines = cache[path]
                    start, end = chapter.get("start_line"), chapter.get("end_line")
                    if not isinstance(start, int) or not isinstance(end, int) or not (
                        1 <= start <= end <= len(lines)
                    ):
                        errors.append(relative + ": invalid chapter range " + str(number))
                        continue
                    if start <= prev_by_file.get(name, 0):
                        errors.append(relative + ": overlapping chapter range " + str(number))
                    prev_by_file[name] = end
                    heading = "\n".join(lines[start - 1:min(start + 8, len(lines))])
                    if not CHAPTER.search(heading):
                        warnings.append(relative + ": chapter heading not near index " + str(number))
                record["indexed_chapters"] = len(chapters)
                record["chapter_commands"] = sum(len(CHAPTER.findall("\n".join(v)))
                                                 for v in cache.values())
                if record["chapter_commands"] != len(chapters):
                    warnings.append(relative + ": index count differs from TeX chapter commands")
            except (OSError, ValueError, KeyError, TypeError) as exc:
                errors.append(relative + ": invalid chapter index: " + str(exc))
        tex_paths = [main_tex] + [folder / name for name in sorted(referenced)]
        imbalances = {}
        for path in tex_paths:
            source = path.read_text(encoding="utf-8")
            begin, end = {}, {}
            for item in BEGIN.findall(source):
                begin[item] = begin.get(item, 0) + 1
            for item in END.findall(source):
                end[item] = end.get(item, 0) + 1
            mismatched = {key: [begin.get(key, 0), end.get(key, 0)]
                          for key in set(begin) | set(end)
                          if begin.get(key, 0) != end.get(key, 0)}
            if mismatched:
                imbalances[path.name] = mismatched
        if imbalances:
            warnings.append(relative + ": raw TeX environment counts differ (may be comments)")
        record["environment_imbalances"] = imbalances
        packages.append(record)
    report = {"method": "static source audit only, not PDF comparison or compilation",
              "catalog_books": len(books), "packages_with_qa": len(packages),
              "packages": packages, "errors": errors, "warnings": warnings,
              "all_original_pdf_questions_verified": False}
    if args.output:
        target = (ROOT / args.output).resolve()
        if not target.is_relative_to(ROOT.resolve()):
            parser.error("--output must stay inside repository")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
