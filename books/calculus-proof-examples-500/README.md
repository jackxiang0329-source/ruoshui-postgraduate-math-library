# 高等数学证明题500例解析

## 1000 题扩展版

扩展版收录 345 道原书主编号题和 655 道增补题，共 1000 题。原书按原印编号，增补题按本册连续编号。每道题都有证明及题面与解析往返链接。增补题有带卷别及题号的真题改编，也有按题族编排的专题训练。

第五轮原位替换 76 道增补题，累计替换 354 道。「提高证明」均附完整证明。全书仍有 285 道旧专题训练。

[扩展版 PDF](expanded.pdf) · [LaTeX 入口](expanded.tex) · [增补题质检记录](expansion-qa.json) · [试卷与其他参考资料](expansion-sources.md)

| 增补专题 | 题数 |
| --- | ---: |
| 极限、连续与数列 | 95 |
| 一元微分、凸性与中值定理 | 140 |
| 一元积分与反常积分 | 110 |
| 多元微分、极值与不等式 | 90 |
| 重积分、曲线积分与曲面积分 | 90 |
| 数项级数与幂级数 | 85 |
| 常微分方程与应用 | 45 |

在本目录运行 `TEXINPUTS=../../tools/latex//: latexmk -xelatex -bibtex- -interaction=nonstopmode -halt-on-error expanded.tex` 可重编扩展版。

## 原书校订版

徐兵主编。底本为高等教育出版社 2007 年 5 月第 1 版，ISBN 978-7-04-021399-7。

## 进度

已完成 6 批录入，累计 345 题。第 6 批新增常微分方程初步 17 题，题面对应原印第 69–71 页，解析参考范围为第 492–505 页。补录原版内容简介和前言。题面页序等于原印页码加 10。以原印编号统计主编号题，分问及变式归入所属题号。每题配有独立解析。原书的另解、变式及评注均已逐题对照复核。逐题页码与校订注见核对记录。

| 批次 | 范围 | 状态 |
| --- | --- | --- |
| 1 | 极限 | 29 道题面及独立解析已排版 |
| 2 | 连续性、导数与微分、微分中值定理 | 70 道题面及独立解析已排版 |
| 3 | 导数的应用、证明不等式、一元积分前两节 | 84 道题面及独立解析已排版 |
| 4 | 换元与分部积分、反常积分、多元函数微分学 | 71 道题面及独立解析已排版 |
| 5 | 多元函数积分学、无穷级数 | 74 道题面及独立解析已排版 |
| 6 | 常微分方程初步、卷首与全书编号、页码和链接总校 | 17 道题面及独立解析已排版 |

## 逐题逐页质检

第九轮逐题复核高数 1.7「常微分方程初步」全章的 17 道主编号题，核对原印题面第 69–71 页和解析第 492–505 页。高数已完成全部 345 道主编号题的逐题质检。逐题页码、勘误和补证见 [核对记录](qa.json) 中的 `manual_quality_review`。

## 原书另解、变式与评注复核

第二十六轮对照原印题面第 67–71 页、解析第 483–505 页，逐题复核 「幂级数」7 题、「常微分方程初步」17 题 的另解、变式与评注。累计复核 345/345 道主编号题所附内容。全册原书另解、变式与评注的逐题复核已完成。逐题结论见 [核对记录](qa.json) 的 `source_supplement_review`。

## 构建

在本目录使用含 Noto Serif CJK SC、Noto Sans CJK SC、Noto Sans Mono CJK SC 的 TeX Live 环境执行以下命令。

```bash
TEXINPUTS=../../tools/latex//: latexmk -xelatex -bibtex- -interaction=nonstopmode -halt-on-error main.tex
```

[重排 PDF](main.pdf) · [主稿](main.tex) · [核对记录](qa.json)

## 2026-12-03 增补正文合稿

原有增补题面和解析分卷合并至 [expansion-contents.tex](expansion-contents.tex)，保持 `ExtProblem`/`ExtSolution` 题号一一对应与原排版顺序，原有增补QA及历史PDF不改动；旧源码见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/1243898dd876e3f1e03217f75f3fff81f9e67a13/books/calculus-proof-examples-500/expansion)。尚未重新编译。

## 目录扁平化

原书版与扩展版共用 `frontmatter.tex`（含原封面），通过 `ExpandedBook` 选择原有版式；增补正文 `expansion-contents.tex` 由旧 `expansion/contents.tex` 原样迁移（Git blob 不变）。入口仍为 `main.tex`、`expanded.tex`，PDF与QA不变。原目录见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/65f18ab29e4bb5c9b04e991f9cf0f90c984eb6e7/books/calculus-proof-examples-500/expansion)。本次未重新编译。

## 公共模板与卷首合并

共用 [ElegantBook 类](../../tools/latex/elegantbook.cls)，原两份类文件 Git blob 完全一致，主稿设置相对搜索路径；推荐从本书目录使用 `TEXINPUTS=../../tools/latex//: latexmk -xelatex -bibtex- main.tex`（Linux/macOS）以优先加载仓库共享类。原版内容简介与前言无损合并到 `frontmatter.tex` 的末尾，原版与扩展版仍共用该入口。旧源码见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/a9daf1b5253dd8396f9cc4f315b19605fd6c79bf/books/calculus-proof-examples-500/source-frontmatter.tex)。本次未重新全书编译。

## 原书章节合稿（第十七轮）

14份题面/解析分卷合并为7份正式章节，统一 `NNN-主题.tex`。345道原题与345份解析原文无损内嵌；保留原分卷名称标记及QA的 `original_source_files`。原书版保留原题面/解析章标题，合订版使用原有解析分隔样式。旧分卷见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/4d191b9cfb48485b07a0daa1dfc0de85630bd420/books/calculus-proof-examples-500/chapters)。尚未重新编译。

第二十三轮：原书版与扩展版的封面完整合入 `frontmatter.tex` 开头，保留 `ExpandedBook` 版式条件、原 `\frontmatter` 切换位置及原执行顺序；旧独立封面见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/a7a345a4a82eb87ec78265dcf5443a69b09ed062/books/calculus-proof-examples-500/cover.tex)。本次未重新全书编译。
