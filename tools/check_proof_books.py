#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""证明题统一结构与来源质检入口；不替代数学终审或实际编译。"""
from __future__ import annotations
import argparse

# 历史来源：check_proof_1000_series.py
def run_extension():
    """Check the two independent 500 -> 1000 postgraduate proof-book workspaces.

    Checks source numbering, every complete question/solution block, TeX inclusion,
    provisional subject tags, and consistency with qa.json. This is NOT a
    mathematical proof checker, semantic plagiarism detector, official syllabus
    certification, XeLaTeX compilation, or proof that the source books' original
    500 examples have been transcribed.
    """

    import json
    import re
    import sys
    from collections import Counter
    from pathlib import Path
    from build_proof_books import iter_source_batches

    ROOT = Path(__file__).resolve().parents[1]
    BOOKS = (
        "gaoshu-zhengming-1000",
        "xiandai-gaitong-zhengming-1000",
    )
    HEADING = re.compile(r"\\section\*\{例\s*(\d+)\s*\\quad\s*([^}]+)\}")
    INPUT = re.compile(r"\\input\{chapters/([^}]+)\}")
    BAD_SHORTCUTS = ("证明略", "略证", "同理可得，略", "答案略", "待补证明", "TODO")
    MAX_END = 1000
    START = 501


    def require(ok: bool, detail: str) -> None:
        if not ok:
            raise AssertionError(detail)


    def audit(book: str) -> tuple[int, int]:
        base = ROOT / "books" / book
        qa = json.loads((base / "qa.json").read_text(encoding="utf-8"))
        main = (base / "main.tex").read_text(encoding="utf-8")
        expected = list(range(START, MAX_END + 1))
        require(qa.get("base_verified") == 0,
                f"{book}: keep this extension workspace QA independent from restored original-book QA")
        require(qa.get("extension_approved") == 0,
                f"{book}: drafts cannot be marked final without source comparison")
        require(qa.get("extension_drafted") == len(expected),
                f"{book}: draft count discrepancy")
        require(qa.get("extension_draft_ids") == expected,
                f"{book}: expected uninterrupted 501-1000 ledger")
        items = qa.get("draft_items", [])
        require(len(items) == len(expected),
                f"{book}: draft_items entry count mismatch")

        require(r"\input{extension-topics}" in main,
                f"{book}: thematic publication input missing")
        batches = list(iter_source_batches(base))
        require(len(batches) == 91,
                f"{book}: expected 91 preserved source batches")
        require(len({name for _, name, _ in batches}) == 91,
                f"{book}: duplicate historical batch name")
        if qa.get("source_consolidation_20261203"):
            require(len({path for path, _, _ in batches}) == 7,
                    f"{book}: expected seven consolidated source files")

        actual_ids: list[int] = []
        titles: list[str] = []
        proof_chars = 0
        question_chars = 0
        entries: dict[int, tuple[str, str, str, str]] = {}
        for path, historical_name, source in batches:
            require(path.is_file(), f"{book}: missing TeX chapter {path}")
            require(source.count(r"\[") == source.count(r"\]"),
                    f"{path}: unbalanced display math delimiters")
            for env in ("pmatrix", "bmatrix", "cases", "aligned", "split", "vmatrix"):
                require(source.count(r"\begin{" + env + "}") ==
                        source.count(r"\end{" + env + "}"),
                        f"{path}: unbalanced {env} environment")
            headings = list(HEADING.finditer(source))
            require(headings, f"{path}: empty chapter")
            for ix, match in enumerate(headings):
                id_ = int(match.group(1))
                title = match.group(2).strip()
                body = source[match.end():
                              headings[ix + 1].start() if ix + 1 < len(headings)
                              else len(source)]
                require(r"\paragraph{题目}" in body and
                        r"\paragraph{证明}" in body,
                        f"{book} #{id_}: no question+proof pair")
                before, after = body.split(r"\paragraph{题目}", 1)
                question, proof = after.split(r"\paragraph{证明}", 1)
                require("证明题" in before and
                        (r"\textbf{卷种" in before or r"\textbf{适用" in before),
                        f"{book} #{id_}: not scoped as proof question")
                require(len(question.strip()) >= 48,
                        f"{book} #{id_}: question too short")
                require(len(proof.strip()) >= 200,
                        f"{book} #{id_}: proof too short")
                require(not any(placeholder in proof for placeholder in BAD_SHORTCUTS),
                        f"{book} #{id_}: proof contains a shortcut marker")
                actual_ids.append(id_)
                titles.append(title)
                question_chars += len(question.strip())
                proof_chars += len(proof.strip())
                entries[id_] = (title, before, path.relative_to(base).as_posix(), historical_name)
            require(source.count(r"\section*{例") == len(headings),
                    f"{path}: malformed or uncounted exercise heading")
        require(actual_ids == expected,
                f"{book}: actual source IDs differ from 501..1000: {actual_ids}")
        require(len(set(titles)) == len(titles),
                f"{book}: repeated exact proof title")
        counts = Counter(item.get("id") for item in items)
        require(set(counts.values()) == {1} and sorted(counts) == expected,
                f"{book}: duplicate/missing qa item IDs")
        for item in items:
            id_ = item["id"]
            require(item.get("topic") and item.get("scope") and item.get("file"),
                    f"{book} #{id_}: incomplete QA metadata")
            require(item["topic"] == entries[id_][0],
                    f"{book} #{id_}: QA topic diverges from TeX title")
            require(item["scope"] in entries[id_][1],
                    f"{book} #{id_}: QA scope diverges from TeX")
            require((base / item["file"]).is_file() and item["file"] == entries[id_][2],
                    f"{book} #{id_}: QA file link missing or misassigned")
            if qa.get("source_consolidation_20261203"):
                require(item.get("source_batch") == "chapters/" + entries[id_][3],
                        f"{book} #{id_}: historical batch provenance mismatch")
            if book.startswith("xiandai") and (
                "概率" in item["scope"] or "数理统计" in item["scope"]
            ):
                require("数二" not in item["scope"] and
                        "数一/三" in item["scope"],
                        f"{book} #{id_}: probability wrongly tagged maths II")
        return question_chars, proof_chars


    def main() -> None:
        total = 0
        for book in BOOKS:
            qchars, pchars = audit(book)
            print(f"PASS {book}: 500 consecutive proof drafts (501-1000), "
                  f"questions {qchars} chars, proofs {pchars} chars, "
                  "91 preserved source batches with source/ledger/main linkage")
            total += 500
        print(f"PASS total: {total} drafted proof exercises; original book examples "
              "tracked in restored historical original-book projects; extension final approvals 0 per book.")
        print("LIMIT: NO mathematical final review, original-500 comparison, "
              "full cross-repo semantic dedup, or XeLaTeX/PDF acceptance.")


    main()

