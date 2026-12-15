# 线性代数与概率统计证明题专题集

本目录是两本证明题合订项目之一。**当前正式排版入口为 [main.tex](main.tex)，不是历史 PDF 或新增批次目录。**

## 正文收录与边界

| 内容 | 已入库数量 | 正式排版 |
| --- | ---: | --- |
| 原著校订题面与对应证明 | 494 道主编号题、494 份解析 | 14 个原书知识章，题面和证明同章 |
| 自编扩展题 | 500 道（稳定编号 501—1000） | 11 个专题章，每题后接完整证明 |
| 考研及大学生数学竞赛真题 | 5 道附录条目 | 独立附录，保留来源 |
| 合计 | 999 条 | 不是声称原书有 500 个主编号 |

原著题面与解析来自仓库中已经恢复的 [原书校订工程](../linear-algebra-probability-proof-examples-500/)，**该记录数量不能等同于完整纸本原书已经逐页终审**。扩展题的 500 道是当前生成源，不代表题目已通过全部数学同行审核。读者版只展示数学内容、必要的著作权和题源说明；质检数据留在 [qa.json](qa.json) 和 [附录来源清单](appendix.json) 中。

## 唯一正式读者版结构

- [main.tex](main.tex)：统一合订入口；原书、扩展题、真题附录按次序收录。
- [original-chapters.tex](original-chapters.tex)：原书章节索引；引用而不修改 [源章节](../linear-algebra-probability-proof-examples-500/chapters/)。
- [chapters/](chapters/)：7 个统一编号扩展题源码文件，内嵌保留91个历史批次边界；作为题目及证明的权威源。
- [extension-topics.tex](extension-topics.tex)：从合稿源按主题生成的可阅读正文；题面与证明连续呈现，**不在此文件手动录题**。
- [main.tex](main.tex) 内含带来源边界标记的完整出版前言。
- [appendix.tex](appendix.tex) · [appendix.json](appendix.json)：考研与竞赛试题及来源记录。
- [线性代数与概率统计证明题-历史扩展题校样.pdf](线性代数与概率统计证明题-历史扩展题校样.pdf)：仅历史扩展题校样，**不是新版合订 PDF**。

## 构建与质检

从仓库根目录先运行：

```bash
python3 tools/build_proof_reader_expansions.py
python3 tools/check_proof_books.py --group extension
python3 tools/check_proof_books.py --group appendices
python3 tools/check_proof_books.py --group combined
python3 tools/check_proof_books.py --group reader
```

随后在 `books/xiandai-gaitong-zhengming-1000/` 目录中运行两轮 XeLaTeX，以完成目录和 PDF 内部链接的更新。自动构建配置见 [build-combined-proof-series.yml](../../.github/workflows/build-combined-proof-series.yml)。仅当编译与检验成功后，才以 `线性代数与概率统计证明题-合订版.pdf` 作为正式可读版本；文件不存在或 CI 失败时不应将旧版 PDF 冒充最新版本。

## 学术与权利说明

原著：肖马成、周概容《线性代数、概率论与数理统计证明题500例解析》。原著权益归原作者及相关权利人所有。本整理项目不是出版社授权再版，也不以工程静态审计代替数学论证终审。2026 年部分竞赛附录材料仍需要依据官方原卷进一步复核；证据链及具体项目放在仓库资料记录，不在正文反复铺陈。

## 2026-12-03 扩展题源码精简

第501—1000题的91份批次源码合并为7份连续题号文件，统一命名 `NNN-扩展证明题-起始号至结束号.tex`。原题、证明、适用范围、旧批次内容及顺序保留；生成器按内嵌批次边界提取，不把后续批次标题当作证明。逐题台账与分类CSV同步调整路径，旧文件名记录于 `source_batch`。原始文件见[整理前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/7952d9eb9767b0fd77064d1d8ff4bdd83b587132/books/xiandai-gaitong-zhengming-1000/chapters)。读者版按原专题生成，既有PDF和生成正文未改动；本轮未重新编译或完成数学终审。

## 2026-12-03 附录归并

5份真题源码按原排版顺序内嵌于 [appendix.tex](appendix.tex)，保留每题旧路径标记与原文；[appendix.json](appendix.json) 的 `file` 指向当前正文，`source_entry` 标记原条目。来源等级未提升。三份辅助说明集中于本README；原文见[归档快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/1243898dd876e3f1e03217f75f3fff81f9e67a13/books/xiandai-gaitong-zhengming-1000/)。

### xiandai-gaitong-zhengming-1000：历年真题证明题附录（来源分级）

本附录按原卷年份、卷种／届次、赛段、组别及题号持续扩充，**不以1000题为上限**。现有章节与原有扩展题一律保留，附录独立统计。

## 两级来源

- **公开试卷已核对题意：3道。** 这些条目来自公开可访问的具体卷题记录，完整出处和链接见 `appendix.json`；来源核对不等于官方版权授权或专家数学终审。
- **用户文件库整理版、尚待官方原卷交叉核验：2道。** 来源文件为《第十八届全国大学生数学竞赛初赛试题与解答.pdf》（2026年11月14日初赛），已按文件库页面录入题面、独立重写证明；`source_verified=false`，不能当成已经官方原卷核准的独立真题档案。

当前合计 **5道证明题（或明确证明小问）**。与不同组别完全相同的题目采用一份题解、记录其他组别来源的方式去重。本目录不收录纯计算题、仿题、无明确年份组别题号的混编题。

