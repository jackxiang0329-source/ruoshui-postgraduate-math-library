# 若水考研数学仓库 · 统一维护规范 v3

## 固定结构

```text
ruoshui_math_kaoyan/
├── README.md
├── pdf/
│   ├── tang1800-2021-m1.pdf       # 与目录 ID 一致，不更改 PDF 字节
│   └── ...
├── books/
│   ├── README.md                  # 中文书目索引
│   ├── tang1800-2021-m1/
│   │   ├── README.md
│   │   ├── main.tex               # 唯一排版入口
│   │   ├── qa.json                # 原题与核验记录
│   │   └── chapters/
│   │       ├── 001-函数极限连续-基础选择.tex
│   │       ├── 002-导数与微分-填空题.tex
│   │       └── ...                # 新增只按序编号
│   └── wuzhongxiang-2027/
│       ├── main.tex               # 单文件手册：不必拆章节
│       ├── main.pdf               # 已有历史编译版
│       └── qa.json
├── reports/                        # 历史质检统一索引 README.md
├── tools/                          # 通用转换与验证工具
├── .github/workflows/              # 共享工作流
└── docs/                           # 精简版说明与历史归档入口
```

## 规则

1. **一书一目录。**路径恒为 `books/<stable-id>/`，例如 `zhang1000-2023-m1`、`lilin880-m1`。末尾 `m1` / `m2` 表示数学一／数学二；没有确切出版年份就不虚构年份（如 `lilin880-m1`）。版本/书名中文说明置于 README 和 `docs/book-catalog.json`。
2. **文件统一。**必备 `main.tex`、`qa.json`、`README.md`；TeX 正文统一采用 `chapters/001-实际主题.tex`、`002-实际主题.tex`：三位序号保留编排顺序，横线后必须是真实章节知识点、题型或原题范围，便于从文件名辨认内容；严禁只用 `001.tex`、`002.tex`。不得再用书名/版次/科目的多层文件夹；章节主题应同时保留在 TeX 标题和 QA 台账内。
3. **源 PDF 统一。**仅 `pdf/<stable-id>.pdf`，源文件原字节 Git blob 不变。原创习题无原始扫描 PDF，不纳入 `book-catalog.json 的 books` 的原书 PDF 批量 OCR。
4. **QA 真实。**增量录入需保留所有真实来源页、原题号、完整小问与原印选项、必要图形；未完成数学独立终审 / 官方答案校核 / 完整编译时，不升级审核状态。
5. **脚本与 Actions。**统一复用 `tools/` 与既有工作流；章节顺序检查运行 `python3 tools/check_tex_chapter_order.py`。OCR 与发布路径从 `book-catalog.json 的 books[].folder` 读取，禁止再用 `书名/未标年/数学一` 旧路径。结构检查 `tools/check_math_sources.py` 只能核实路径与题框等静态条件，**不替代出版数学终审**。
6. **自动录入。**每轮先读 `main` 的真实 SHA、本书 `main.tex` 和 `qa.json`；按文件名前三位数字识别已有顺序，在 `books/<id>/chapters/` 后按序添加“编号-章节实质标题.tex”，确保不重复题号、跨页条件或覆盖别人的提交。禁止按批次生成报告、来源 JSON 和一次性 QA 脚本。
7. **旧目录可逆。**更名前完整文件保存在 [archive/pre-unified-layout-2026-11-05](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/archive/pre-unified-layout-2026-11-05)。需要追溯单题的旧文件名称可参考 `qa.json` 中的 `original_source_files` 和归档 TeX；除明确用 Git 恢复外，不在主分支建旧路径兼容副本。

## 非考研内容

《数学中的当且仅当》是普通数学论述衍生习题，《通俗易懂的微积分》是未核实与当前考研原书同版的泛微积分参考。它们的 `books/` 源、原 PDF、目录项已从本仓库**主分支**移出；并非永久删除，归档分支原样保留。

## 验证界限

所有 `main.tex` 直接 `\\input` 目录路径、书目 PDF 路径及 QA 章文件映射应当可静态核对；本次更名不表示真实 XeLaTeX 全卷重新编译、出版社答案核验或 PDF 视觉终审已通过。旧工作流失败仍应以真实 Runner 日志为准，不能虚称成功。

## 2026-12-03 精简维护补充