# 历史来源：check_proof_appendices.py
def run_appendices():
    """Structure and provenance gate for the two open-ended genuine-exam appendices.

    This checks source IDs, citations, source-tier labels, files, and indexes.
    It does not certify the mathematics or the legal right to republish a whole exam.
    """

    import json
    import re
    from pathlib import Path
    from build_proof_books import read_exam_sources, read_book_preface

    ROOT = Path(__file__).resolve().parents[1]
    BOOKS = ["gaoshu-zhengming-1000", "xiandai-gaitong-zhengming-1000"]
    ALLOWED = {"postgraduate": "kaoyan",
               "national-college-math-competition": "cmc"}
    FORBIDDEN = ("TODO", "待补", "草稿", "占位", "未完成证明")
    seen_ids: set[str] = set()
    seen_original_positions: set[tuple[str, int, str, int, str]] = set()
    total = 0
    verified_total = 0
    provisional_total = 0

    for book_name in BOOKS:
        folder = ROOT / "books" / book_name
        manifest_path = folder / "appendix.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        records = manifest["entries"]
        embedded = manifest.get("layout") == "embedded-exam-source-v1"
        assert embedded, (book_name, "unsupported appendix layout")
        blocks = read_exam_sources(folder)
        index_path = folder / "appendix.tex"
        index = index_path.read_text(encoding="utf-8")
        file_set = set()
        for item in records:
            item_id = item["id"]
            kind = item["kind"]
            relative = item["source_entry"] if embedded else item["file"]
            if embedded:
                assert item["file"] == "appendix.tex", (item_id, "wrong active file")
            assert kind in ALLOWED, (item_id, kind)
            assert relative.startswith(ALLOWED[kind] + "/"), (item_id, relative)
            assert item_id not in seen_ids, ("duplicate id", item_id)
            seen_ids.add(item_id)
            position = (kind, int(item["year"]), item["paper"],
                        int(item["problem_number"]), item["scope"])
            assert position not in seen_original_positions, ("repeated original", position)
            seen_original_positions.add(position)
            verified = item["source_verified"]
            assert type(verified) is bool, (item_id, "source_verified must be bool")
            assert item["source_url"].startswith("https://"), item_id
            if verified:
                assert item["question_statement"] == "paraphrased from the exam original", item_id
                verified_total += 1
            else:
                assert item.get("origin_file_title"), (item_id, "missing user source title")
                assert int(item.get("origin_page", 0)) > 0, (item_id, "missing user source page")
                assert "user-library-compilation" in item.get("source_authentication", ""), item_id
                assert "not independently checked" in item.get("question_statement", ""), item_id
                provisional_total += 1
            assert relative not in file_set, ("duplicate file", relative)
            file_set.add(relative)
            body = blocks[relative]
            assert r"\subsection*{" in body, item_id
            assert r"\textbf{题目" in body, item_id
            assert r"\textbf{证明" in body, item_id
            assert r"\href{" in body, item_id
            if not verified:
                assert ("尚未" in body or "尚待" in body or "未与官方" in body), (item_id, "provenance warning must appear in printed text")
            live_body = "\n".join(line for line in body.splitlines()
                                  if not line.lstrip().startswith("%"))
            assert all(word not in live_body for word in FORBIDDEN), item_id
            tex_input = r"\input{appendices/" + relative.removesuffix(".tex") + "}"
            if not embedded:
                assert tex_input in index, ("missing TeX index", tex_input)
        discovered = set(blocks)
        if embedded:
            assert not (folder / "appendices").exists(), (book_name, "obsolete appendix directory")
        assert discovered == file_set, (book_name, "orphan or missing indexed files",
                                        sorted(discovered - file_set),
                                        sorted(file_set - discovered))
        indexed = set(re.findall(r"\\input\{appendices/([^}]+)\}", index))
        expected = {x.removesuffix(".tex") for x in file_set}
        assert indexed == (set() if embedded else expected), (book_name, indexed ^ expected)
        main = (folder / "main.tex").read_text(encoding="utf-8")
        assert r"\input{appendix.tex}" in main, book_name
        assert r"\input{original-chapters}" in main, book_name
        assert "原书" in read_book_preface(folder)
        print(f"{book_name}: {len(records)} traceable appendix proofs, {len(discovered)} indexed source entries")
        total += len(records)

    assert total > 0
    print(f"TOTAL: {total} source-traced proof entries")
    print(f"EXTERNAL-CHECKED: {verified_total}; USER-COMPILATION PENDING ORIGINAL CROSS-CHECK: {provisional_total}")
    assert total == verified_total + provisional_total
    print("Only mechanical provenance checks passed; mathematics and licensing need separate review.")

