#!/usr/bin/env python3
"""Pure-source consistency checks. Not a mathematical proof, PDF match, or build."""
from pathlib import Path
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
CATALOG = json.loads((ROOT / "docs/book-catalog.json").read_text(encoding="utf-8"))
KNOWN = {b["id"]: b for b in CATALOG["books"]}
AUTHORED = {b["id"]: b for b in CATALOG.get("original_collections", [])}
INPUT = re.compile(r"\\(?:input|include)\s*\{([^}]+)\}")
PROBLEM = re.compile(r"\\problem\{")
errors = []
packages = []

for qa_path in sorted((ROOT / "books").rglob("qa.json")):
    folder = qa_path.parent
    main = folder / "main.tex"
    if not main.exists():
        continue
    label = folder.relative_to(ROOT).as_posix()
    try:
        qa = json.loads(qa_path.read_text(encoding="utf-8"))
        identifier = qa.get("id")
        if folder.name != identifier:
            errors.append(f"{label}: folder does not match book ID")
        if identifier in KNOWN:
            book = KNOWN[identifier]
            if book.get("folder") != label or qa.get("original", qa.get("source")) != book["source"]:
                errors.append(f"{label}: catalog folder/source mismatch")
        elif identifier not in AUTHORED:
            errors.append(f"{label}: uncatalogued QA book")
        source = main.read_text(encoding="utf-8")
        refs = INPUT.findall(source)
        if len(refs) != len(set(refs)):
            errors.append(f"{label}: duplicate top-level LaTeX inputs")
        for position, ref in enumerate(refs, 1):
            expected = f"chapters/{position:03d}.tex"
            named = rf"chapters/{position:03d}-[^/]+\.tex"
            if ref != expected and not re.fullmatch(named, ref):
                errors.append(f"{label}: expected numbered descriptive chapter {position:03d}, got {ref}")
        if isinstance(qa.get("chapters"), list):
            registered = [item.get("file") for item in qa["chapters"]]
            if registered != refs:
                errors.append(f"{label}: qa chapters not aligned with main.tex inputs")
        contents = {}
        for ref in refs:
            name = ref if ref.endswith(".tex") else ref + ".tex"
            target = (folder / name).resolve()
            if not target.is_relative_to(folder.resolve()) or not target.is_file():
                errors.append(f"{label}: missing/unsafe input {name}")
                continue
            contents[ref] = target.read_text(encoding="utf-8")
        found = sum(len(PROBLEM.findall(value)) for value in contents.values())
        merged = qa.get("repository_slim_20261105", {})
        expected = merged.get("original_problem_frames")
        if expected is not None and found != expected:
            errors.append(f"{label}: merged frame count {found} != {expected}")
        merged_files = merged.get("merged_tex_files")
        if merged_files and refs != merged_files:
            errors.append(f"{label}: bundle list differs from main.tex")
        old = merged.get("previous_tex_files")
        if old is not None and old < len(refs):
            errors.append(f"{label}: unexpected chapter increase after merge")
        for field in ("compiled", "verified", "math_final_review"):
            if qa.get(field) is True and not (folder / "main.pdf").exists():
                errors.append(f"{label}: {field}=true but no compiled main.pdf")
        packages.append({"book": label, "inputs": len(refs),
                         "problem_frames_in_main_inputs": found,
                         "merged": bool(merged)})
    except (OSError, ValueError, TypeError) as exc:
        errors.append(f"{label}: {exc}")

print(json.dumps({
    "check": "structure_only_not_math_or_pdf_qa",
    "packages": packages,
    "errors": errors,
    "verified_as_publication_ready": False
}, ensure_ascii=False, indent=2))
sys.exit(bool(errors))