- 主分支 `reports/README.md` 集中索引历史报告；旧 `reports/<book-id>/<report>.md` 原件在 [完整整理前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/ab8bfaba41e90b9f4f099883b5a3a28166c9f623/reports) 按原路径检索。历史 QA 中的旧路径是可追溯的档案路径，不表示主分支当前存在该文件。
- 保持 `books/<stable-id>/`、`main.tex`、`qa.json`、`README.md` 和三位序号中文章节命名；交付 PDF 使用中文书名、科目和版本标识，原始扫描件继续沿用稳定 ID。不得仅凭文件夹名删除被 TeX 或门禁引用的 parts、solutions、generated 等源码。
- 后续不按批次新增零散 Markdown；质量记录优先追加到书级 QA 或 README；真实编译日志和正式 PDF 依据构建与发布要求留存。

## 深度精简规则（2026-12-03）

正式章节已经逐题合并且不存在外部输入时，只保留 `main.tex`、`chapters/`、`qa.json`、`README.md` 及真实成品。历史 `parts/`、`solutions/` 可归档，但必须保留原始快照并维持来源核验；尚被编译或质检直接引用的文件不得删除。过关新千题数学二原始分段锁定于 [Git 快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/3e505bbc122323ac9bfff8e1f223c9419639254d/books/xinqianti-m2)，章节顺序检查要求完整 Git 历史。历史报告统一入口为 `reports/README.md`，不再创建书内重复报告目录。

## 高校真题与原创模拟卷命名（2026-12-03）

- 数学专业真题：`exam-index.md` 集中索引学校、科目、年份和来源行号；实际试卷 `chapters/NNN-学校-年份年-科目.tex`，不为仅有索引的学校创建独立目录。
- 原创模拟卷：批次审校记录合并到 `QA.md`，保留现有试卷源码、中文 PDF、可复现验证脚本及真实编译证据。后续不新增按日期命名的审校 Markdown。
- 双证明题历史批次通过 `reports/README.md` 链接固定 Git 快照，现行质量标准继续有效。

## 章节统一命名（2026-12-03）

具有分篇、学科及原书章号的书籍采用 `NNN-篇别-学科-第NN章-实际主题.tex`；综合测试卷统一 `NNN-综合篇测试卷一.tex` 等。不在完整章名中保留录入批次、补录字样或旧题号区间。张宇1000题2025数学二已按此调整；历史独立解析锁定于 [Git 快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/a9e12fb62a4a16d279736cbf0a4a09ca6b966800/books/zhang1000-2025-m2/solutions)。

## 汤家凤2021数学一章节合稿规则

已有独立正文的章不再拆分为批次。合稿时保留原 TeX 输入顺序、分组及逐段来源标记 `% BEGIN MERGED: parts/…` / `% END MERGED: parts/…`（解析同理），不更改数学内容；审计脚本从现行正式章节提取来源片段。第012—025章已合稿，其余章节仍沿用既有引用。旧文件仅在固定归档快照保留。

2026-12-03 第六轮：汤家凤2021数学一提高篇第026—048章全部合稿；累计第012—048章37章采用正式章节内嵌来源模式，第001—011章保留原输入路径。命名继续使用 `NNN-篇别-学科-第NN章-主题.tex`。

2026-12-03 第七轮：汤家凤2021数学一第001—048章均采用单章正式源码，旧 parts/、solutions/ 目录全部归档。新增修订直接进入 `chapters/NNN-篇别-学科-第NN章-主题.tex`，保留来源标记以供原有核验；专项检查支持内嵌片段。历史档案不再恢复为活跃重复文件。

## 双证明题扩展源码统一规则（2026-12-03）

两个扩展工程各使用7份 `chapters/NNN-扩展证明题-起始号至结束号.tex`，原始91批次由 `% BEGIN PROOF BATCH:` 与 `% END PROOF BATCH:` 注释标记保留，生成器按批次读取。QA每题 `file` 为当前文件，`source_batch` 为历史文件。正式专题阅读版仍按原主题生成，不创建零散新增批次文件。

## 附录及增补版集中维护

真题附录以 `appendix.tex` 为唯一正文，`appendix.json` 逐题保留 `source_entry`；不再设置单题子目录。旧扩展版的增补题面与解析统一维护 `expansion-contents.tex`，保持原题号及排版顺序。书籍附属说明集中至 README，历史原件保留于 Git 快照。

