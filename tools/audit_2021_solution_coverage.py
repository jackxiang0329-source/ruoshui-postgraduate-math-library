#!/usr/bin/env python3
"""逐书只读检查：原题框、内联解析、章节正式引用的独立解析一一对应。

只验证 TeX 源结构，不能代替原PDF视觉核对、数学证明复审或XeLaTeX编译。
运行：
    python3 tools/audit_2021_solution_coverage.py --book books/tang1800-2021-m1
    python3 tools/audit_2021_solution_coverage.py --book books/tang1800-2021-m1 --json
不修改 qa.json 的 compiled/verified/math_final_review 标记。
"""
import argparse
from collections import Counter
import json
import os
from pathlib import Path
import re
import sys

RX_INPUT = re.compile(r"\\input\s*\{([^}]+)\}")
RX_PROBLEM = re.compile(r"\\problem\s*\{([^}]+)\}")
RX_BEGIN = re.compile(r"\\begin\s*\{solution\}")
RX_END = re.compile(r"\\end\s*\{solution\}")
RX_BOLD = re.compile(r"\\textbf\s*\{([^}]*)\}")
RX_PARA = re.compile(r"\\paragraph\s*\{([^}]*)\}")
RX_NUM = re.compile(r"(?<!\d)(\d+)(?:\s*题)?\s*(?:[（(]\s*(\d+)\s*[）)])?")
RX_MATH = re.compile(r"\\\([\s\S]*?\\\)")
RX_NOTE = re.compile(r"(?<=\S)%.*$")


def without_comments(src):
    out = []
    for line in src.splitlines():
        # escaped \% is literal; unescaped % starts a TeX comment.
        i = 0
        while i < len(line):
            if line[i] == "%" and (i == 0 or line[i-1] != "\\"):
                line = line[:i]
                break
            i += 1
        out.append(line)
    return "\n".join(out)


def signature(label, default_tier):
    label = RX_MATH.sub("", label)
    label = label.replace("(", "（").replace(")", "）").strip(" .。:：")
    # 题号后的“原PDF物理118页”等校勘备注不是题号，先剔除。
    label = re.sub(r"（(?!\d+）)[^）]*）", "", label)
    label = re.split(r"[:：,，;；]", label, maxsplit=1)[0]
    matches = list(RX_NUM.finditer(label))
    if not matches:
        return None
    m = matches[-1]
    tier = "入门" if "入门" in label else (
        "提高" if "提高" in label else (
        "基础" if "基础" in label else default_tier))
    return (tier, int(m.group(1)), int(m.group(2)) if m.group(2) else None)


def solution_headers(text):
    """(标题, 来源位置)。带paragraph标题的solution和纯paragraph都支持。"""
    src = without_comments(text)
    starts = list(RX_BEGIN.finditer(src))
    ends = list(RX_END.finditer(src))
    if len(starts) != len(ends):
        return [], ["solution环境开始/结束个数不相等"]
    found = []
    if starts:
        paras = list(RX_PARA.finditer(src))
        for beg in starts:
            nxt = RX_END.search(src, beg.end())
            window = src[beg.end():(nxt.start() if nxt else beg.end()+350)]
            bold = RX_BOLD.match(window.lstrip())
            preceding = [p for p in paras if p.end() <= beg.start()]
            pre = preceding[-1] if preceding else None
            if bold:
                title = bold.group(1)
            elif pre and not src[pre.end():beg.start()].strip():
                title = pre.group(1)
            else:
                title = ""
            found.append((title, beg.start()))
    else:
        found = [(m.group(1), m.start()) for m in RX_PARA.finditer(src)]
    return found, []


def merged_sources(src):
    """Read ordered source blocks embedded in consolidated chapters.
    Markers are TeX comments; the original content remains active TeX.
    """
    blocks = {}
    current = None
    lines = []
    for line in src.splitlines(keepends=True):
        marker = re.fullmatch(r"% (BEGIN|END) MERGED: ((?:parts|solutions)/[^/\r\n]+)\r?\n?", line)
        if marker:
            kind, name = marker.groups()
            if kind == "BEGIN":
                if current is not None or name in blocks:
                    raise ValueError("nested or repeated merged source: " + name)
                current, lines = name, []
            else:
                if current != name:
                    raise ValueError("mismatched merged source: " + name)
                blocks[name] = "".join(lines)
                current, lines = None, []
        elif line.startswith(("% BEGIN MERGED:", "% END MERGED:")):
            raise ValueError("invalid merged source marker: " + line.strip())
        elif current is not None:
            lines.append(line)
    if current is not None:
        raise ValueError("unclosed merged source: " + current)
    return blocks


