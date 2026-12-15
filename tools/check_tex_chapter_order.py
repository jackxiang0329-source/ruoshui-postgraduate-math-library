#!/usr/bin/env python3
"""Check all TeX chapter references against the Git working tree and QA index."""
import json
import pathlib
import re
import sys
import subprocess
from audit_2021_solution_coverage import merged_sources

ROOT = pathlib.Path(__file__).resolve().parents[1]
errors = []
checked_books = 0
checked_parts = 0
PROBLEM_MARKER = re.compile(r"(?m)^\\problem\{([^}]+)\}\{(\d+)\}")

# Books whose original chapter contents have been reclassified and cross-checked.
CONTENT_AUDITED_BOOKS = {"lilin880-m1", "lilin880-2025-m2", "xinqianti-m1", "tang1800-2023-m2", "tang1800-2023-m1", "xinqianti-m2", "zhang1000-2023-m1", "zhang1000-2025-m2"}
CHINESE_DIGITS = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5,
                  "六": 6, "七": 7, "八": 8, "九": 9}
# The original printed problem-number ranges in 过关新千题·数学一.
XINQIANTI_M1_RANGES = [
    (1, 70), (71, 170), (171, 270), (271, 300), (301, 370),
    (371, 470), (471, 530), (531, 580), (581, 595), (596, 645),
    (646, 720), (721, 770), (771, 800), (801, 810), (811, 855),
    (856, 885), (886, 922), (923, 972), (973, 990), (991, 1014),
    (1015, 1051), (1052, 1065),
]


def parse_chinese_chapter(value):
    """Parse chapter numerals up to 99 without confusing 第十二章 with 第十章."""
    if "十" not in value:
        return CHINESE_DIGITS.get(value)
    front, back = value.split("十", 1)
    tens = CHINESE_DIGITS.get(front, 1) if front else 1
    units = CHINESE_DIGITS.get(back, 0) if back else 0
    if tens is None or units is None:
        return None
    return tens * 10 + units


TANG_M2_SELECTED = [
    ("函数极限连续", (32,)), ("一元微分", (33,)), ("一元积分", (34,)),
    ("多元微分", (35,)), ("重积分", (36,)), ("微分方程", (37,))
]
TANG_M2_ADVANCED = [
    ("多元微分", (23,)), ("重积分", (24,)), ("微分方程", (25,)),
    ("线性方程组", (29,)), ("特征值", (30,)), ("二次型", (31,)),
    ("极限", (19,)), ("导数", (20,)), ("中值", (21,)),
    ("积分", (22,)), ("行列式", (26,)), ("矩阵", (27,)), ("向量", (28,))
]
TANG_M2_BASE = [
    ("函数极限连续", (1,)), ("线性方程组", (16,)), ("特征值", (17,)),
    ("不定积分", (5, 6)), ("定积分", (7, 8)),
    ("多元函数", (9, 10)), ("重积分", (11,)),
    ("微分方程", (12,)), ("导数", (2,)), ("中值", (3, 4)),
    ("行列式", (13,)), ("矩阵", (14,)), ("向量", (15,)),
    ("二次型", (18,))
]


def expected_tang_m2_parts(label):
    if label.startswith("精选试题"):
        topics = TANG_M2_SELECTED
    elif label.startswith("提高篇"):
        topics = TANG_M2_ADVANCED
    else:
        topics = TANG_M2_BASE
    return next((parts for topic, parts in topics if topic in label), None)


TANG_M1_2021_REPAIRED = {
    73: "大数定律与中心极限定理",
    74: "数理统计的基本概念",
    75: "参数估计",
    125: "提高数字特征",
    126: "提高大数定律",
    127: "提高数理统计",
    128: "提高数理统计",
    129: "提高参数估计",
    130: "提高假设检验",
}

