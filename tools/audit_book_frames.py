#!/usr/bin/env python3
"""Audit source-frame counts versus qa.json for one TeX book.

Usage: python tools/audit_book_frames.py books/tang1800-2023-m1
Exit 1 on a stale per-chapter count, an inconsistent book total,
an unbalanced solution environment, or a missing main.tex chapter input.
Does not count solutions as new originals or infer anything from PDF OCR.
"""
import argparse
import json
import re
import sys
from pathlib import Path

PROBLEM_RE = re.compile(r"\\problem\{")
SOLUTION_START_RE = re.compile(r"\\begin\{solution\}")
SOLUTION_END_RE = re.compile(r"\\end\{solution\}")

def audit(book: Path) -> int:
    qa_path = book / "qa.json"
    qa = json.loads(qa_path.read_text(encoding="utf-8"))
    main_path = book / "main.tex"
    main = main_path.read_text(encoding="utf-8")
    total = 0
    failures = 0
    for row in qa["chapters"]:
        relative = row["file"]
        source = book / relative
        if not source.is_file():
            print(f"ERROR missing chapter: {source}")
            failures += 1
            continue
        data = source.read_text(encoding="utf-8")
        count = len(PROBLEM_RE.findall(data))
        begin = len(SOLUTION_START_RE.findall(data))
        end = len(SOLUTION_END_RE.findall(data))
        total += count
        if count != row.get("count"):
            print(f"ERROR {relative}: actual={count} qa={row.get('count')}")
            failures += 1
        if begin != end:
            print(f"ERROR {relative}: solution begin={begin} end={end}")
            failures += 1
        if f"\\input{{{relative}}}" not in main:
            print(f"ERROR {relative}: missing input in main.tex")
            failures += 1
    global_count = qa.get("actual_original_question_count")
    if total != global_count:
        print(f"ERROR original source-frame count={total} qa total={global_count}")
        failures += 1
    print(f"book={book} chapter_count={len(qa['chapters'])} "
          f"source_frames={total} qa_total={global_count} "
          f"failures={failures}")
    return 1 if failures else 0

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("book", type=Path)
    args = parser.parse_args()
    sys.exit(audit(args.book))
