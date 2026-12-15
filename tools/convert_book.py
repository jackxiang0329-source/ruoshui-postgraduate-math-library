#!/usr/bin/env python3
"""Extract mathematical manuscripts; status always unverified until human review."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
import fitz
from ocr_policy import coverage_stats, attempts, is_publishable_tier
from rename_chapter_files import filename_title

ROOT=Path(__file__).resolve().parents[1]
HEADING=re.compile(r"^\s{0,3}#{1,5}\s+(.+)\s*$")
CHAPTER=re.compile(r"^(第[0-9一二三四五六七八九十百零〇两]+[章篇节]|Chapter\s+\d+|高等数学|线性代数|概率论与数理统计)",re.I)
IMAGE=re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
SUBJECTS=[
    ("线性代数",re.compile(r"行列式|矩阵|线性方程组|向量组|特征值|特征向量|二次型|线性空间")),
    ("概率论与数理统计",re.compile(r"概率论|随机事件|随机变量|概率分布|数字特征|大数定律|中心极限定理|参数估计|假设检验|数理统计")),
    ("高等数学",re.compile(r"高等数学|微积分|函数|极限|连续|导数|微分|积分|级数|微分方程|多元|空间解析几何|曲线|曲面积分|无穷")),
]
def subject_for(title, previous, exam):
    for name, pattern in SUBJECTS:
        if pattern.search(title):
            if exam=="数学二" and name=="概率论与数理统计":
                return "待分科"
            return name
    return previous or "待分科"


def run(cmd,cwd=None,timeout=300):
    return subprocess.run(cmd,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=timeout)

def pdf_audit(src):
    with fitz.open(src) as d:
        pages=len(d)
        ns=min(pages,40)
        sample=sorted(set(round(i*(pages-1)/max(1,ns-1)) for i in range(ns)))
        empty=sum(len(d[i].get_text().strip()) < 40 for i in sample)
        return {"pages":pages,"sample_pages":len(sample),
                "near_empty_samples":empty,"scanned_likelihood":round(empty/max(len(sample),1),3),
                "bookmarks":[{"level":a,"title":b,"page":c} for a,b,c in d.get_toc()][:1000]}

def mine(src,work,scanned,notes):
    output=work/"parsed.md"
    # Model inference can fail on CPU-only runners; retain explicit degraded tiers.
    # Basic ONNX models are provisioned on CPU runners. Standard requires
    # separately provisioned VLM weights and explicit operator opt-in.
    choices=attempts(scanned,enable_standard=os.getenv("MINERU_ENABLE_STANDARD")=="1")
    for tier,mode,limit in choices:
        # Never accept a Markdown file left behind by a failed prior tier.
        output.unlink(missing_ok=True)
        cmd=["mineru-kit","parse",str(src),"-o",str(output),"--tier",tier]
        if mode: cmd += ["--ocr-mode",mode]
        try:
            p=run(cmd,cwd=work,timeout=limit)
            if p.returncode==0 and output.exists() and output.stat().st_size>80:
                if mode == "txt":
                    notes.append("MinerU Flash 仅提取 PDF 文字层；公式、插图和页面覆盖未经识别，不得发布整书")
                elif tier == "flash":
                    notes.append("MinerU Flash OCR 只保留诊断；未达到 Basic/Standard 数学公式识别门禁")
                return output.read_text("utf-8",errors="replace"), ("flash-txt" if mode == "txt" else tier)
            notes.append("MinerU "+tier+" failed: "+p.stdout[-1000:])
        except Exception as e:
            notes.append("MinerU "+tier+": "+str(e)[:400])
    return None,"failed"

def text_fallback(src):
    with fitz.open(src) as d:
        return "\n\n".join("## 原PDF第%d页\n\n%s"%(i+1,p.get_text()) for i,p in enumerate(d)
                          if len(p.get_text().strip())>10)

def figures(md, work, output, notes):
    """Never copy source-page images into LaTeX: require an editable drawing.

    Retain a diagnostic reference only. Any unresolved diagram makes the OCR
    package incomplete and ineligible for promotion, even if TeX compiles.
    """
    def pending(match):
        ref = Path(match.group(2).strip().strip('"')).name[:100]
        notes.append("插图缺失：必须使用 TikZ/PGFPlots 重绘并逐图复核：" + ref)
        return "**[原图待 TikZ/PGFPlots 矢量重绘；不能以截图代替：" + ref + "]**"
    return IMAGE.sub(pending, md)

def chapters(md):
    lines=md.splitlines(keepends=True)
    hits=[(i,m.group(1).strip().strip("*_")) for i,line in enumerate(lines)
          if (m:=HEADING.match(line)) and CHAPTER.match(m.group(1).strip().strip("*_"))]
    if not hits: return [("章节待识别",md)]
    ans=[]
    if hits[0][0]>0 and "".join(lines[:hits[0][0]]).strip():
        ans.append(("前言与目录","".join(lines[:hits[0][0]])))
    for j,(i,title) in enumerate(hits):
        end=hits[j+1][0] if j+1<len(hits) else len(lines)
        ans.append((title,"".join(lines[i:end])))
    return ans

def make_master(book,parts):
    title=book["title"].replace("\\","").replace("{","").replace("}","")
    metadata=book["year"]+" / "+book["exam"]+" / OCR 初稿"
    pre=[
      r"\documentclass[UTF8,12pt,oneside,openany]{ctexbook}",
      r"\usepackage{fontspec}",
      r"\setCJKmainfont{Noto Serif CJK SC}",
      r"\setCJKsansfont{Noto Sans CJK SC}",
      r"\setCJKmonofont{Noto Sans Mono CJK SC}",
      r"\usepackage[a4paper,margin=24mm,headheight=16pt]{geometry}",
      r"\usepackage{amsmath,amssymb,amsthm,mathtools,graphicx,booktabs,longtable,tabularx,array}",
      r"\usepackage{float,wrapfig,caption,multirow,xcolor,hyperref,fancyhdr,ulem}",
      r"\usepackage{fvextra,framed}",
      r"\hypersetup{colorlinks=true,linkcolor=black,urlcolor=blue}",
      r"\setlength{\parindent}{2em}",
      r"\setlength{\emergencystretch}{3em}",
      r"\graphicspath{{figures/}}",
      r"\newcommand{\tightlist}{}",
      r"\newcommand{\pandocbounded}[1]{#1}",
      r"\newcommand{\passthrough}[1]{#1}",
      r"\pagestyle{fancy}\fancyhf{}\fancyhead[R]{\small "+title+"}",
      r"\fancyfoot[C]{\thepage}",
      r"\title{"+title+"}",
      r"\author{若水数学资料 · 自动识别未校对版本}",
      r"\date{"+metadata+"}",
      r"\begin{document}\frontmatter\maketitle\tableofcontents\mainmatter"
    ]
    return "\n".join(pre+[r"\input{chapters/"+p+"}" for p in parts]+[r"\end{document}",""])

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--book",required=True)
    args=ap.parse_args()
    manifest=json.loads((ROOT/"docs/book-catalog.json").read_text("utf-8"))["books"]
    book=next(x for x in manifest if x["id"]==args.book)
    src=(ROOT/book["source"]).resolve()
    out=ROOT/"generated"/book.get("folder", "books/"+book["title"]+"/"+book["year"]+"/"+book["exam"])
    out.mkdir(parents=True,exist_ok=True)
    notes=[]
    state={"id":book["id"],"title":book["title"],"original":book["source"],
           "year":book["year"],"exam":book["exam"],"verified":False,"status":"starting",
           "draft_complete":False,"notes":notes}
    try:
        digest=hashlib.sha256()
        with src.open("rb") as stream:
            for block in iter(lambda:stream.read(4*1024*1024),b""):
                digest.update(block)
        state["source_sha256"]=digest.hexdigest()
        state.update(pdf_audit(src))
        with fitz.open(src) as original:
            page_index=[]
            for i,page in enumerate(original):
                raw=page.get_text("text")
                page_index.append({"page":i+1,"text_chars":len(raw),
                                   "embedded_images":len(page.get_images(full=False)),
                                   "text_layer_near_empty":len(raw.strip())<40})
            (out/"page_audit.json").write_text(
                json.dumps({"source":book["source"],"pages":page_index},
                           ensure_ascii=False,indent=2)+"\n","utf-8")
        scanned=state["scanned_likelihood"]>=0.5
        state["scanned_candidate"]=scanned
        with tempfile.TemporaryDirectory() as tmp:
            work=Path(tmp)
            md,tier=mine(src,work,scanned,notes)
            state["engine"]="mineru-"+tier
            if md is None and not scanned:
                md=text_fallback(src)
                state["engine"]="pymupdf-degraded"
                notes.append("原生文字层降级: 数学公式、排版与图表均须逐页核对")
            if not md:
                state["status"]="needs_ocr" if scanned else "conversion_failed"
                return
            state["ocr_coverage"]=coverage_stats(md,state["pages"])
            if not state["ocr_coverage"]["passes_minimum_density_screen"]:
                state["status"]="insufficient_text_coverage"
                notes.append("OCR 输出相对原 PDF 页数过短，疑似截断或大量漏页；保留诊断，不生成整书")
                return
            md=figures(md,work,out,notes)
            subdir=out/"chapters"
            subdir.mkdir(exist_ok=True)
            names=[]
            index=[]
            current_subject=None
            for i,(title,text) in enumerate(chapters(md),1):
                stem=f"{i:03d}-{filename_title(title)}"
                subject=subject_for(title,current_subject,book["exam"])
                if subject!="待分科": current_subject=subject
                chapterdir=subdir
                f=chapterdir/(stem+".md")
                f.write_text(text,"utf-8")
                p=run(["pandoc",str(f),"-f","markdown+tex_math_dollars+raw_tex",
                       "-t","latex","--top-level-division=chapter","--wrap=none",
                       "-o",str(chapterdir/(stem+".tex"))],cwd=out,timeout=240)
                ok=p.returncode==0
                relative=stem
                if ok: names.append(relative+".tex")
                else: notes.append("章节转换失败 "+stem+": "+p.stdout[-300:])
                index.append({"chapter":title,"subject":subject,
                              "markdown":"chapters/"+relative+".md",
                              "tex":"chapters/"+relative+".tex" if ok else None})
            state["chapters"]=index
            state["detected_chapters"]=len(index)
            state["successful_tex_chapters"]=len(names)
            state["failed_tex_chapters"]=len(index)-len(names)
            state["recognized_characters"]=len(md)
            state["subjects"]=sorted(set(x["subject"] for x in index))
            state["subject_inference"]="inferred from chapter headings only; review required"
            state["needs_formula_review"]=True
            structured = any(CHAPTER.match(x["chapter"]) for x in index)
            state["chapter_structure_detected"] = structured
            if not structured:
                notes.append("章节标题尚无法可靠识别，全部集中在待分章文件")
            if scanned: notes.append("扫描 OCR 初稿，必须核对所有数学表达式")
            state["missing_figures"]=sum("插图缺失" in item for item in notes)
            if state["missing_figures"]:
                state["needs_figure_review"]=True
            # A PDF that compiles but silently omits a failed chapter or figure is
            # NOT a complete book. Keep its diagnostics in the artifact, never
            # publish it to books/ as an apparently finished volume.
            complete=(bool(names) and len(names)==len(index)
                      and state["missing_figures"]==0
                      and structured
                      and is_publishable_tier(tier))
            state["draft_complete"]=complete
            if complete:
                (out/"main.tex").write_text(make_master(book,names),"utf-8")
                state["status"]="draft_unverified"
            elif len(names)<len(index):
                state["status"]="pandoc_partial_failed" if names else "pandoc_failed"
            elif state["missing_figures"]:
                state["status"]="missing_figures_unverified"
            elif not structured:
                state["status"]="chapter_structure_unverified"
            else:
                state["status"]="low_fidelity_ocr_not_publishable"
            if not complete:
                notes.append("未满足整书完整性门禁：不生成可发布 main.tex；仅保留诊断及章节草稿")
    except Exception as exc:
        state["status"]="conversion_failed"
        notes.append(type(exc).__name__+": "+str(exc)[:800])
    finally:
        (out/"qa.json").write_text(json.dumps(state,ensure_ascii=False,indent=2)+"\n","utf-8")
        print(book["id"],state["status"],state.get("pages"),state.get("engine"))
if __name__=="__main__": main()