for book in sorted((ROOT / "books").iterdir()):
    if not book.is_dir() or not (book / "main.tex").exists():
        continue
    qa_path = book / "qa.json"
    if not qa_path.exists():
        errors.append(f"{book.name}: qa.json missing")
        continue
    checked_books += 1
    try:
        data = json.loads(qa_path.read_text(encoding="utf-8"))
        body = (book / "main.tex").read_text(encoding="utf-8")
    except (OSError, ValueError) as exc:
        errors.append(f"{book.name}: could not load source: {exc}")
        continue
    refs = re.findall(r"\\input\{(chapters/[^}]+)\}", body)
    refs = [p if p.endswith(".tex") else p + ".tex" for p in refs]
    chapters = data.get("chapters", [])
    # These books retain the original incremental source in parts/.
    # One edition also keeps the active questions and solutions in each chapter.
    if book.name in ("tang1800-2021-m1", "xinqianti-m2") and data.get("chapter_reorder_20261109"):
        meta = data["chapter_reorder_20261109"]
        source_parts = data.get("original_parts_before_chapter_reorganization_20261109", [])
        expected_part_total = 130 if book.name == "tang1800-2021-m1" else 96
        expected_group_total = 48 if book.name == "tang1800-2021-m1" else 11
        if len(source_parts) != expected_part_total or len(chapters) != expected_group_total:
            errors.append(f"{book.name}: chapter/segment totals differ from archived originals")
        if len(refs) != len(chapters):
            errors.append(f"{book.name}: main has {len(refs)} refs; QA has {len(chapters)}")
        adjacent_solutions = (
            book.name == "xinqianti-m2"
            and data.get("audit_20261115_xinqianti_m2_adjacent_solutions", {}).get(
                "frames_with_adjacent_latex_solution", -1
            ) == data.get("actual_original_question_count")
        )
        seen_parts = []
        all_frames = 0
        for i, record in enumerate(chapters, 1):
            chapter_path = record.get("file")
            if not isinstance(chapter_path, str) or chapter_path not in refs:
                errors.append(f"{book.name}: missing chapter main reference {chapter_path}")
                continue
            if i > len(refs) or refs[i - 1] != chapter_path:
                errors.append(f"{book.name}: out-of-order chapter {chapter_path}")
            if not pathlib.PurePosixPath(chapter_path).name.startswith(f"{i:03d}-"):
                errors.append(f"{book.name}: nonsequential chapter {chapter_path}")
            wrapper = book / chapter_path
            if not wrapper.is_file():
                errors.append(f"{book.name}: missing chapter file {chapter_path}")
                continue
            source = wrapper.read_text(encoding="utf-8")
            if not re.search(r"\\section\{[^}]+\}", source):
                errors.append(f"{book.name}: chapter heading missing {chapter_path}")
            wrapper_refs = re.findall(r"\\input\{(parts/[^}]+)\}", source)
            original_refs = record.get("source_parts", [])
            blocks = {}
            if book.name == "tang1800-2021-m1":
                try:
                    blocks = merged_sources(source)
                except ValueError as exc:
                    errors.append(f"{book.name}: {chapter_path}: {exc}")
                    continue
                if blocks:
                    if re.search(r"\\(?:input|include)\s*\{", source):
                        errors.append(f"{book.name}: mixed merged and external sources {chapter_path}")
                    wrapper_refs = [name for name in blocks if name.startswith("parts/")]
            if adjacent_solutions:
                if re.search(r"\\(?:input|include)\s*\{", source):
                    errors.append(f"{book.name}: unexpected input in complete chapter {chapter_path}")
            elif wrapper_refs != original_refs:
                errors.append(f"{book.name}: source parts out of order {chapter_path}")
            frames = 0
            original_markers = []
            for part in original_refs:
                seen_parts.append(part)
                f = (book / part).resolve()
                if not f.is_relative_to(book.resolve()):
                    errors.append(f"{book.name}: unsafe source part {part}")
                    continue
                if part in blocks:
                    content = blocks[part]
                elif f.is_file():
                    content = f.read_text(encoding="utf-8")
                elif adjacent_solutions and book.name == "xinqianti-m2" and part.startswith("parts/"):
                    # Keep comparing question labels/pages to the original immutable source,
                    # not merely to a manifest generated from the current chapter.
                    archived = subprocess.run(
                        ["git", "show", "3e505bbc122323ac9bfff8e1f223c9419639254d:" + "books/" + book.name + "/" + part],
                        cwd=ROOT, capture_output=True, encoding="utf-8",
                    )
                    if archived.returncode != 0:
                        errors.append(f"{book.name}: archived source unavailable {part}; fetch full Git history")
                        continue
                    content = archived.stdout
                else:
                    errors.append(f"{book.name}: missing source part {part}")
                    continue
                actual = len(re.findall(r"\\problem\{", content))
                frames += actual
                if adjacent_solutions:
                    original_markers.extend(PROBLEM_MARKER.findall(content))
                if book.name == "tang1800-2021-m1":
                    old_idx = int(pathlib.PurePosixPath(part).name[:3])
                    if old_idx in TANG_M1_2021_REPAIRED:
                        expected_prefix = TANG_M1_2021_REPAIRED[old_idx]
                        for label in re.findall(r"\\problem\{([^}\n]*)\}", content):
                            if not label.startswith(expected_prefix):
                                errors.append(f"{book.name}: wrong source chapter in {part}: {label}")
            if adjacent_solutions:
                markers = list(PROBLEM_MARKER.finditer(source))
                if ([m.groups() for m in markers] != original_markers
                        or len(markers) != frames):
                    errors.append(f"{book.name}: original question labels or pages differ in {chapter_path}")
                begins = [m.start() for m in re.finditer(r"\\begin\{solution\}", source)]
                ends = [m.start() for m in re.finditer(r"\\end\{solution\}", source)]
                if len(begins) != len(markers) or len(ends) != len(markers):
                    errors.append(f"{book.name}: solution count mismatch in {chapter_path}")
                else:
                    for j, marker in enumerate(markers):
                        chapter_end = markers[j + 1].start() if j + 1 < len(markers) else len(source)
                        if not marker.end() < begins[j] < ends[j] < chapter_end:
                            errors.append(f"{book.name}: misplaced solution for {marker[1]} in {chapter_path}")
                            continue
                        stem = source[marker.end():begins[j]]
                        analysis = source[begins[j] + len(r"\begin{solution}"):ends[j]]
                        if (not stem.rstrip().endswith(r"\end{tcolorbox}")
                                or not re.sub(r"(?m)(?<!\\)%[^\n]*", "", analysis).strip()):
                            errors.append(f"{book.name}: missing adjacent solution for {marker[1]} in {chapter_path}")
            if blocks and len(re.findall(r"\\problem\{", source)) != frames:
                errors.append(f"{book.name}: merged chapter contains unexpected question frames {chapter_path}")
            if frames != record.get("count"):
                errors.append(f"{book.name}: chapter QA count {record.get('count')} != {frames}: {chapter_path}")
            all_frames += frames
            checked_parts += 1
        expected_parts = [f"parts/{pathlib.PurePosixPath(x['file']).name}" for x in source_parts]
        if len(seen_parts) != len(set(seen_parts)):
            errors.append(f"{book.name}: repeated source part")
        if seen_parts != expected_parts:
            errors.append(f"{book.name}: missing/reordered source parts against archived manifest")
        if all_frames != data.get("actual_original_question_count"):
            errors.append(f"{book.name}: {all_frames} problem frames differ from QA total")
        if meta.get("new_chapter_count") != len(chapters) or meta.get("original_part_count") != len(source_parts):
            errors.append(f"{book.name}: consolidation metadata mismatch")
        continue

    if len(refs) != len(chapters):
        errors.append(f"{book.name}: main has {len(refs)} refs; QA has {len(chapters)}")
    if len(refs) != len(set(refs)):
        errors.append(f"{book.name}: duplicate chapter references")
    for i, path in enumerate(refs, start=1):
        checked_parts += 1
        if not (book / path).is_file():
            errors.append(f"{book.name}: missing {path}")
        if not pathlib.PurePosixPath(path).name.startswith(f"{i:03d}-"):
            errors.append(f"{book.name}: nonsequential prefix for part {i}: {path}")
        if i <= len(chapters):
            if chapters[i - 1].get("file") != path:
                errors.append(f"{book.name}: QA path mismatch at part {i}: {path}")
            count = chapters[i - 1].get("count")
            if count is not None and (isinstance(count, bool) or not isinstance(count, int) or count < 0):
                errors.append(f"{book.name}: invalid QA count for {path}")

        # In these repaired books, the sequential filename must match actual
        # source-content chapter labels and the printed question-number range.
        if (book.name in CONTENT_AUDITED_BOOKS or (book.name == "tang1800-2021-m1" and i in TANG_M1_2021_REPAIRED)) and (book / path).is_file():
            tex = (book / path).read_text(encoding="utf-8")
            frames = len(re.findall(r"\\problem\{", tex))
            if i <= len(chapters) and chapters[i - 1].get("count") != frames:
                errors.append(
                    f"{book.name}: content count mismatch in {path}: "
                    f"QA={chapters[i - 1].get('count')}, TeX={frames}"
                )
            if book.name.startswith("lilin880"):
                for kind, pattern in (
                    ("section", r"\\section\*?\{第([一二三四五六七八九十]+)章"),
                    ("problem", r"\\problem\{第([一二三四五六七八九十]+)章"),
                ):
                    for label in re.findall(pattern, tex):
                        actual = parse_chinese_chapter(label)
                        if actual != i:
                            errors.append(
                                f"{book.name}: {kind} says chapter {actual}, "
                                f"but file is chapter {i}: {path}"
                            )
            elif book.name == "tang1800-2023-m1":
                sources = re.findall(r"\\problem\{([^}\n]*)\}\{(\d+)\}", tex)
                pages = [int(page) for _, page in sources]
                if len(pages) != frames:
                    errors.append(
                        f"{book.name}: missing numeric PDF source page "
                        f"for a question in {path}"
                    )
                if pages != sorted(pages):
                    errors.append(
                        f"{book.name}: source PDF pages are not sorted "
                        f"in nondecreasing order in {path}"
                    )
                expected_chapter = (
                    i if i <= 11 else i-11 if i <= 17
                    else i-17 if i <= 25 else i-25 if i <= 35
                    else i-35 if i <= 41 else i-41
                )
                for label, _ in sources:
                    explicit = re.search(
                        r"第([一二三四五六七八九十]+)章", label
                    )
                    if explicit:
                        found = parse_chinese_chapter(explicit.group(1))
                        if found != expected_chapter:
                            errors.append(
                                f"{book.name}: label {label!r} belongs to "
                                f"chapter {found}, not {expected_chapter}: {path}"
                            )
            elif book.name == "tang1800-2023-m2":
                for label in re.findall(r"\\problem\{([^}\n]*)\}", tex):
                    allowed = expected_tang_m2_parts(label)
                    if allowed and i not in allowed:
                        errors.append(
                            f"{book.name}: problem {label!r} belongs in "
                            f"part {allowed}, not part {i}: {path}"
                        )
            elif book.name == "xinqianti-m2":
                labels = re.findall(r"\\problem\{([^}\n]*)\}", tex)
                numbered = []
                for label in labels:
                    number = re.search(r"\d{1,4}", label)
                    if number:
                        numbered.append(int(number.group()))
                if numbered != sorted(numbered):
                    errors.append(
                        f"{book.name}: original numbered exercises out of "
                        f"order in {path}"
                    )
            elif book.name == "zhang1000-2025-m2":
                source = re.findall(
                    r"\\problem\{([^}\n]*)\}\{([^}\n]*)\}", tex
                )
                if len(source) != frames:
                    errors.append(
                        f"{book.name}: problem source labels missing "
                        f"for {frames - len(source)} frames in {path}"
                    )
                pages = []
                for label, physical_page in source:
                    match = re.fullmatch(
                        r"(\d+)(?:--(\d+))?", physical_page
                    )
                    if not match:
                        errors.append(
                            f"{book.name}: invalid PDF source page "
                            f"{physical_page!r} for {label!r} in {path}"
                        )
                        continue
                    start = int(match.group(1))
                    end = int(match.group(2)) if match.group(2) else start
                    if end < start:
                        errors.append(
                            f"{book.name}: reversed PDF page range "
                            f"{physical_page!r} in {path}"
                        )
                    pages.append(start)
                if pages != sorted(pages):
                    errors.append(
                        f"{book.name}: PDF source pages are out "
                        f"of original order in {path}"
                    )
                if i <= 15:
                    chapter = i
                    expected_part = "基础高数"
                elif i <= 21:
                    chapter = i - 15
                    expected_part = "基础线代"
                elif i <= 36:
                    chapter = i - 21
                    expected_part = "强化高数"
                elif i <= 45:
                    chapter = i - 36
                    expected_part = "强化线代"
                else:
                    chapter = i - 45
                    expected_part = "综合篇"
                # The directory is ordered by these five original-book
                # sections. Original file naming varies across batches,
                # so check chapter metadata rather than forcing one spelling.
                if i <= 45:
                    value = chapters[i - 1].get("chapter", "")
                    if not isinstance(value, str) or not value:
                        errors.append(
                            f"{book.name}: missing {expected_part} "
                            f"chapter {chapter} label in QA: {path}"
                        )
                else:
                    volume = ("一", "二", "三", "四")[chapter - 1]
                    if not path.endswith(
                        f"-综合篇测试卷{volume}.tex"
                    ):
                        errors.append(
                            f"{book.name}: comprehensive exam {volume} "
                            f"is out of source order: {path}"
                        )
            elif book.name == "zhang1000-2023-m1":
                name = pathlib.PurePosixPath(path).name
                num_label = re.search(r"第(\d{1,2})章", name)
                han_label = re.search(
                    r"第([一二三四五六七八九十]+)章", name
                )
                expected = (
                    int(num_label.group(1)) if num_label
                    else parse_chinese_chapter(han_label.group(1))
                    if han_label else None
                )
                for label in re.findall(r"\\problem\{([^}\n]*)\}", tex):
                    match = re.search(
                        r"第([一二三四五六七八九十]+)章", label
                    )
                    if match and expected is not None:
                        chapter = parse_chinese_chapter(match.group(1))
                        if chapter != expected:
                            errors.append(
                                f"{book.name}: {label!r} says chapter "
                                f"{chapter}, but {path} is chapter {expected}"
                            )
                if i <= 18:
                    source_chapter = i
                    expected_name = "高等数学"
                elif i <= 27:
                    source_chapter = i - 18
                    expected_name = "线性代数"
                else:
                    source_chapter = i - 27
                    expected_name = "概率论与数理统计"
                if not name.startswith(
                    f"{i:03d}-{expected_name}第{source_chapter:02d}章"
                ):
                    errors.append(
                        f"{book.name}: wrong original-book chapter order: {path}"
                    )
                marked = re.findall(
                    r"\\problem\{([^}\n]*)\}\{([^}\n]*)\}", tex
                )
                pages = []
                for label, physical_page in marked:
                    match = re.fullmatch(
                        r"(\d+)(?:--(\d+))?", physical_page
                    )
                    if not match:
                        errors.append(
                            f"{book.name}: invalid source page "
                            f"{physical_page!r} in {path}: {label!r}"
                        )
                        continue
                    start = int(match.group(1))
                    end = int(match.group(2)) if match.group(2) else start
                    if end < start:
                        errors.append(
                            f"{book.name}: reversed source page range "
                            f"{physical_page!r} in {path}"
                        )
                    pages.append(start)
                if len(marked) != frames:
                    errors.append(
                        f"{book.name}: source page labels missing for "
                        f"{frames - len(marked)} question frames: {path}"
                    )
                if pages != sorted(pages):
                    errors.append(
                        f"{book.name}: PDF source pages out of "
                        f"original order in {path}"
                    )
            elif book.name == "tang1800-2021-m1":
                prefix = TANG_M1_2021_REPAIRED[i]
                for label in re.findall(r"\\problem\{([^}\n]*)\}", tex):
                    if not label.startswith(prefix):
                        errors.append(
                            f"{book.name}: question {label!r} is "
                            f"misfiled in {path}; expected {prefix!r}"
                        )
            elif book.name == "xinqianti-m1":
                low, high = XINQIANTI_M1_RANGES[i - 1]
                for label in re.findall(r"\\problem\{([^}\n]*)\}", tex):
                    number = re.search(r"\d{1,4}", label)
                    if number and not (low <= int(number.group()) <= high):
                        errors.append(
                            f"{book.name}: problem {label!r} outside "
                            f"printed {low}-{high} in {path}"
                        )
    if book.name in ("tang1800-2021-m1", "xinqianti-m2",
                     "zhang1000-2023-m1", "zhang1000-2025-m2"):
        total = sum(ch.get("count", 0) for ch in chapters)
        expected = data.get("actual_original_question_count")
        if isinstance(expected, int) and total != expected:
            errors.append(
                f"{book.name}: QA chapter totals {total} differ "
                f"from historical frame count {expected}"
            )

    if book.name == "zhang1000-2025-m2":
        if len(refs) != 49 or len(chapters) != 49:
            errors.append(
                f"{book.name}: expected 49 original-book chapter/test files; "
                f"got {len(refs)} main refs and {len(chapters)} QA entries"
            )
        section_groups = data.get("chapter_consolidation_20261109", {}).get(
            "groups", []
        )
        if len(section_groups) != 49:
            errors.append(
                f"{book.name}: source-book 49-part provenance mapping missing"
            )
        for part, entry in enumerate(section_groups, start=1):
            if entry.get("new_part") != part:
                errors.append(
                    f"{book.name}: provenance mapping out of order at {part}"
                )

    if book.name == "tang1800-2023-m1":
        total = sum(ch.get("count", 0) for ch in chapters)
        expected = data.get("actual_original_question_count")
        if isinstance(expected, int) and total != expected:
            errors.append(
                f"{book.name}: QA chapter counts {total} differ "
                f"from source question-frame count {expected}"
            )

if errors:
    print("\n".join("ERROR: " + err for err in errors), file=sys.stderr)
    sys.exit(1)
print(f"OK: checked {checked_books} books and {checked_parts} TeX chapter references.")
