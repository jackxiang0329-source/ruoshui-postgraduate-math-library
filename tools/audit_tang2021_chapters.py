#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""汤家凤2021数学一第3—6章覆盖审计；所有历史专项断言按独立函数原样维护。"""
import argparse

# 原脚本：audit_tang2021_ch03_84_frames.py
def run_ch03():
    """汤2021数学一基础篇第3章：原题—独立解析84框一一对应检查。
    运行：python tools/audit_tang2021_ch03_84_frames.py
    本脚本只验证结构及引用，不会宣称84题全部数学证明已经过终审。
    """
    from collections import Counter
    from pathlib import Path
    import re
    from audit_2021_solution_coverage import merged_sources

    ROOT = Path(__file__).resolve().parents[1] / "books" / "tang1800-2021-m1"
    PARTS = [
        "015-中值定理与一元函数微分学应用入门1-22-仅题干.tex",
        "016-中值定理与微分学应用-入门23及基础1-18.tex",
        "017-中值定理与微分学应用-基础19-32.tex",
        "018-中值定理与微分学应用-基础33-51.tex",
    ]
    SOLS = [
        "基础篇-高等数学-第03章-中值定理入门1至22题解析.tex",
        "基础篇-高等数学-第03章-入门23与基础01至32解析.tex",
        "基础篇-高等数学-第03章-基础33至51补充解析.tex",
        "2026-11-12-基础中值定理43原印双根命题反证唯一根.tex",
    ]
    CHAPTER = "chapters/003-基础篇-高等数学-第03章-中值定理与一元函数微分学应用.tex"

    def src_key(label):
        m = re.fullmatch(r"(入门|基础)（中值）(\d+)(（\d+）)?", label)
        if not m:
            raise AssertionError(f"未知原题标签：{label}")
        prefix = "I" if m.group(1) == "入门" else "B"
        return f"{prefix}{int(m.group(2))}{m.group(3) or ''}"

    def answer_key(label, index):
        if index == 0:
            m = re.fullmatch(r"第(\d+)题(（\d+）)?", label)
            if not m:
                raise AssertionError(f"入门解析格式异常：{label}")
            return f"I{int(m.group(1))}{m.group(2) or ''}"
        m = re.fullmatch(r"(入门|基础)(\d+)(（\d+）)?", label)
        if not m:
            raise AssertionError(f"解析格式异常：{label}")
        return f"{'I' if m.group(1)=='入门' else 'B'}{int(m.group(2))}{m.group(3) or ''}"

    def main():
        chapter_text = (ROOT / CHAPTER).read_text(encoding="utf-8")
        blocks = merged_sources(chapter_text)
        def source(kind, name):
            key = f"{kind}/{name}"
            if blocks:
                return blocks[key]
            return (ROOT / key).read_text(encoding="utf-8")
        def linked(name):
            return f"solutions/{name}" in blocks if blocks else (
                rf"\input{{solutions/{name}}}" in chapter_text)
        source_keys = []
        answer_keys = []
        for file in PARTS:
            txt = source("parts", file)
            source_keys += [src_key(x) for x in re.findall(r"\\problem\{([^{}]+)\}", txt)]
        for i, file in enumerate(SOLS[:3]):
            txt = source("solutions", file)
            answer_keys += [answer_key(x, i) for x in re.findall(r"\\paragraph\{([^{}]+)\}", txt)]
        special = source("solutions", SOLS[-1])
        if ("基础篇·中值定理43" not in special
                or special.count(r"\begin{solution}") != 1
                or special.count(r"\end{solution}") != 1):
            raise AssertionError("第43题单独勘误解析异常，可能发生漏解")
        answer_keys.append("B43")
        src, ans = Counter(source_keys), Counter(answer_keys)
        print(f"源题/分问：{sum(src.values())}; 解析框：{sum(ans.values())}")
        print(f"源题重复：{[k for k,v in src.items() if v>1]}")
        print(f"解析重复：{[k for k,v in ans.items() if v>1]}")
        missing, extra = src - ans, ans - src
        print(f"缺少解析：{list(missing.elements())}")
        print(f"有解析却没有原题：{list(extra.elements())}")
        chapter = (ROOT / CHAPTER).read_text(encoding="utf-8")
        for solution_file in SOLS:
            if not linked(solution_file):
                raise AssertionError(f"章节没有引用：{solution_file}")
        assert len(PARTS)==4 and len(SOLS)==4
        assert sum(src.values())==84 and sum(ans.values())==84
        assert not missing and not extra
        assert all(v==1 for v in src.values()) and all(v==1 for v in ans.values())
        print("PASS: 基础篇第3章84/84原题/分问均有且仅有1份被引用的解析")
        print("注意：这是结构核验，数学证明逐题终审与PDF编译仍未结束")

    main()

