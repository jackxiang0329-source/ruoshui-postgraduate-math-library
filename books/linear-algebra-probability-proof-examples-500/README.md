# 线性代数、概率论与数理统计证明题500例解析

## 1000 题扩展版

扩展版收录 494 道原书主编号题和 506 道增补题，共 1000 题。原书按原印编号，增补题按本册连续编号。每道题都有证明及题面与解析往返链接。增补题有带卷别及题号的真题改编，也有按题族编排的专题训练。

第五轮原位替换 26 道增补题，累计替换 287 道。「提高证明」均附完整证明。全书仍有 202 道旧专题训练，其中线性代数 70 道、概率统计 132 道。

[扩展版 PDF](expanded.pdf) · [LaTeX 入口](expanded.tex) · [增补题质检记录](expansion-qa.json) · [试卷与其他参考资料](expansion-sources.md)

| 增补专题 | 题数 |
| --- | ---: |
| 行列式、矩阵恒等式与矩阵幂 | 58 |
| 秩、向量组与线性方程组 | 62 |
| 相似、特征值与对角化 | 63 |
| 二次型、正交投影和极值 | 57 |
| 事件、条件概率与离散分布 | 55 |
| 联合分布、变换与条件结构 | 56 |
| 数字特征、不等式与极限定理 | 62 |
| 抽样分布、估计与检验 | 93 |

在本目录运行 `TEXINPUTS=../../tools/latex//: latexmk -xelatex -bibtex- -interaction=nonstopmode -halt-on-error expanded.tex` 可重编扩展版。

## 原书校订版

肖马成、周概容编著。底本为高等教育出版社 2008 年 1 月第 1 版，ISBN 978-7-04-022663-8。

## 进度

已完成 6 批录入，累计 494 题。第 6 批新增参数估计 28 题及假设检验与比较 8 题，题面对应原印第 213–222 页，解析参考范围为第 452–494 页。补录原版内容简介、前言和参考书目。题面页序等于原印页码加 13。以原印编号统计主编号题，分问及变式归入所属题号。每题配有独立解析。原书的另解、变式及评注均已逐题对照复核。逐题页码与校订注见核对记录。

| 批次 | 范围 | 状态 |
| --- | --- | --- |
| 1 | 行列式 | 20 道题面及独立解析已排版 |
| 2 | 矩阵、向量、线性方程组 | 110 道题面及独立解析已排版 |
| 3 | 特征值与特征向量、二次型、随机事件和概率 | 117 道题面及独立解析已排版 |
| 4 | 随机变量及其分布、多维随机变量的分布 | 97 道题面及独立解析已排版 |
| 5 | 随机变量的数字特征、中心极限定理、抽样分布 | 114 道题面及独立解析已排版 |
| 6 | 参数估计、假设检验与比较、卷首与全书编号、页码和链接总校 | 36 道题面及独立解析已排版 |

## 逐题逐页质检

第十一轮逐题复核最后 57 道主编号题，包括正态总体的常用抽样分布、极限抽样分布（21 题），参数估计（28 题）与假设检验（8 题）。对照原印题面第 207–222 页、解析第 433–494 页。全书已完成 494/494 道主编号题的质检。每题的原印页码、核验结论与勘误见 [核对记录](qa.json) 中的 `manual_quality_review`。

## 原书另解、变式与评注复核

第二十九轮对照原印题面第 213–222 页、解析第 452–494 页，逐题复核 「未知参数的点估计」12 题、「求估计量的方法」7 题、「正态总体参数的估计」5 题、「非正态总体参数的区间估计」4 题、「假设检验的两类错误」2 题、「正态总体参数的显著性检验」3 题、「比率的显著性检验」3 题 的另解、变式与评注。累计复核 494/494 道主编号题所附内容。全册原书另解、变式与评注的逐题复核已完成。逐题结论见 [核对记录](qa.json) 的 `source_supplement_review`。

## 构建

在本目录使用含 Noto Serif CJK SC、Noto Sans CJK SC、Noto Sans Mono CJK SC 的 TeX Live 环境执行以下命令。

```bash
TEXINPUTS=../../tools/latex//: latexmk -xelatex -bibtex- -interaction=nonstopmode -halt-on-error main.tex
```

[重排 PDF](main.pdf) · [主稿](main.tex) · [核对记录](qa.json)

## 2026-12-03 增补正文合稿

原有增补题面和解析分卷合并至 [expansion-contents.tex](expansion-contents.tex)，保持 `ExtProblem`/`ExtSolution` 题号一一对应与原排版顺序，原有增补QA及历史PDF不改动；旧源码见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/1243898dd876e3f1e03217f75f3fff81f9e67a13/books/linear-algebra-probability-proof-examples-500/expansion)。尚未重新编译。

## 目录扁平化

原书版与扩展版共用 `frontmatter.tex`（含原封面），通过 `ExpandedBook` 选择原有版式；增补正文 `expansion-contents.tex` 由旧 `expansion/contents.tex` 原样迁移（Git blob 不变）。入口仍为 `main.tex`、`expanded.tex`，PDF与QA不变。原目录见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/65f18ab29e4bb5c9b04e991f9cf0f90c984eb6e7/books/linear-algebra-probability-proof-examples-500/expansion)。本次未重新编译。

## 公共模板与卷首合并

共用 [ElegantBook 类](../../tools/latex/elegantbook.cls)，原两份类文件 Git blob 完全一致，主稿设置相对搜索路径；推荐从本书目录使用 `TEXINPUTS=../../tools/latex//: latexmk -xelatex -bibtex- main.tex`（Linux/macOS）以优先加载仓库共享类。原版内容简介与前言无损合并到 `frontmatter.tex` 的末尾，原版与扩展版仍共用该入口。旧源码见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/a9daf1b5253dd8396f9cc4f315b19605fd6c79bf/books/linear-algebra-probability-proof-examples-500/source-frontmatter.tex)。本次未重新全书编译。

## 原书章节合稿（第十七轮）

28份题面/解析分卷合并为14份正式章节，统一 `NNN-主题.tex`。494道原题与494份解析原文无损内嵌；保留原分卷名称标记及QA的 `original_source_files`。原书版保留原题面/解析章标题，合订版使用原有解析分隔样式。旧分卷见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/4d191b9cfb48485b07a0daa1dfc0de85630bd420/books/linear-algebra-probability-proof-examples-500/chapters)。尚未重新编译。

第二十三轮：原书版与扩展版的封面完整合入 `frontmatter.tex` 开头，保留 `ExpandedBook` 版式条件、原 `\frontmatter` 切换位置及原执行顺序；旧独立封面见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/a7a345a4a82eb87ec78265dcf5443a69b09ed062/books/linear-algebra-probability-proof-examples-500/cover.tex)。本次未重新全书编译。

第二十四轮：26条原书参考书目无损并入 `main.tex` 的原输入位置，保持扩展版正文之前的顺序；旧文件见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/ee071e9dca052a7e98a1db425a074bcbbe1cbab1/books/linear-algebra-probability-proof-examples-500/source-bibliography.tex)。本次未重新编译。
