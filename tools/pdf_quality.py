#!/usr/bin/env python3
"""统一 PDF 中文门禁、抽样质量比较与待人工逐页复核清单。不是数学终审。"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUESTION = re.compile(r"(?m)^\s*(?:第[0-9一二三四五六七八九十百]+题|[0-9]{1,3}[.、)])")
MATH = re.compile(r"[∑∫∮√∞≤≥≠≈∂∇∈∉⊂⊆∀∃]|\\(?:frac|int|sum|lim|sqrt)\b")

def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(4 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

HAN = re.compile(r"[\u3400-\u9fff]")
WHITESPACE = re.compile(r"\s+")
# Noto font is deliberately explicit in the two new Chinese books. Other
# existing source packages may still choose a different supported CJK font.
NOTO_DIRECTIVE = r"\setCJKmainfont{Noto Serif CJK SC}"


def normalize_text(value: str) -> str:
    return WHITESPACE.sub("", value)


def assess_extracted_text(page_texts, require_chinese, expected_terms=()):
    """Pure check, separated from PDF parsing for regression tests."""
    normalized = [normalize_text(t) for t in page_texts]
    all_text = "".join(normalized)
    chinese_count = len(HAN.findall(all_text))
    errors = []
    if not page_texts:
        errors.append("empty compiled PDF")
    if require_chinese:
        # Each page of a text-first Chinese exercise book must retain Chinese.
        bad_pages = [i + 1 for i, t in enumerate(normalized) if len(HAN.findall(t)) < 5]
        if bad_pages:
            errors.append("Chinese missing or illegible on page(s): " +
                          ", ".join(map(str, bad_pages[:16])))
        if chinese_count < 20:
            errors.append("too few readable Chinese characters in compiled PDF")
        for expected in expected_terms:
            if expected not in all_text:
                errors.append("missing expected Chinese phrase: " + expected)
    if "\ufffd" in all_text:
        errors.append("PDF text extraction contains Unicode replacement glyphs")
    return {"passed": not errors, "pages": len(page_texts),
            "chinese_character_count": chinese_count, "errors": errors}


def validate_pdf(pdf_path: Path, main_tex_path: Path):
    """Return evidence, or a failure that MUST prevent publication."""
    import fitz

    source = main_tex_path.read_text(encoding="utf-8")
    requires_chinese = bool(HAN.search(source))
    requires_noto = NOTO_DIRECTIVE in source
    result = {"validator": "fitz Unicode text + per-page CJK + font presence",
              "require_chinese": requires_chinese, "require_noto_font": requires_noto}
    try:
        with fitz.open(pdf_path) as pdf:
            texts = [page.get_text("text") for page in pdf]
            basefonts = sorted({str(f[3]) for page in pdf
                                for f in page.get_fonts(full=True)})
        expected_terms = ("原题", "独立解析") if requires_noto else ()
        result.update(assess_extracted_text(texts, requires_chinese, expected_terms))
        result["fonts"] = basefonts
        if requires_noto and not any("Noto" in font for font in basefonts):
            result["errors"].append("no embedded Noto Chinese font found")
            result["passed"] = False
    except Exception as exc:
        result.update({"passed": False, "errors": ["PDF inspection error: " + str(exc)[:500]]})
    return result

def samples(document, count=30):
    n=len(document)
    if n<1: return []
    pages=sorted(set(round(i*(n-1)/max(1,min(n,count)-1)) for i in range(min(n,count))))
    return [(index+1,document[index].get_text("text").strip()) for index in pages]

def run_check(folder, state):
    import fitz
    catalog = {b['id']: b for b in json.loads((ROOT / 'docs/book-catalog.json').read_text('utf-8'))['books']}
    original=catalog.get(state.get("id"))
    source=ROOT/original["source"] if original else None
    result={"method":"sparse PDF text-layer sampling",
            "is_human_verified":False,"warnings":[],"flags":[]}
    if not source or not source.is_file():
        result["warnings"].append("未找到原 PDF 或清单缺失")
        return result
    try:
        # Bind this audit to the *exact* original and compiled PDF bytes.
        # Otherwise a clean audit from an older build could be reused by
        # a new/stale PDF despite passing the later sparse text checks.
        result["source_sha256"] = sha256_file(source)
        result["compiled_pdf_sha256"] = sha256_file(folder/"main.pdf")
        with fitz.open(source) as src,fitz.open(folder/"main.pdf") as final:
            before=samples(src)
            after=samples(final)
            chars_before=sum(len(t) for _,t in before)
            chars_after=sum(len(t) for _,t in after)
            result.update({"original_pages":len(src),"compiled_pages":len(final),
                           "original_sample_characters":chars_before,
                           "compiled_sample_characters":chars_after,
                           "original_text_page_fraction":round(
                                sum(bool(t) for _,t in before)/max(1,len(before)),3)})
            if not after or chars_after<150:
                result["flags"].append("成品PDF文本层疑似为空或极短")
            if len(final)>len(src)*4 or len(final)<max(2,len(src)//8):
                result["flags"].append("原件与成品页数比例异常，必须人工核对")
            if chars_before>1000 and chars_after<chars_before*0.15:
                result["flags"].append("与原文件文本层相比，排版稿可能严重缺页或识别遗漏")
            original_digits=sum(len(re.findall(r"[0-9]",t)) for _,t in before)
            converted_digits=sum(len(re.findall(r"[0-9]",t)) for _,t in after)
            result["original_sample_digit_count"]=original_digits
            result["compiled_sample_digit_count"]=converted_digits
            result["warnings"].append("抽样字符数和数字数只用于排查漏页；不能验证公式正确性")
    except Exception as exc:
        result["flags"].append("PDF质量比较失败："+str(exc)[:600])
    return result

def pages(document):
    result = []
    for index, page in enumerate(document):
        text = page.get_text("text")
        chars = len(text.strip())
        embedded = len(page.get_images(full=False))
        result.append({
            "page": index + 1,
            "text_characters": chars,
            "embedded_image_references": embedded,
            "question_marker_candidates": len(QUESTION.findall(text)),
            "math_notation_candidates": len(MATH.findall(text)),
            "visual_review_required": chars < 40 or embedded > 0,
            "review_state": "pending",
            "verified_questions": 0
        })
    return result

def create_page_inventory():
    import fitz
    catalog = {book["id"]: book for book in json.loads(
        (ROOT / "docs/book-catalog.json").read_text("utf-8"))["books"]}
    created = 0
    for qa_file in sorted((ROOT / "books").rglob("qa.json")):
        folder = qa_file.parent
        qa = json.loads(qa_file.read_text("utf-8"))
        if qa.get("verified") is True or (folder / ".reviewed-lock").exists():
            continue
        book = catalog.get(qa.get("id"))
        output_pdf = folder / "main.pdf"
        if not book or not output_pdf.is_file() or not (folder / "main.tex").is_file():
            continue
        original_pdf = (ROOT / book["source"]).resolve()
        if not original_pdf.is_relative_to(ROOT.resolve()) or not original_pdf.is_file():
            print("SKIP missing original", qa.get("id"))
            continue
        source_digest = sha256_file(original_pdf)
        output_digest = sha256_file(output_pdf)
        if qa.get("compiled") is not True or qa.get("compiled_pdf_sha256") != output_digest:
            print("SKIP PDF without verified compile fingerprint", qa.get("id"))
            continue
        if qa.get("source_sha256") and qa["source_sha256"] != source_digest:
            print("SKIP source PDF changed", qa.get("id"))
            continue
        target = folder / "page-reviews" / (
            source_digest[:12] + "-" + output_digest[:12] + ".json")
        if target.exists():
            print("KEEP existing page-review inventory", target.relative_to(ROOT))
            continue
        with fitz.open(original_pdf) as source, fitz.open(output_pdf) as output:
            data = {
                "schema_version": 1,
                "id": qa["id"],
                "original_pdf": book["source"],
                "source_sha256": source_digest,
                "compiled_pdf_sha256": output_digest,
                "review_status": "pending_human_page_and_question_matching",
                "all_pages_verified": False,
                "all_questions_verified": False,
                "warning": (
                    "Exhaustive page inventory only. Compiled page numbers do NOT "
                    "correspond to original page numbers. Formula, figure and "
                    "question comparisons require human verification."
                ),
                "original_page_count": len(source),
                "compiled_page_count": len(output),
                "original_pages": pages(source),
                "compiled_pages": pages(output)
            }
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", "utf-8")
        created += 1
        print("CREATED unverified page inventory", target.relative_to(ROOT))
    print("New page-review inventories:", created)

def scan_quality(root):
    import fitz
    if not root.is_dir():
        print('No PDF packages to audit:', root)
        return
    for target in sorted(root.rglob("qa.json")):
        state=json.loads(target.read_text("utf-8"))
        if (target.parent/"main.pdf").exists() and not (target.parent/".reviewed-lock").exists() and not state.get("verified"):
            state["postcompile_qa"]=run_check(target.parent,state)
            target.write_text(json.dumps(state,ensure_ascii=False,indent=2)+"\n","utf-8")
            print(target.parent.relative_to(ROOT),state["postcompile_qa"]["flags"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('group', choices=['chinese', 'scan', 'pages'])
    parser.add_argument('--root', default='books')
    args = parser.parse_args()
    root = (ROOT / args.root).resolve()
    if not root.is_relative_to(ROOT):
        parser.error('--root must stay inside repository')
    if args.group == 'pages':
        if root != ROOT / 'books':
            parser.error('pages only supports books, as before')
        create_page_inventory()
    elif args.group == 'scan':
        scan_quality(root)
    else:
        failed = 0
        for pdf in sorted(root.rglob('main.pdf')) if root.is_dir() else ():
            if not (pdf.parent / 'main.tex').is_file():
                continue
            assessment = validate_pdf(pdf, pdf.parent / 'main.tex')
            print(json.dumps({'path': str(pdf.relative_to(ROOT)), **assessment}, ensure_ascii=False))
            failed += not assessment['passed']
        sys.exit(int(failed > 0))

if __name__ == '__main__':
    main()