双证明题书籍根目录统一 `main.tex`、`original-chapters.tex`、`extension-topics.tex`、`qa.json`、`README.md`。保留 `chapters/`；旧候选与历史预览TeX移至固定历史快照。合订工作流只提交根目录中文命名的合订版 PDF 及生成专题源，避免再提交同内容的日期版PDF。

## 模拟卷构建证据统一规则（第十轮）

历史实测证据统一归并至 [QA.md 构建证据](../books/original-mock-15/QA.md#build-evidence)，保留固定提交链接与 blob SHA；可执行验证统一由 `verify.py` 维护。历史日志、目录、pdfinfo、SHA256 与验证输出从固定快照恢复，不再在当前主分支重复维护。中文审校PDF与TeX不移除。后续按真实构建与发布要求保存证据，完成批次后集中归档，不得虚构审核结果。

## 双证明题历史说明归档（第十一轮）

`reports/README.md` 是历史报告唯一集中入口；7份按日期命名的证明题历史说明原件固定于归档提交，当前 `docs/` 只保留现行规则、必要索引与来源数据。书目或README中的历史说明应使用固定提交链接；不得将旧阶段状态视为现状。

## 原书证明题扩展版扁平化（第十二轮）

两套原书工程仅保留 `chapters/` 正文子目录；`main.tex`、`expanded.tex` 共享 `frontmatter.tex`（含封面），由 `ExpandedBook` 条件选择原版式。旧 `expansion/contents.tex` 原 blob 移至 `expansion-contents.tex`，不再创建 `expansion/` 子目录。QA及PDF保留。历史原目录见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/65f18ab29e4bb5c9b04e991f9cf0f90c984eb6e7/)。

## 附录与解析扁平化（第十三轮）

双证明题真题附录统一根目录 `appendix.tex`、`appendix.json`，原正文 blob、题源标签和审核状态不变。汤家凤2023数学二第004章的独立解析内嵌到原输入位置，保留历史来源标记，旧 `solutions/` 目录归档。历史路径均可从[整理前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/97319eb23bc4f34aded2e078c98865eafbdcec84/)恢复。

## 专项审计统一入口（第十四轮）

- `python3 tools/audit_tang2021_chapters.py --group all`：第3—6章四组339题框覆盖审计；可按 `ch03` 至 `ch06` 选择。
- `python3 tools/audit_tang2021_math.py --group all`：六组157项历史数学独立计算；依赖 SymPy、mpmath，可用 `--help` 查看组名。
- `.github/workflows/audit-2021-solution-coverage.yml` 手动运行单书覆盖和全部专项门禁；通用OCR单元测试不再通过导入数学专项脚本触发计算。旧脚本原件固定于[整理前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/13e7b6b35a5d5ba04043f95b97f985e78b7ee81f/tools)。原历史引用是档案路径，不得重新创建同名活跃脚本。旧预览占位工作流已归档，证明题合订发布只使用 `build-combined-proof-series.yml`。

## 出版目录扁平化（第十五轮）

双证明题分类台账统一 `classification.csv`，历史扩展题校样使用中文书名加 `-历史扩展题校样.pdf`，合订成品使用中文书名加 `-合订版.pdf`。历史校样不冒充合订成品；编译工作文件放 Runner 临时目录。原 `publishing/` 目录见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/c83df42e1d6582a17b690ccb00583176fb9ce663/)。

## 原书章节归档与顺序

**录入前先确定原书的篇、章、原印题号以及来源页。** 不允许将本应属于前面章节的新题，因录入时间较晚而永久追加到全书末尾。跨章扫描页必须根据题目真实章节而不是物理页码单独确定归属。

1. 以原书目录顺序为主要排序：基础篇→提高篇／强化篇→精选试题／综合篇，各篇内按高数、线代、概率统计的实际目录顺序。
2. 补录题应放在同一原书章节的已有题目旁；如同一 TeX 合订文件跨章节，先按 `\problem` 或 `% >>> SOURCE` 的安全内容分界拆卷，不允许纯重命名充当内容归档。
3. 章节顺序改变时，同步调整 `books/<书名>/main.tex` 的 `\input`、`qa.json.chapters[*].file`、`docs/chapter-index.md`。
4. TeX 文件名采用连续三位分卷序号与内容描述，如 `001-基础篇-高等数学-第01章-函数极限与连续.tex`。三位数字不是原书题号。
5. 未找到原书 PDF、题面有争议、分页交错不能可靠分章时，保留待核状态，严禁凭推测拆章或删除题目。
6. 每次提交必须运行 `python3 tools/check_tex_chapter_order.py`；通过该结构检查并不等于 XeLaTeX 编译、逐题数学终审或原印题面的准确性审核。