# 原脚本：audit_tang2021_ch04_107_frames.py
def run_ch04():
    """汤2021数学一基础篇第4章：107原题/分问框对应107解析环境。
    直接检查仓库中的part、solution和chapter引用，拒绝只凭文件数宣称完整。
    运行: python tools/audit_tang2021_ch04_107_frames.py
    这只是结构与题号检查；不等于全书数学证明终审。
    """
    from collections import Counter
    from pathlib import Path
    import re
    from audit_2021_solution_coverage import merged_sources

    ROOT = Path(__file__).resolve().parents[1] / "books" / "tang1800-2021-m1"
    PARTS = [
        "019-不定积分入门填空1-14-题干优先-解析待补.tex",
        "020-不定积分入门解答15-22-题干优先-解析待补.tex",
        "021-不定积分基础填空1-8及选择9-10-题干优先-解析待补.tex",
        "022-不定积分基础解答11-25-题干优先-解析待补.tex",
        "023-不定积分基础解答26-59-原题题干优先.tex",
    ]
    SOLUTIONS = [
        "基础篇-高等数学-第04章-不定积分-入门填空1至14独立解析.tex",
        "基础篇-高等数学-第04章-不定积分-入门解答15至22独立解析.tex",
        "基础篇-高等数学-第04章-不定积分-基础填空1至8及选择9至10独立解析.tex",
        "基础篇-高等数学-第04章-不定积分-基础解答11十问独立解析.tex",
        "基础篇-高等数学-第04章-不定积分-基础解答12至25独立解析.tex",
        "基础篇-高等数学-第04章-不定积分-基础解答26至59含分问独立解析.tex",
    ]
    CHAPTER = "chapters/004-基础篇-高等数学-第04章-不定积分.tex"

    def main():
        chapter_text = (ROOT / CHAPTER).read_text(encoding="utf-8")
        blocks = merged_sources(chapter_text)
        def source(kind, name):
            key = f"{kind}/{name}"
            if blocks:
                return blocks[key]
            return (ROOT / key).read_text(encoding="utf-8")
        def linked(name):
            return f"solutions/{name}" in blocks if blocks else (
                rf"\input{{solutions/{name}}}" in chapter_text)
        original, solved = [], []
        for file in PARTS:
            s = source("parts", file)
            original.extend(re.findall(r"\\problem\{([^{}]+)\}", s))
        for file in SOLUTIONS:
            s = source("solutions", file)
            labels = re.findall(r"\\begin\{solution\}\\textbf\{([^{}]+)\.\}", s)
            if len(labels) != s.count(r"\begin{solution}") or len(labels) != s.count(r"\end{solution}"):
                raise AssertionError(f"解析环境与编号不成对：{file}")
            solved.extend(labels)
        src, ans = Counter(original), Counter(solved)
        missing, extra = src - ans, ans - src
        chapter = (ROOT / CHAPTER).read_text(encoding="utf-8")
        unused = [file for file in SOLUTIONS if not linked(file)]
        print("原题/分问框：",sum(src.values()),"独立解析：",sum(ans.values()))
        print("缺解标签：",list(missing.elements()))
        print("无题解析：",list(extra.elements()))
        print("重复题号：",[(k,v) for k,v in src.items() if v>1])
        print("重复解号：",[(k,v) for k,v in ans.items() if v>1])
        print("章节未引用的解析文件：",unused)
        assert len(PARTS)==5 and len(SOLUTIONS)==6
        assert sum(src.values())==107 and sum(ans.values())==107
        assert not missing and not extra and not unused
        assert all(n==1 for n in src.values()) and all(n==1 for n in ans.values())
        print("PASS: 不定积分107/107逐题/分问有且仅有一个被引用的解析")
        print("限制：没有宣称107份数学证明均正确，也没有宣称整书XeLaTeX编译通过")

    main()