def per_part(path, default_tier, source=None):
    src = without_comments(path.read_text(encoding="utf-8") if source is None else source)
    problems = list(RX_PROBLEM.finditer(src))
    ret = []
    for idx, m in enumerate(problems):
        end = problems[idx+1].start() if idx+1 < len(problems) else len(src)
        block = src[m.end():end]
        inline = len(RX_BEGIN.findall(block))
        ret.append({"label": m.group(1), "key": signature(m.group(1), default_tier),
                    "inline": inline, "file": path.name})
    return ret, len(RX_BEGIN.findall(src)) != len(RX_END.findall(src))


def audit(book):
    main = without_comments((book / "main.tex").read_text(encoding="utf-8"))
    chapters = [s for s in RX_INPUT.findall(main) if s.startswith("chapters/")]
    report = {"book": book.as_posix(), "scope": "TeX标号/引用结构，非数学/PDF/编译终审",
              "chapter_count": len(chapters), "chapters": [], "missing_paths": [],
              "repeated_active_inputs": [], "unbalanced_files": [],
              "source_total": 0, "exact_or_unique_candidate_covered": 0,
              "missing_labels": [], "orphan_solution_labels": [],
              "ambiguous_labels": [], "duplicate_coverage_labels": [],
              "unlabeled_solution_frames": []}
    for index, rel in enumerate(chapters, start=1):
        chapter = book / rel
        if not chapter.is_file():
            report["missing_paths"].append(rel)
            continue
        raw = chapter.read_text(encoding="utf-8")
        blocks = merged_sources(raw)
        src = without_comments(raw)
        inputs = RX_INPUT.findall(src)
        if blocks:
            if inputs:
                raise ValueError(f"mixed merged sources and external inputs: {rel}")
            inputs = list(blocks)
        repeated = [f for f, n in Counter(inputs).items() if n > 1]
        if repeated:
            report["repeated_active_inputs"].append({"chapter": index, "paths": repeated})
        tier = "基础" if index <= 25 else "提高"
        problems, sols = [], []
        for name in inputs:
            relative = name if name.endswith(".tex") else name + ".tex"
            target = book / relative
            content = blocks.get(relative)
            if content is None and not target.is_file():
                report["missing_paths"].append(f"{rel} -> {relative}")
                continue
            if name.startswith("parts/"):
                recs, unbalanced = per_part(target, tier, content)
                problems.extend(recs)
                if unbalanced:
                    report["unbalanced_files"].append(relative)
            elif name.startswith("solutions/"):
                headers, problems_with_env_errors = solution_headers(
                    target.read_text(encoding="utf-8") if content is None else content)
                if problems_with_env_errors:
                    report["unbalanced_files"].append(relative)
                for label, offset in headers:
                    sols.append({"label": label, "key": signature(label, "入门" if "入门" in relative else tier),
                                 "path": relative, "offset": offset})

        n_problem = len(problems)
        report["source_total"] += n_problem
        by_key = {}
        for pos, item in enumerate(problems):
            if item["key"] is not None:
                by_key.setdefault(item["key"], []).append(pos)

        covered = {i for i, p in enumerate(problems) if p["inline"] > 0}
        ambiguous, orphan, unlabeled, duplicates = [], [], [], []
        for entry in sols:
            key = entry["key"]
            if key is None:
                unlabeled.append(entry["path"] + " 标题=" + entry["label"][:100])
                continue
            candidates = by_key.get(key, [])
            # 同一题原题标签有异名时，只允许唯一候选反向匹配。
            inferred = False
            if not candidates:
                candidates = [j for j, p in enumerate(problems) if p["key"] and
                              p["key"][1:] == key[1:]]
                inferred = True
            if len(candidates) == 1:
                j = candidates[0]
                if j in covered:
                    duplicates.append(entry["label"])
                covered.add(j)
                if inferred:
                    ambiguous.append({"solution": entry["label"],
                                      "matched_problem": problems[j]["label"],
                                      "reason": "仅根据原题号唯一候选匹配，前缀不一致"})
            elif len(candidates) > 1:
                ambiguous.append({"solution": entry["label"],
                                  "reason": "多个原题号候选，不能自动断定对应"})
            else:
                orphan.append(entry["label"] + " @ " + entry["path"])

        missing = [p["label"] for i, p in enumerate(problems) if i not in covered]
        report["exact_or_unique_candidate_covered"] += len(covered)
        for label in missing:
            report["missing_labels"].append(f"{index:03d}:{label}")
        for ent in orphan:
            report["orphan_solution_labels"].append(f"{index:03d}:{ent}")
        for ent in ambiguous:
            report["ambiguous_labels"].append({"chapter": index, **ent})
        for ent in duplicates:
            report["duplicate_coverage_labels"].append(f"{index:03d}:{ent}")
        for ent in unlabeled:
            report["unlabeled_solution_frames"].append(f"{index:03d}:{ent}")
        report["chapters"].append({
            "number": index, "chapter": rel, "original_frames": n_problem,
            "covered": len(covered), "missing": missing,
            "external_solution_blocks": len(sols),
            "inline_solution_blocks": sum(p["inline"] for p in problems),
            "orphan_count": len(orphan), "ambiguous_count": len(ambiguous),
            "duplicate_coverage_count": len(duplicates),
            "unlabeled_solution_blocks": len(unlabeled)
        })

    try:
        qa = json.loads((book / "qa.json").read_text(encoding="utf-8"))
        report["qa_original_count"] = qa.get("actual_original_question_count",
                                            qa.get("source_question_count"))
    except (OSError, ValueError):
        report["qa_original_count"] = None
    report["missing_count"] = len(report["missing_labels"])
    report["orphan_count"] = len(report["orphan_solution_labels"])
    report["ambiguous_count"] = len(report["ambiguous_labels"])
    report["duplicate_coverage_count"] = len(report["duplicate_coverage_labels"])
    report["unlabeled_solution_count"] = len(report["unlabeled_solution_frames"])
    report["full_book_mathematical_review_complete"] = False
    report["full_book_pdf_visual_check_complete"] = False
    report["full_book_xelatex_compiled_by_this_script"] = False
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--book", type=Path, required=True)
    parser.add_argument("--json", action="store_true", help="完整JSON而非人类摘要")
    args = parser.parse_args()
    result = audit(args.book)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        keys = ("chapter_count", "source_total", "qa_original_count",
                "exact_or_unique_candidate_covered", "missing_count", "orphan_count",
                "ambiguous_count", "duplicate_coverage_count",
                "unlabeled_solution_count")
        for key in keys:
            print(f"{key}={result[key]}")
        for chapter in result["chapters"]:
            print(f"{chapter['number']:03d} original={chapter['original_frames']} "
                  f"covered={chapter['covered']} missing={len(chapter['missing'])} "
                  f"orphan={chapter['orphan_count']} ambiguous={chapter['ambiguous_count']} "
                  f"chapter={Path(chapter['chapter']).name}")
        for key in ("missing_labels", "orphan_solution_labels", "ambiguous_labels",
                    "duplicate_coverage_labels", "unlabeled_solution_frames",
                    "missing_paths", "unbalanced_files"):
            if result[key]:
                print(f"\n{key}:")
                for entry in result[key]:
                    print("  " + str(entry))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as out:
            out.write("## 单书逐题解析覆盖静态审计\n")
            out.write(f"书籍: {args.book.name}; 原题框: {result['source_total']}; "
                      f"已有解析（含唯一候选推断）: {result['exact_or_unique_candidate_covered']}; "
                      f"疑似缺解: {result['missing_count']}; "
                      f"疑似孤儿解析: {result['orphan_count']}; "
                      f"前缀推断需复核: {result['ambiguous_count']}\n\n")
            out.write("**此报告只检查TeX引用和题号，不验证解析数学正确性。**\n")
    # 只有源路径损坏和环境不平衡视为硬错误；疑似缺解保留待处理队列。
    return 1 if result["missing_paths"] or result["unbalanced_files"] else 0


if __name__ == "__main__":
    sys.exit(main())
