#!/usr/bin/env python3
"""Validate the catalog and Python syntax before any expensive OCR work."""
import ast
import json
import re
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
errors=[]
files=sorted((ROOT/"tools").glob("*.py"))
for file in files:
    try:
        tree=ast.parse(file.read_text("utf-8"),filename=str(file))
        for node in ast.walk(tree):
            if not isinstance(node,ast.Call): continue
            func=node.func
            if not (isinstance(func,ast.Attribute) and func.attr=="compile"
                    and isinstance(func.value,ast.Name) and func.value.id=="re"): continue
            if node.args and isinstance(node.args[0],ast.Constant) and isinstance(node.args[0].value,str):
                re.compile(node.args[0].value)
    except Exception as exc:
        errors.append(f"{file.name}: {type(exc).__name__}: {exc}")
manifest=json.loads((ROOT/"docs/book-catalog.json").read_text("utf-8"))
books=manifest.get("books",[])
# 考研数学专库：北大/清华资料禁止入库
excluded=re.compile(r"(?:pku|thu|北大|清华|北京大学|清华大学)",re.IGNORECASE)

ids=set()
sources=set()
for book in books:
    book_id=book.get("id","")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*",book_id):
        errors.append("Invalid book ID: "+str(book_id))
    if book_id in ids: errors.append("Duplicate book ID: "+book_id)
    ids.add(book_id)
    if excluded.search(" ".join(str(book.get(k,"")) for k in ("id","source","title"))):
        errors.append("Non-kaoyan university material excluded: "+book_id)
    source=book.get("source","")
    if source in sources: errors.append("Duplicate source: "+source)
    sources.add(source)
    path=(ROOT/source).resolve()
    if not path.is_relative_to(ROOT.resolve()) or not path.is_file() or path.suffix.lower()!=".pdf":
        errors.append("Missing or unsafe PDF: "+source)
for path in sorted((ROOT/"pdf").glob("*.pdf")):
    if excluded.search(path.name):
        errors.append("Forbidden university PDF in kaoyan repository: "+path.name)
    if path.relative_to(ROOT).as_posix() not in sources:
        errors.append("Uncatalogued PDF: "+str(path.relative_to(ROOT)))
print("Preflight:",len(books),"books,",len(files),"Python files,",len(errors),"errors")
for error in errors: print("ERROR",error,file=sys.stderr)
raise SystemExit(bool(errors))