# 原脚本：audit_tang2021_ch05_109_frames.py
def run_ch05():
    """汤2021数学一基础篇第5章：109题/分问的原题、解析和章节引用严格一一对应。
    运行：python tools/audit_tang2021_ch05_109_frames.py
    结构校验与数学证明终审、PDF编译是不同任务：本脚本不进行后两者。
    """
    from collections import Counter
    from pathlib import Path
    import re
    from audit_2021_solution_coverage import merged_sources

    ROOT = Path(__file__).resolve().parents[1] / "books" / "tang1800-2021-m1"
    PARTS = [
     "024-定积分及其应用-入门练习1-21-仅原题.tex",
     "025-定积分及其应用-基础填空1-13-仅原题.tex",
     "026-定积分及其应用-基础选择14-22-仅原题.tex",
     "027-定积分及其应用-基础解答23-29-仅原题.tex",
     "028-定积分及其应用-基础解答30-47.tex",
     "029-定积分及其应用-基础解答48-63-不含附图64.tex",
     "030-基础篇-定积分补遗64含图.tex",
     "031-定积分及其应用-基础解答65-77-仅题目.tex",
    ]
    SOLS = [
     "基础篇-高等数学-第05章-定积分及其应用-入门1至21含双问独立解析.tex",
     "基础篇-高等数学-第05章-定积分及其应用-基础填空1至13独立解析.tex",
     "基础篇-高等数学-第05章-定积分及其应用-基础选择14至22及解答23至29独立解析.tex",
     "基础篇-高等数学-第05章-定积分及其应用-基础解答30至47独立解析.tex",
     "基础篇-高等数学-第05章-定积分及其应用-基础解答48至63含分问独立解析.tex",
     "基础篇-高等数学-第05章-定积分及其应用-解答64至77除76独立解析.tex",
     "2026-11-12-汤2021基础定积分76浮力条件解析.tex",
    ]
    CHAPTER = "chapters/005-基础篇-高等数学-第05章-定积分及其应用.tex"

    def main():
        chapter_text = (ROOT / CHAPTER).read_text(encoding="utf-8")
        blocks = merged_sources(chapter_text)
        def source(kind, name):
            key = f"{kind}/{name}"
            if blocks:
                return blocks[key]
            return (ROOT / key).read_text(encoding="utf-8")
        def linked(name):
            return f"solutions/{name}" in blocks if blocks else (
                rf"\input{{solutions/{name}}}" in chapter_text)
        problems = []
        answers = []
        for path in PARTS:
            text = source("parts", path)
            problems += re.findall(r"\\problem\{([^{}]+)\}", text)
        for path in SOLS:
            text = source("solutions", path)
            labels = re.findall(r"\\begin\{solution\}\\textbf\{([^{}]+)\.\}", text)
            if len(labels) != text.count(r"\begin{solution}") or len(labels) != text.count(r"\end{solution}"):
                raise AssertionError(f"解答环境或标题损坏: {path}")
            answers.extend(labels)
        a,b=Counter(problems),Counter(answers)
        missing,orphan=a-b,b-a
        chapter=(ROOT/CHAPTER).read_text(encoding="utf-8")
        unlinked=[x for x in SOLS if not linked(x)]
        print(f"第5章原题/分问数={sum(a.values())}，解析={sum(b.values())}")
        print("缺失解析:",list(missing.elements()))
        print("有解无题:",list(orphan.elements()))
        print("源题重复:",[(x,y) for x,y in a.items() if y>1])
        print("解析重复:",[(x,y) for x,y in b.items() if y>1])
        print("章节未引入:",unlinked)
        assert sum(a.values())==109 and sum(b.values())==109
        assert not missing and not orphan and not unlinked
        assert len(a)==109 and len(b)==109
        assert all(n==1 for n in a.values()) and all(n==1 for n in b.values())
        print("PASS：第5章109/109题/分问均有且只有1个正式引用的解析框")
        print("注意：不代表所有数学解答均已经独立终审或XeLaTeX整书编译成功")

    main()