目前部分早期跨章合订卷还待逐题拆分，不能仅依据该脚本的成功结果宣称全书已经完全按原书顺序整理。


## 原生 LaTeX 录入硬性规则

此仓库的核心任务是**将 PDF 原题文字、公式、答案与解析逐项重新录入为可编辑的 LaTeX 源码**。必须按书/年/数学一或数学二/章节归档，每本保持8批连续页码计划，逐题保留原题编号、原 PDF 页码及质量状态。

## 硬性规则

1. 题干、选项、步骤与中文说明必须是可编辑文字，禁止用截图、OCR 输出整页图片或扫描 PDF 作为排版的正文。
2. 公式须使用 LaTeX 数学命令（如 `\frac`、`\sum`、`\lim`、`\begin{cases}`、`\begin{bmatrix}`），而非公式截图。
3. 函数图像、几何辅助线及坐标系使用 TikZ/PGFPlots 或其他**原生可编辑 LaTeX 绘图代码**重画并逐图核对。不能准确重画的图记为待复核，禁止宣称该题或该批完成，不能贴原图凑数。
4. `\includegraphics`、`\includepdf`、`\pgfimage` 等外部图像插入，以及原书页图 JPG/PNG/PDF 附件，不得充当书籍的已录入页。已生成的 `main.pdf` 只有在 XeLaTeX 实际编译、中文映射与逐页质量检查通过后才能提交。
5. 自动 OCR 的 Markdown 图片链接只记录**待 TikZ 重绘**的诊断，不复制图像到书籍 TeX 输出。自动化工作流通过 `tools/tex_native_gate.py`、`tools/pdf_quality.py chinese` 等门禁检查。
6. `原题已录入`、`数学解答已校核`、`图形已矢量重绘`、`XeLaTeX 编译成功`、`整页核对` 是不同状态，不能互相替代。


正式 TeX、合格 PDF 及 QA 只向 GitHub 仓库交付；不使用截图代替数学源码。历史八批计划不代表实时进度。

## 历史门禁与规范原件

历史批次门禁源码保留于 [2026-11-05 完整归档](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/archive/pre-deep-slim-2026-11-05)；重新终审时须恢复适用的数学回归、核对新版路径与题号，不能以旧版通过结果代替当前验证。所有历史阶段的原件通过下表访问。

- [原书章节归档规则及历史修订](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/c83df42e1d6582a17b690ccb00583176fb9ce663/docs/CHAPTER_ORDER_RULES.md)
- [原生 LaTeX 强制规则及历史记录](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/c83df42e1d6582a17b690ccb00583176fb9ce663/docs/NATIVE_LATEX_ONLY.md)
- [历史批次数学门禁归档](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/c83df42e1d6582a17b690ccb00583176fb9ce663/docs/LEGACY_QA_ARCHIVE.md)

## 公共类与卷首合稿（第十六轮）

两套原书校订工程共用 `tools/latex/elegantbook.cls`，不再各自存放相同类文件。原书介绍、原版前言与版本前言合并到书级 `frontmatter.tex`；使用来源标记保留边界。原书版和扩展版入口不变，从书籍目录编译时推荐 `TEXINPUTS=../../tools/latex//: latexmk -xelatex -bibtex- main.tex`。旧类与卷首可在[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/a9daf1b5253dd8396f9cc4f315b19605fd6c79bf/books)恢复。

## 原书证明题一章一文件（第十七轮）

两册原书校订工程的42份题面/解析分卷合并为21份正式章节（高数7章、线代与概率14章），统一 `NNN-主题.tex`。章节按原序保留两个 `% BEGIN ORIGINAL SOURCE:` / `% END ORIGINAL SOURCE:` 源段；原书版保持原题面、解析章标题，合订版仍使用 `SourceSolutionsDivider`。书级QA的 `chapters` 逐章记录题数、解析数和 `original_source_files`。旧分卷从[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/4d191b9cfb48485b07a0daa1dfc0de85630bd420/books)追溯。检查器应核对题号、解析、来源标记与章节引用，不能仅按文件数判断数学终审。

## 书级质量台账与构建证据（第十八轮）