- `index.tex` 内 `kaoyan/` 来源标记对应考研真题。
- `index.tex` 内 `cmc/` 来源标记对应竞赛真题。
- `index.tex`：完整真题附录正文及索引。
- `manifest.json`：真题ID、来源URL、原卷位置、核验等级、重复来源、独立证明信息。
- `tools/check_proof_books.py`：全仓来源索引与排重静态检查。

后续对第十八届整理版完成官方试卷逐题交叉核验后，才可以更改 `source_verified` 为 `true` 并更新相应题目来源证明；不能仅因为赛事确实举办过就认定整理版每道题已核实。原书习题的完整合入另走 `original/verified/`，不能拿现有扩展题或附录题冒充原著第1—500题。


---

### 合订版索引说明

`original-chapters.tex` 仅保存**原著已恢复章节的引用顺序**。请不要在这里再建立“题面章／解析章”，也不要直接复制原著内容。

- 原书：肖马成、周概容，共 494 个恢复工程中的主编号题解配对，按 14 个知识章编排。
- 扩展：编号 501—1000 的 500 道题目及完整证明，按 11 个知识专题由生成器重排。
- 附录：5 条独立真题条目。

完整合订从 [main.tex](main.tex) 编译；统一排版设置在 [proof-reader-style.tex](../../tools/latex/proof-reader-style.tex)，旧源码兼容层为 [proof-legacy-compat.tex](../../tools/latex/proof-legacy-compat.tex)。原书题面与解析的链接和节号依据原著校订工程保留，原始文件不作破坏性修改。题目核对进度和来源等级只在仓库内部的 QA 记录中维护。

新增原著文件、数学内容修订或附录核验均应先修改源文件，再运行 [生成器](../../tools/build_proof_reader_expansions.py) 与 [一致性检查](../../tools/check_proof_books.py)。**历史 `线性代数与概率统计证明题-历史扩展题校样.pdf` 是扩展题预览，不是已验收的合订书。** 两册完整 PDF 的编译成功情况以 GitHub Actions 结果为准。


---

### 原书全部习题与解析——完整保留式并入计划

本目录用于在取得**原书真实完整底稿且具备相应复制、编排和公开传播权限**时，逐题加入原书所有习题与解析。与现有 `chapters/` 扩展题不同，原书题解必须逐页追踪，不得用扩展题重复计数或占位。

1. 原书扫描/PDF（含封面、版权页、目录、习题和答案）的合法可用副本及使用权限核对材料。
2. 所有题目以作者原书印刷题号、版本、页码核对；卷种和章节由本编排统一，原题号保留在来源记录。
3. 每道题形成完整题面+完整解析、原书位置/章节、题型及来源核验记录。原书若有原解，标注“原书解析”；自行补解则明确“编者补充证明”。
4. 已核验的TeX章节后续放入 `original/verified/`，与现有 `chapters/` 完全分离；出版生成程序自动纳入，但目前不存在任何假冒原书内容的 `verified` 条目。
5. 按统一排版验收，并检查与现有扩展题及真题附录的相似性。不得删除、重写或替换现有扩展章节。

**2026-11-22 新状态：已从 GitHub 历史分支恢复原书校订工程 `books/linear-algebra-probability-proof-examples-500/`，含494道主编号题和494份解析，以及原书页码、QA及历史PDF。此处 `original/verified/` 仍为空，因为旧版宏与新版编排尚未转换；不再将此解释为“仓库里没有原书题解”。详细资料见 [恢复记录](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/bf4cc75a7ced6efa1379ea244f3fea80e924109b/docs/PROOF-SOURCE-RECOVERY-2026-11-22.md)。**


## 目录扁平化补充

原著引用索引 `original-chapters.tex` 和专题生成文件 `extension-topics.tex` 直接置于书籍根目录。未获批准的历史候选题、候选CSV与旧扩展预览TeX移入[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/1c3844f7c22fab89ef6d71cfad36f21663a83a0d/books/xiandai-gaitong-zhengming-1000/)，历史PDF保留不动；逐题候选状态仍由现行 `qa.json` 保存。正式正文及附录不作数学修改。

附录扁平化：正文 `appendix.tex` 原 Git blob 不变，`appendix.json` 保留各题历史 `source_entry`，现行 `file` 改为 `appendix.tex`。原路径见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/97319eb23bc4f34aded2e078c98865eafbdcec84/books/xiandai-gaitong-zhengming-1000/appendices)。

## 出版目录扁平化

分类台账 [classification.csv](classification.csv) 与历史校样 PDF 原 blob 迁至书籍根目录。新版合订 PDF 仅在实际构建通过后生成 `线性代数与概率统计证明题-合订版.pdf`；编译中间文件置于 Runner 临时目录，不再在仓库创建 `publishing/`。历史路径见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/c83df42e1d6582a17b690ccb00583176fb9ce663/books/xiandai-gaitong-zhengming-1000/publishing)。

原书引用同步采用14份合并章节，共494道题面与解析；内容及顺序不变。原题与解析的分隔符移入共享章节，根据读者版宏选择原样式。旧来源见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/4d191b9cfb48485b07a0daa1dfc0de85630bd420/books/linear-algebra-probability-proof-examples-500/chapters)。

第二十三轮：前言全文无损内嵌于 `main.tex`，以 `% BEGIN BOOK PREFACE` 和 `% END BOOK PREFACE` 界定；生成器与质检器共用该边界提取。原件见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/a7a345a4a82eb87ec78265dcf5443a69b09ed062/books/xiandai-gaitong-zhengming-1000/preface.tex)。
