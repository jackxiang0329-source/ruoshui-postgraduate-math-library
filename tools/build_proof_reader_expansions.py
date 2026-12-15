#!/usr/bin/env python3
# coding: utf-8
"""Reorganize unchanged 501–1000 source questions and proofs into reader topics.

Original source batches are read individually even when stored in consolidated files; generation does not edit source or QA data. Source scope, workflow
status and batch headings are deliberately omitted from the reader edition.
"""
from __future__ import annotations
from pathlib import Path
from build_proof_books import parse_book, GAOSHU_TOPICS, LINEAR_TOPICS

ROOT = Path(__file__).resolve().parents[1]
SERIES = [
    ("gaoshu-zhengming-1000", "gaoshu", GAOSHU_TOPICS),
    ("xiandai-gaitong-zhengming-1000", "linear", LINEAR_TOPICS),
]

def generate(slug: str, kind: str, topics: list[tuple[str,str]]) -> None:
    folder = ROOT / "books" / slug
    problems = parse_book(folder, kind)
    lines = ["% GENERATED FILE — edit chapters/*.tex, not this view."]
    used = []
    for number, (name, _) in enumerate(topics):
        group = sorted((p for p in problems if p.category == number), key=lambda p: p.id)
        if not group:
            raise ValueError(f"{slug}: empty category: {name}")
        lines.append(rf"\ProofTopicChapter{{{name}}}")
        for p in group:
            if not p.question.strip() or not p.solution.strip():
                raise ValueError(f"{slug}: empty exercise {p.id}")
            used.append(p.id)
            lines.extend([
                rf"\ProofExampleHeading{{{p.id}}}{{{p.title}}}",
                r"\begin{ProofStatement}",
                p.question.strip(),
                r"\end{ProofStatement}",
                r"\ProofAnswerLabel",
                p.solution.strip(),
                r"\ProofExampleEnd",
                "",
            ])
    if sorted(used) != list(range(501,1001)):
        raise ValueError(f"{slug}: incomplete or duplicated example IDs")
    (folder/"extension-topics.tex").write_text("\n".join(lines)+"\n", encoding="utf-8")
    print(f"{slug}: {len(used)} original question/proof pairs in {len(topics)} reader chapters.")

if __name__ == "__main__":
    for slug, kind, topics in SERIES:
        generate(slug, kind, topics)