# 历史来源：check_combined_proof_books.py
def run_combined():
    """Audit lossless original-book + 501–1000 + authentic-exam appendix integration.

    No printed source is rewritten by this check. This verifies traceable files and
    per-original-section answer matching; it is not an independent mathematics
    peer review or a publication-rights determination.
    """

    from collections import Counter
    import json
    from pathlib import Path
    import re
    from build_proof_books import iter_source_batches, read_exam_sources

    ROOT = Path(__file__).resolve().parents[1]
    BOOKS = [
        ("gaoshu-zhengming-1000", "calculus-proof-examples-500", "calculus", 345, 11),
        ("xiandai-gaitong-zhengming-1000",
         "linear-algebra-probability-proof-examples-500",
         "linear-algebra", 494, 5),
    ]
    IMPORT = re.compile(r"\\input\{chapters/([^}]+)\}")
    IMPORTED = re.compile(r"\\input\{\.\./([^/]+)/chapters/([^}]+)\}")
    TOKENS = re.compile(
        r"\\begin\{(?P<env>ProofSection|SolutionSection|ProofChapterItems)\}"
        r"\{(?P<section>[^}]+)\}"
        r"|\\(?P<kind>ProofProblem|ProofSolution)\{(?P<number>[^}]+)\}"
    )
    VOLUME = re.compile(r"\\renewcommand\{\\sourcevolume\}\{([^}]+)\}")
    TOTAL_ORIGINAL = 0
    TOTAL_EXTENSION = 0
    TOTAL_EXAM = 0

    for new_slug, old_slug, initial_volume, expected_original, expected_exams in BOOKS:
        new_dir = ROOT / "books" / new_slug
        old_dir = ROOT / "books" / old_slug
        old_master = (old_dir / "main.tex").read_text(encoding="utf-8")
        new_master = (new_dir / "main.tex").read_text(encoding="utf-8")
        index = (new_dir / "original-chapters.tex").read_text(encoding="utf-8")
        old_chapters = IMPORT.findall(old_master)
        indexed = IMPORTED.findall(index)
        assert len(old_chapters) == (7 if new_slug.startswith("gaoshu") else 14)
        original_qa = json.loads((old_dir / "qa.json").read_text(encoding="utf-8"))
        assert [row["file"] for row in original_qa["chapters"]] == ["chapters/" + p for p in old_chapters]
        assert indexed == [(old_slug, p) for p in old_chapters], (
            new_slug, "historical source chapter list differs from recovered original")
        assert r"\input{original-chapters}" in new_master, new_slug
        assert r"\input{../../tools/latex/proof-legacy-compat.tex}" in new_master
        assert r"\input{appendix.tex}" in new_master
        assert new_master.index(r"\input{original-chapters}") < (
            new_master.index(r"\input{extension-topics}"))
        assert "原书习题及解析" in new_master and "现有扩展证明题" in new_master
        assert r"\input{extension-topics}" in new_master, new_slug

        original_ids = Counter()
        solution_ids = Counter()
        volume = initial_volume
        for line in index.splitlines():
            match = VOLUME.search(line)
            if match:
                volume = match.group(1)
            match = IMPORTED.search(line)
            if not match:
                continue
            src_slug, source_file = match.groups()
            assert src_slug == old_slug
            text = (old_dir / "chapters" / source_file).read_text(encoding="utf-8")
            row = next(row for row in original_qa["chapters"] if row["file"] == "chapters/" + source_file)
            markers = re.findall(r"(?m)^% BEGIN ORIGINAL SOURCE: (.+)$", text)
            ends = re.findall(r"(?m)^% END ORIGINAL SOURCE: (.+)$", text)
            assert len(markers) == 2 and markers == ends, (source_file, "source boundary markers")
            assert row["original_source_files"] == ["chapters/" + name for name in markers]
            assert text.count(r"\ifdefined\SourceSolutionsDivider") == 1
            assert len(re.findall(r"(?m)^\s*\\SourceSolutionsDivider\s*$", text)) == 1
            assert len(re.findall(r"\\ProofProblem\{", text)) == row["count"]
            assert len(re.findall(r"\\ProofSolution\{", text)) == row["solution_count"] == row["count"]
            current_section = None
            for token in TOKENS.finditer(text):
                if token.group("env"):
                    current_section = token.group("section")
                else:
                    assert current_section, (source_file, "unnamed source section")
                    key = (volume, current_section, token.group("number"))
                    if token.group("kind") == "ProofProblem":
                        original_ids[key] += 1
                    else:
                        solution_ids[key] += 1
        assert sum(original_ids.values()) == expected_original, (
            new_slug, "original problem count", sum(original_ids.values()))
        assert sum(solution_ids.values()) == expected_original, (
            new_slug, "original solution count", sum(solution_ids.values()))
        assert original_ids == solution_ids, (
            new_slug, "missing/mismatched original answers",
            sorted((original_ids - solution_ids).items())[:12],
            sorted((solution_ids - original_ids).items())[:12])
        assert all(n == 1 for n in original_ids.values()), (new_slug, "duplicate originals")

        # The generator's 501–1000 numbering is independently checked by
        # tools/check_proof_1000_series.py, including source title and proof pairing.
        extension_batches = list(iter_source_batches(new_dir))
        assert len(extension_batches) == 91, (new_slug, len(extension_batches))
        extension_numbers = []
        for path, historical_name, source in extension_batches:
            extension_numbers.extend(
                int(x) for x in re.findall(r"\\section\*\{例\s*(\d+)\\quad", source)
            )
        assert len(extension_numbers) == 500 and sorted(extension_numbers) == list(range(501,1001)), (
            new_slug, "existing extension corrupted")

        manifest = json.loads((new_dir / "appendix.json").read_text(encoding="utf-8"))
        exam_entries = manifest["entries"]
        assert len(exam_entries) == expected_exams, (new_slug, "appendix count")
        appendix_index = (new_dir / "appendix.tex").read_text(encoding="utf-8")
        exam_blocks = read_exam_sources(new_dir)
        if manifest.get("layout") == "embedded-exam-source-v1":
            assert all(e["file"] == "appendix.tex" and e["source_entry"] in exam_blocks for e in exam_entries)
            assert set(exam_blocks) == {e["source_entry"] for e in exam_entries}
        else:
            assert all(
                ("\\input{appendices/" + e["file"][:-4] + "}") in appendix_index
                and (new_dir / "appendices" / e["file"]).is_file()
                for e in exam_entries
            ), (new_slug, "exam source missing or not indexed")
        assert len({e["id"] for e in exam_entries}) == len(exam_entries)

        original_count = len(original_ids)
        TOTAL_ORIGINAL += original_count
        TOTAL_EXTENSION += len(extension_numbers)
        TOTAL_EXAM += len(exam_entries)
        print(
            f"{new_slug}: original {original_count} paired question/proof records; "
            f"extension 500 unmodified numbered slots; appendix {len(exam_entries)}; "
            f"merged original chapters {len(old_chapters)}"
        )

    assert (TOTAL_ORIGINAL, TOTAL_EXTENSION, TOTAL_EXAM) == (839,1000,16)
    print("PASS: all 1855 original/extension/appendix entries are source-reachable")
    print("Note: historical old-book 655/506 supplementary items remain archived separately")
    print("Static structure and source identity only: no claim of mathematical peer review or successful PDF compilation")