书级 `qa.json` 是数学复核数据的统一入口。汤家凤2021数学一原 `math_review_progress.json` 与 `review-2026-11-16.json` 全字段合并至 `math_review_history.records`；保留原有审核标志和历史出处，不将历史结果当作本次重新测试。模拟卷工作流只提交中文 PDF，日志和临时文本保存为 Actions artifacts；既有静态证据原件链接和 SHA 由 [QA.md 构建证据](../books/original-mock-15/QA.md#build-evidence) 维护。原件见[整理前快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/6bd606ad6b29f2c4b8c7429e42f69a37dbf903d7)。

## 证明题统一质量门禁（第十九轮）

`python3 tools/check_proof_books.py` 执行扩展题、附录来源、原书合订和读者版四组原有检查；`--group source` 只执行扩展与附录，`--group extension|appendices|combined|reader` 可选择单组。原独立脚本见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/93e64c5e11b9889e5bff094fde477ad63b8878d5/tools)。不得以结构检查代替数学终审。

## 模拟卷验证与证据目录扁平化（第二十轮）

`books/original-mock-15/verify.py` 统一15套计算和结构检查，按 `--set mathN-setNN` 选择；全量实跑尚待完成。历史证据集中到 [QA.md 构建证据](../books/original-mock-15/QA.md#build-evidence)，取消旧 `build-evidence/` 子目录及独立证据索引；历史原件和哈希仍通过固定提交索引。后续新卷仅扩充统一脚本和证据索引，不创建重复验证文件。正式审校 PDF 继续沿用既有中文名称与 `build/` 目录。本次迁移不等于重新执行数学终审。

## 文档命名与 OCR 公共模块（第二十一轮）

`docs/` 文件统一小写英文短横线：`chapter-index.md`、`proof-exam-source-coverage.json`、`repository-layout.md`、`problem-entry-history.md`。章节索引按实际文件生成；历史文档见[原件固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/15918c4ad83991af50ef1cf72841b8192a316c53/docs)。OCR 的 CPU 分级、回退、文本覆盖率筛查统一至 `tools/ocr_policy.py`，保留原 9 项测试，调用 `python3 -m unittest discover -s tools -p 'test_ocr_policy.py'`。通过筛查不代表数学或原书逐页验收。

## 双证明题出版级质检规范

生效范围：\`books/gaoshu-zhengming-1000/\` 与 \`books/xiandai-gaitong-zhengming-1000/\`，包含原书1—500号、独立扩展501—1000号、元数据、LaTeX、PDF、目录、封面与图表。此文件为**验收规范**，不是已通过验收的证明。

### 不可跳过的质量流程

1. **初检**：逐页、逐行、逐题查错别字、语法、符号、题目来源、考纲卷种、证明条件、公式、编号、引用、图表与页码；核实每题均是证明题。
2. **修改**：实际修改仓库内源文件，避免只列建议；记录文件路径/题号/原文/改文/数学或出版依据/GitHub commit。
3. **复审**：重新读取提交后的源文件，重新逐行验证推导、条件、边界、等号及反例；检查修改未破坏引用、编号、QA台账或其他题解。
4. **终检**：XeLaTeX编译、完整PDF逐页阅读，核对封面、目录、正文、字体、公式对齐、换行、图表、边距、TikZ、目录页码；对尚未通过者明确标记 **未通过/阻塞**，不得称定稿。

### 题目实质要求

- **只收证明题**：不能把计算题、填空题、单纯求值题包装为证明题。
- **考纲约束**：分别核对数一/二/三适用范围；数二不含概率统计，数一专属空间场等专题不可错标。引用正式考纲需注明年份与来源。
- **防重复**：以**核心结论、命题机制、证明路径**为准；不能只用标题/字面相似度排重；不能改数字、字母、参数后计为新题。对照两个原书500题与仓库内其他已录题。
- **证明质量**：每一步求导、积分、估计、极限、矩阵/概率运算必须可核对；证明前提、存在唯一性、变量域、等号、退化情形和反例须完整。未核实的定理使用范围不得擅自宣称符合考纲。
- **批量统计**：仅把正式新增、通过逐题质量检查和去重的独立题计入新增；每个有效新增批次**至少50题**。修错、重命名、排版、待审草稿不能冒充“新增”。

### 源码与出版排版

- 统一中文数学术语、LaTeX符号、公式编号、索引与标题级别；必要时使用多行\`aligned\`，避免超长行、公式遮挡或手机端横向溢出。
- 图表、表格、页眉页脚、边距、字体、图注统一；适合表格/边框的内容使用合理表格/边框而非机械滥用。
- TikZ每幅图核对标签、数据、坐标、比例、节点、曲线、箭头与正文一致，且实际编译无错。
- 正式出版版不能包含“待补”“草稿”“TODO”“待核对”等临时说明。**在未验收之前应在源工程保留真实未通过状态，不得靠删除警告伪装已通过。**
- 主文档、目录、页码、封面只有在实际PDF编译和逐页验收后才能勾选完成。

### 每次批次必须提交的四项验收件

1. **修改后完整源文件**（以及有条件编译验收的出版PDF）。不得只交错误列表。
2. **修改闭环表**：题号/文件位置｜原文｜修改后｜修改依据｜复审证据（commit/回读结果）。
3. **数学推导专项表**：具体公式或步骤｜原推导｜新推导｜数学核对结论｜复审结论。
4. **终检清单**：错别字/逻辑、数学推导/条件、术语、图表、公式、编号、表格/边框、TikZ、封面、目录与页码、编译状态、草稿残留逐项记录为 **通过/未通过/不适用**。


### 历史阻塞状态与现行验收

原规范的阶段性阻塞描述保留于[原件固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/blob/7464063befe0a2e4d58f7da5365ab42b895f5232/docs/proof-publishing-qa-standard.md)（原文不改）。此处不将其当作当前状态：原书来源已恢复并合订，原书实际题数为高数345、线代概率494；两书扩展题各500道，是否完成最终数学审校、语义查重、考纲核对、完整编译和PDF逐页验收须以各书最新 QA 及实际运行结果为准。未验收前不得称定稿。原规范的机械质检入口已统一为 `tools/check_proof_books.py`。

## PDF 质检统一入口（第二十二轮）

`python3 tools/pdf_quality.py chinese --root books` 检查中文可提取性及字体；`python3 tools/pdf_quality.py scan --root books` 做抽样比较；`python3 tools/pdf_quality.py pages` 生成待人工核对的逐页清单。三种模式不互相代替，不提升终审状态。原程序见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/7464063befe0a2e4d58f7da5365ab42b895f5232/tools)。

历史八批计划不作为当前进度，原件集中至[历史索引](../reports/README.md#历史八批计划与原出版规范)。

## 书级卷首及质量工作流归并（第二十三轮）

两套原书的封面与卷首统一至 `frontmatter.tex`，保留原封面后 `\\frontmatter` 切换顺序。两套合订版前言嵌入 `main.tex`，`% BEGIN BOOK PREFACE` / `% END BOOK PREFACE` 为提取边界，生成器及检查器读取同一源。原独立文件见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/a7a345a4a82eb87ec78265dcf5443a69b09ed062/books)。原 `proof-1000-source-qa.yml` 的检查并入 `verify-tex-chapters.yml` 独立任务；新增无需 TeX/OCR 的17项工具测试及 Python 语法检查。章节自动改名改为手动启动，防止并行提交时自动改写正文引用；日常推送仅执行只读命名检查。旧工作流见[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/a7a345a4a82eb87ec78265dcf5443a69b09ed062/.github/workflows)。

## 书目、索引与卷末源码集中（第二十四轮）

统一书目入口 `docs/book-catalog.json`，原文件 Git blob 不变；原 `catalog/` 目录取消，所有运行时导入、相关测试及工作流路径同步迁移。专业数学真题 `exam-index.md` 保留36所学校和519个明确标题的原始索引字节，书级 QA 的索引路径同步更新；其六份来源 Markdown 与章节原件不变。线代概率原书26条参考书目在 `main.tex` 中保留原顺序。原路径通过[固定快照](https://github.com/jackxiang0329-source/ruoshui_math_kaoyan/tree/ee071e9dca052a7e98a1db425a074bcbbe1cbab1/)追溯。单章工程仍保留 `chapters/`，避免破坏现有一章一文件及 QA 校验约定。


### 模拟十五套卷终审第二轮

现行只保留15份整卷TeX、2份合订PDF（试题册、解析册）、README、QA（含完整构建证据）、verify，共20文件；15份单卷旧PDF及历史原件由固定基线提交索引，不再保留重复子目录。工作流仅覆盖两份现有PDF。历史原件见[统一索引](../books/original-mock-15/QA.md#build-evidence)。