# 原脚本：audit_tang2021_ch06_39_frames.py
def run_ch06():
    """汤2021数学一基础篇第6章：39个题/分问逐字匹配39个解答框。
    运行：python tools/audit_tang2021_ch06_39_frames.py
    此脚本仅验证覆盖/编号/引用；不是39题数学证明终审。
    """
    from collections import Counter
    from pathlib import Path
    import re
    from audit_2021_solution_coverage import merged_sources

    ROOT=Path(__file__).resolve().parents[1]/"books"/"tang1800-2021-m1"
    PARTS=[
     "032-向量代数与空间解析几何-入门填空1-5.tex",
     "033-向量代数与空间解析几何-入门6-10、基础1-27-仅题目.tex",
    ]
    SOLS=[
     "基础篇-空间解析几何-入门1至10基础填空1至12选择13至15独立解析.tex",
     "基础篇-空间解析几何-基础解答16至27含分问独立解析.tex",
    ]
    CHAPTER="chapters/006-基础篇-高等数学-第06章-向量代数与空间解析几何.tex"

    def main():
        chapter_text = (ROOT / CHAPTER).read_text(encoding="utf-8")
        blocks = merged_sources(chapter_text)
        def source(kind, name):
            key = f"{kind}/{name}"
            if blocks:
                return blocks[key]
            return (ROOT / key).read_text(encoding="utf-8")
        def linked(name):
            return f"solutions/{name}" in blocks if blocks else (
                rf"\input{{solutions/{name}}}" in chapter_text)
        src=[];sol=[]
        for f in PARTS:
            txt=source("parts", f)
            src.extend(re.findall(r"\\problem\{([^{}]+)\}",txt))
        for f in SOLS:
            txt=source("solutions", f)
            labels=re.findall(r"\\begin\{solution\}\\textbf\{([^{}]+)\.\}",txt)
            assert len(labels)==txt.count(r"\begin{solution}")==txt.count(r"\end{solution}"),f
            sol.extend(labels)
        a,b=Counter(src),Counter(sol)
        chapter=(ROOT/CHAPTER).read_text(encoding="utf-8")
        missing=a-b;extra=b-a
        unused=[f for f in SOLS if not linked(f)]
        print("原题/分问:",len(src),"独立解析:",len(sol))
        print("缺解:",list(missing.elements()),"孤立解:",list(extra.elements()),"未引用文件:",unused)
        print("重复:",[(k,v) for k,v in a.items() if v!=1],[(k,v) for k,v in b.items() if v!=1])
        assert len(src)==39 and len(sol)==39
        assert len(a)==39 and len(b)==39 and not missing and not extra and not unused
        assert all(v==1 for v in a.values()) and all(v==1 for v in b.values())
        print("PASS：基础篇第6章39/39原题与解答一一对应；数学与XeLaTeX终审仍待进行")

    main()

GROUPS = {
    "ch03": run_ch03,
    "ch04": run_ch04,
    "ch05": run_ch05,
    "ch06": run_ch06,
}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--group', choices=['all', *GROUPS], default='all')
    args = parser.parse_args()
    for name, run in GROUPS.items():
        if args.group in ('all', name):
            print(f'=== {name} ===')
            run()

if __name__ == '__main__':
    main()