# 历史来源：check_proof_reader_editions.py
def run_reader():
    """Audit the two publication-ready reader TeX files.

    Checks chapter counts, stable IDs, question/proof pairs, and the thematic
    classification ledger. This is structural QA, not a mathematics peer review.
    """

    import csv
    from pathlib import Path
    import re

    ROOT = Path(__file__).resolve().parents[1]
    SPECS = [
        ("gaoshu-zhengming-1000", 10, 7),
        ("xiandai-gaitong-zhengming-1000", 11, 14),
    ]
    HEADING = re.compile(r"\\ProofExampleHeading\{(\d+)\}\{([^{}]+)\}")
    CHAPTER = re.compile(r"\\ProofTopicChapter\{([^{}]+)\}")
    QUESTION = r"\begin{ProofStatement}"
    QUESTION_END = r"\end{ProofStatement}"
    PROOF = r"\ProofAnswerLabel"
    END = r"\ProofExampleEnd"
    BANNED = ("TODO", "证明略", "待补证明", "草稿", "待审核", "批次录入", "原始占位")


    def require(test: bool, message: str) -> None:
        if not test:
            raise AssertionError(message)


    for slug, chapter_count, original_chapters in SPECS:
        book = ROOT / "books" / slug
        main = (book / "main.tex").read_text(encoding="utf-8")
        generated = (book / "extension-topics.tex").read_text(encoding="utf-8")
        index = (book / "original-chapters.tex").read_text(encoding="utf-8")
        with (book / "classification.csv").open(encoding="utf-8-sig", newline="") as f:
            ledger = list(csv.DictReader(f))

        require(r"\input{extension-topics}" in main, f"{slug}: reader input absent")
        require(r"\input{original-chapters}" in main, f"{slug}: original input absent")
        require(generated.count(QUESTION) == 500, f"{slug}: missing question labels")
        require(generated.count(QUESTION_END) == 500, f"{slug}: unclosed question blocks")
        require(generated.count(PROOF) == 500, f"{slug}: missing proof labels")
        require(generated.count(END) == 500, f"{slug}: missing example dividers")
        require(len(ledger) == 500, f"{slug}: wrong classification ledger length")

        matches = list(HEADING.finditer(generated))
        require(len(matches) == 500, f"{slug}: unexpected heading count")
        ids = [int(m.group(1)) for m in matches]
        require(sorted(ids) == list(range(501, 1001)), f"{slug}: missing or duplicate IDs")

        reader_chapters = [m.group(1) for m in CHAPTER.finditer(generated)]
        require(len(reader_chapters) == chapter_count, f"{slug}: topic chapter count wrong")
        require(len(set(reader_chapters)) == chapter_count, f"{slug}: duplicate topic chapters")
        require(index.count(r"\SourceChapter{题面}") == original_chapters,
                f"{slug}: restored original chapter count wrong")
        source_refs = re.findall(r"\\input\{(\.\./[^/]+/chapters/[^}]+)\}", index)
        require(len(source_refs) == original_chapters, f"{slug}: original merged chapter references")
        for source_ref in source_refs:
            chapter_source = (book / source_ref).read_text(encoding="utf-8")
            require(chapter_source.count(r"\ifdefined\SourceSolutionsDivider") == 1 and
                    len(re.findall(r"(?m)^\s*\\SourceSolutionsDivider\s*$", chapter_source)) == 1,
                    f"{slug}: original question/proof divider missing: {source_ref}")
        require(r"\SourceSolutionsDivider" not in index, f"{slug}: duplicate solution divider in index")
        require(r"\SourceChapter{解析}" not in index, f"{slug}: duplicate solution chapter")
        require(all(not re.search(r"\b" + re.escape(term) + r"\b", generated)
                    for term in BANNED), f"{slug}: workflow/draft text in reader")

        ledger_title = {int(row["id"]): row["topic"] for row in ledger}
        ledger_topic = {int(row["id"]): row["chapter"] for row in ledger}
        require(set(ledger_title) == set(ids), f"{slug}: ledger IDs differ")
        for i, m in enumerate(matches):
            id_ = int(m.group(1))
            require(m.group(2) == ledger_title[id_], f"{slug}: title differs for {id_}")
            preceding = generated[:m.start()]
            previous_chapter = list(CHAPTER.finditer(preceding))[-1].group(1)
            require(previous_chapter == ledger_topic[id_],
                    f"{slug}: classified to wrong reader chapter: {id_}")
            body_end = matches[i + 1].start() if i + 1 < len(matches) else len(generated)
            body = generated[m.end():body_end]
            for tag in (QUESTION, QUESTION_END, PROOF, END):
                require(tag in body, f"{slug}: incomplete problem/proof block {id_}")
            require(body.index(QUESTION) < body.index(QUESTION_END) < body.index(PROOF) < body.index(END),
                    f"{slug}: wrong block order for {id_}")
            require(len(body.split(QUESTION,1)[1].split(QUESTION_END,1)[0].strip()) > 20,
                    f"{slug}: short or empty question {id_}")
            require(len(body.split(PROOF,1)[1].split(END,1)[0].strip()) > 100,
                    f"{slug}: short or empty proof {id_}")

        print(f"PASS {slug}: {original_chapters} restored chapters, "
              f"{chapter_count} extension chapters, 500 complete paired entries.")
    print("Reader structure QA passed; full XeLaTeX and mathematical review remain separate.")

GROUPS = {
    'extension': run_extension,
    'appendices': run_appendices,
    'combined': run_combined,
    'reader': run_reader,
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group', choices=['all', 'source', *GROUPS], default='all')
    args = parser.parse_args()
    selected = list(GROUPS) if args.group == 'all' else (['extension', 'appendices'] if args.group == 'source' else [args.group])
    for group in selected:
        print(f'=== {group} ===')
        GROUPS[group]()

if __name__ == '__main__':
    main()
